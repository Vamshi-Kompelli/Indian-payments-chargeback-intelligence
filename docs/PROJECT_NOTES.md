# Project scope and interview notes
- Source records are real published *aggregates*, not personal transactions.
- Different payment systems may use different denominators and reporting conventions. Do not combine bank chargeback ratios by averaging percentages; use a valid weighted denominator only when comparable.
- The cross-product chargeback source may contain missing volumes for NFS; do not impute zero volumes.
- `bank_code` and `product_name` should be retained with bank name for grouping.
- The retail dataset may include financial and non-financial systems and subcategories; avoid double counting parent and child series.
- ML forecasting predicts reported chargeback counts, **not fraud probabilities**.
- A model that does not beat the last-month baseline should be reported as unsuccessful.
- Original data are downloaded from public sources; do not redistribute when licensing is unspecified.
