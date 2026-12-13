"""Load published datasets, validate schema, create analytical views."""
from pathlib import Path
import json
import duckdb

DB='artifacts/payments.duckdb'

def run():
    raw=Path('data/raw')
    for name in ['chargebacks.csv','retail_payments.csv']:
        if not (raw/name).exists(): raise FileNotFoundError(f'Missing {name}; run python -m src.download')
    Path('artifacts').mkdir(exist_ok=True)
    con=duckdb.connect(DB)
    con.execute("CREATE OR REPLACE TABLE chargebacks_raw AS SELECT * FROM read_csv_auto('data/raw/chargebacks.csv',header=true,all_varchar=true)")
    con.execute("CREATE OR REPLACE TABLE retail_raw AS SELECT * FROM read_csv_auto('data/raw/retail_payments.csv',header=true,all_varchar=true)")
    cb_cols=[x[1] for x in con.execute('PRAGMA table_info(chargebacks_raw)').fetchall()]
    rt_cols=[x[1] for x in con.execute('PRAGMA table_info(retail_raw)').fetchall()]
    # Mirror documents the column order; verify it rather than silently guessing values.
    if len(cb_cols)!=10 or len(rt_cols)!=6:
        raise ValueError(f'Source schema changed: chargebacks={cb_cols}; retail={rt_cols}. Update mapping before proceeding.')
    def q(s): return '"'+s.replace('"','""')+'"'
    def num(col): return f"TRY_CAST(NULLIF(REGEXP_REPLACE({q(col)}, '[,% ]', '', 'g'), '') AS DOUBLE)"
    def date(col): return f"TRY_CAST({q(col)} AS DATE)"
    con.execute(f"""CREATE OR REPLACE TABLE chargebacks AS SELECT
        {date(cb_cols[1])} AS month,
        {q(cb_cols[2])} AS bank_name,
        {q(cb_cols[3])} AS bank_code,
        {q(cb_cols[4])} AS product_name,
        {num(cb_cols[5])} AS total_volume,
        {num(cb_cols[6])} AS chargebacks_received,
        {num(cb_cols[7])} AS representments_raised,
        {num(cb_cols[8])} AS chargebacks_accepted,
        {num(cb_cols[9])} AS published_net_chargeback_ratio_pct
        FROM chargebacks_raw""")
    con.execute(f"""CREATE OR REPLACE TABLE retail AS SELECT
        {date(rt_cols[1])} AS month,
        {q(rt_cols[2])} AS section,
        {q(rt_cols[3])} AS system_name,
        {num(rt_cols[4])} AS volume_mn,
        {num(rt_cols[5])} AS value_bn
        FROM retail_raw""")
    report={}
    for table in ['chargebacks','retail']:
        report[table+'_rows']=con.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
        report[table+'_null_dates']=con.execute(f'SELECT COUNT(*) FROM {table} WHERE month IS NULL').fetchone()[0]
    if any(report[k]==0 for k in ['chargebacks_rows','retail_rows']): raise ValueError('Empty source table')
    if report['chargebacks_null_dates'] or report['retail_null_dates']:
        raise ValueError(f'Unparsed dates in source data: {report}')
    con.execute("""CREATE OR REPLACE VIEW chargeback_monthly AS
        SELECT month, product_name, SUM(chargebacks_received) AS chargebacks_received,
        SUM(chargebacks_accepted) AS chargebacks_accepted,
        SUM(representments_raised) AS representments_raised,
        SUM(total_volume) AS total_volume
        FROM chargebacks GROUP BY 1,2""")
    con.execute("""CREATE OR REPLACE VIEW bank_ranking AS
        SELECT bank_name,bank_code,product_name,
        SUM(chargebacks_received) AS chargebacks_received,
        SUM(chargebacks_accepted) AS chargebacks_accepted,
        SUM(total_volume) AS total_volume
        FROM chargebacks GROUP BY 1,2,3""")
    Path('artifacts/quality_report.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2));con.close()
if __name__=='__main__':run()
