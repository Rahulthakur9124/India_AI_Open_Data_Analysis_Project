# Zippto Night Owl — India AI Open Round 2

## Project contents
- `Zippto_Night_Owl_Analysis.ipynb` — reproducible Python analysis notebook.
- `Zippto_Interactive_Dashboard.html` — interactive Plotly dashboard; open in a browser with internet access for Plotly CDN assets.
- `Zippto_Night_Owl_Professional_Report.pdf` — professional report including findings, methodology, answer table and CFO memo.
- `PowerBI_DAX_Measures.txt` — starter DAX measures.
- `PowerBI_Model_and_Dashboard_Guide.md` — import, relationships and dashboard page plan.
- `powerbi_data/` — cleaned fact/dimension tables and answer/summary tables.
- `1797833337810-zippto_night_owl_v1.1.zip` — original supplied dataset.

## Reproduce the notebook
1. Install Python 3.10+ and packages: `pandas`, `numpy`, `scipy`, `jupyter`.
2. Keep the original ZIP beside the notebook.
3. Open `Zippto_Night_Owl_Analysis.ipynb` and run all cells.
4. The notebook writes an `outputs/` directory with core result tables.

## Streamlit dashboard
Run the interactive dashboard locally from the project root:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

The dashboard includes executive KPIs, night/day operations, city economics,
the free-delivery experiment, a filterable order explorer with CSV download,
and data-quality/business-answer tables. Date, city, and time-band filters
apply to order-based views. Experiment results use all assigned users,
including users with zero orders.

### Publish on Streamlit Community Cloud
1. Push this project, including `streamlit_app.py`, `requirements.txt`, and
   `powerbi_data/`, to a GitHub repository accessible to your Streamlit account.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), choose **Create app**.
3. Select the repository and branch, set the app file path to
   `streamlit_app.py`, and deploy.
4. After the build succeeds, copy the public app URL from the deployed app page.

## Power BI
1. Import all CSVs in `powerbi_data/`.
2. Convert `FactDeliveredOrders[order_date]` to Date and `DimDate[Date]` to Date.
3. Create relationships as described in `PowerBI_Model_and_Dashboard_Guide.md`.
4. Add the measures from `PowerBI_DAX_Measures.txt`.
5. Build the five recommended pages in the guide.
6. For city-level night contribution margin, use `CityNightContribution.csv`; it explicitly allocates each city's enabled-store fixed costs across all calendar nights, including zero-order store-nights.

## Key result snapshot
- Clean delivered orders (all weeks): 319,394
- Post-launch delivered orders: 175,041
- Night order share: 16.89%
- Night contribution margin/order: -₹23.89
- Day contribution margin/order: ₹94.82
- Free-delivery experiment lift in night orders per assigned user: +14.87%

## Analytical assumptions to disclose
- Raw timestamps ending in `Z` are UTC; timestamps without an offset are IST.
- Exact full-row duplicates are removed; refund rows are linked to delivered orders by removing the `-R` suffix from `order_id`.
- Net revenue is computed as 22% × (GMV − discount + linked refund GMV) + delivery fee.
- Night store costs cover 16 enabled stores × 56 calendar nights × ₹2,300 = ₹2,060,800, including store-nights with zero orders.
- Experiment denominator includes every assigned customer, including users with zero night orders. The p-value and confidence interval use a Welch two-sample t-test on per-user night-order counts.
- Validate the refund treatment and margin assumptions with Finance before using this analysis for operational decisions.

## Submission checklist
- Publish the repository publicly and include notebook, data/queries, README and report.
- Publish the dashboard so the reviewer can open it without signing in (Power BI Service / Looker Studio / Tableau Public / Streamlit).
- Make sure the report link and dashboard link are publicly accessible before submitting.
