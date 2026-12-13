-- DuckDB database: artifacts/payments.duckdb
SELECT month,product_name,chargebacks_received,chargebacks_accepted
FROM chargeback_monthly ORDER BY month,product_name;

SELECT bank_name,bank_code,product_name,chargebacks_received,
       ROUND(100.0*chargebacks_accepted/NULLIF(chargebacks_received,0),2) AS acceptance_pct
FROM bank_ranking ORDER BY chargebacks_received DESC LIMIT 30;

SELECT system_name, SUM(volume_mn) volume_mn, SUM(value_bn) value_bn
FROM retail WHERE LOWER(section) LIKE '%financial%'
GROUP BY system_name ORDER BY value_bn DESC;
