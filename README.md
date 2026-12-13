# Indian Payments & Chargeback Intelligence | Public Data

A reproducible **real-data** analytics portfolio project using published NPCI payment and chargeback statistics. It replaces generated customer transactions with actual *aggregated* payment-system and bank-level records. **No invented customer data or invented fraud labels.**

## Data sources
- [Cross-product bank-wise chargeback statistics](https://ckandev.indiadataportal.com/dataset/national-payments-corporation-of-india-npci/resource/caa457ec-9ce3-4158-914a-1b81a0723912), derived from NPCI, monthly data from February 2021. CSV license on mirror is unspecified; downloaded locally, not redistributed.
- [Retail payment systems monthly statistics](https://ckandev.indiadataportal.com/dataset/national-payments-corporation-of-india-npci/resource/20c451d0-c212-4dbc-8c1d-36cc9528958c), derived from NPCI, April–August 2026 on the cited mirror.
- [NPCI official retail payments statistics](https://www.npci.org.in/retail-payment-statistics) and [UPI product statistics](https://www.npci.org.in/product/upi/product-statistics?financialYear=2026-27) for cross-checks.

## Realistic and honest scope
The public data supports **chargeback analytics**, not transaction-level fraud classification. Do not train a fake fraud classifier on bank chargeback ratios and call it fraud detection. The optional ML module forecasts **monthly chargeback counts**, and compares a lagged linear-regression model against a last-month baseline. No LLM or invented AI outputs.

## Setup on Windows (PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.download
python -m src.build
python -m src.forecast
streamlit run dashboard/app.py
```
The download step needs internet. If a mirror changes its download link, open the linked resource page, download its CSV manually and place it under `data/raw/` using the filenames in `src/download.py`.

## Deliverables
- Source-provenance manifest, raw CSVs downloaded locally (ignored by Git)
- Data-quality report and DuckDB analytics database
- SQL-ready chargeback trends, member rankings, representment rates and retail payment trends
- Transparent ML time-series forecasting with chronological validation and baseline comparison
- Streamlit dashboard with bank/payment-system filters
- Unit tests and documentation

## GitHub portfolio policy
Do not claim that downloaded data is confidential bank data. Do not claim a model is accurate without showing holdout metrics. Raw mirror datasets have no license specified, so this repository intentionally **does not redistribute them**.
