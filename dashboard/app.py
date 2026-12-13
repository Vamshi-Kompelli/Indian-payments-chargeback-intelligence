from pathlib import Path
import json
import duckdb
import streamlit as st

st.set_page_config(page_title='India Payments & Chargebacks',layout='wide')
st.title('India Payments & Chargeback Intelligence')
st.caption('Public aggregated NPCI-derived data; not customer-level fraud labels.')
if not Path('artifacts/payments.duckdb').exists():
    st.error('Run python -m src.download and python -m src.build first.');st.stop()
con=duckdb.connect('artifacts/payments.duckdb',read_only=True)
page=st.sidebar.radio('Page',['Chargeback Trends','Bank Comparison','Retail Payments','ML Forecast Evaluation'])
if page=='Chargeback Trends':
    df=con.execute('SELECT * FROM chargeback_monthly ORDER BY month').df()
    options=sorted(df.product_name.dropna().unique())
    chosen=st.selectbox('Payment product',options)
    subset=df[df.product_name==chosen]
    st.line_chart(subset.set_index('month')[['chargebacks_received','chargebacks_accepted']])
    st.dataframe(subset,use_container_width=True)
elif page=='Bank Comparison':
    df=con.execute('SELECT * FROM bank_ranking ORDER BY chargebacks_received DESC').df()
    products=sorted(df.product_name.dropna().unique());chosen=st.selectbox('Product',products)
    st.dataframe(df[df.product_name==chosen].head(50),use_container_width=True)
elif page=='Retail Payments':
    df=con.execute('SELECT * FROM retail ORDER BY month').df()
    systems=sorted(df.system_name.dropna().unique());chosen=st.selectbox('System',systems)
    st.line_chart(df[df.system_name==chosen].set_index('month')[['volume_mn','value_bn']])
    st.dataframe(df[df.system_name==chosen],use_container_width=True)
else:
    st.subheader("ML Forecast Evaluation")

    p = Path("artifacts/forecast_metrics.json")

    if not p.exists():
        st.warning("Run python -m src.forecast first.")

    else:
        import pandas as pd

        st.caption(
            "Chronological holdout; lower MAE is better."
        )

        metrics = json.loads(p.read_text())

        df = pd.DataFrame.from_dict(
            metrics,
            orient="index"
        )

        df.index.name = "Payment System"
        model_columns = [
            "mae_ridge",
            "mae_random_forest",
            "mae_last_month_baseline"
        ]

        df["best_model"] = df[model_columns].idxmin(axis=1)

        df["best_model"] = df["best_model"].replace({
            "mae_ridge": "Ridge Regression",
            "mae_random_forest": "Random Forest",
            "mae_last_month_baseline": "Last-Month Baseline"
        })

        st.dataframe(
            df,
            use_container_width=True
        )
        st.subheader("Forecasting Model Comparison")

        chart_data = df[
            [
                "mae_ridge",
                "mae_random_forest",
                "mae_last_month_baseline"
            ]
        ]

        st.bar_chart(chart_data)
