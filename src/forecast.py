"""Honest ML baseline: predict next month's aggregate chargebacks per product."""
import json
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

def evaluate_series(values):
    y=np.asarray(values,dtype=float)
    if len(y)<12: return None
    # Lagged inputs use only prior months; chronological holdout, no random shuffle.
    X=np.column_stack([y[2:-1],y[1:-2],y[:-3]])
    target=y[3:]
    split=max(5,int(len(target)*.8))
    if len(target)-split<2: return None
        # Train Ridge Regression
    ridge_model = Ridge(alpha=10.0)
    ridge_model.fit(X[:split], target[:split])

    ridge_pred = np.maximum(
        0,
        ridge_model.predict(X[split:])
    )

    # Train Random Forest
    rf_model = RandomForestRegressor(
        n_estimators=100,
        max_depth=5,
        min_samples_leaf=3,
        random_state=42
    )

    rf_model.fit(X[:split], target[:split])

    rf_pred = np.maximum(
        0,
        rf_model.predict(X[split:])
    )

    # Previous-month baseline
    baseline = X[split:, 0]
    return {
    'months': int(len(y)),
    'test_months': int(len(target) - split),

    'mae_ridge': round(
        float(mean_absolute_error(target[split:], ridge_pred)),
        2
    ),

    'mae_random_forest': round(
        float(mean_absolute_error(target[split:], rf_pred)),
        2
    ),

    'mae_last_month_baseline': round(
        float(mean_absolute_error(target[split:], baseline)),
        2
    )
}

def run():
    con=duckdb.connect('artifacts/payments.duckdb',read_only=True)
    df=con.execute('SELECT month,product_name,chargebacks_received FROM chargeback_monthly ORDER BY product_name,month').df();con.close()
    results={}
    for product,grp in df.groupby('product_name'):
        series=grp.set_index(pd.to_datetime(grp['month']).dt.to_period('M'))['chargebacks_received'].sort_index()
        series = series.groupby(level=0).sum(min_count=1).asfreq('M')
        # Missing months are not assumed to be zero.
        if series.isna().any(): continue
        result=evaluate_series(series.values)
        if result: results[str(product)]=result
    Path('artifacts/forecast_metrics.json').write_text(json.dumps(results,indent=2))
    print(json.dumps(results,indent=2))
if __name__=='__main__':run()
