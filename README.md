# Zippto Night Owl Dashboard

Interactive Streamlit dashboard for the Zippto night-operations analysis.

## Deploy on Streamlit Community Cloud
This repository is prepared for deployment. In [Streamlit Community Cloud](https://share.streamlit.io/):

1. Connect your GitHub account and choose **Create app**.
2. Select `Rahulthakur9124/India_AI_Open_Data_Analysis_Project`, branch `main`.
3. Set **Main file path** to `streamlit_app.py`, then deploy.

The app reads the CSVs in `powerbi_data/` directly from the repository. No
secrets or external data connections are required.

## Run locally
From the repository root:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

## Dashboard sections and filters
- Executive overview, night/day operations, and city economics.
- Free-delivery experiment results using all assigned users, including
  zero-order users.
- Filtered order explorer with CSV download and data-quality/business-answer
  tables.
- Date presets/custom range and searchable city/time-band filters apply to
  order-based views. Quick-select/clear controls are available for city and
  time-band selections. Experiment results use the selected date range; city
  and time-band filters do not apply.

## Deployment files
```text
streamlit_app.py
requirements.txt
powerbi_data/
  AnswerTable.csv
  DataQualitySummary.csv
  DimStores.csv
  ExperimentAssignment.csv
  ExperimentWeekly.csv
  FactDeliveredOrders.csv
```

The other original analysis materials remain in the local submission folder
and are not needed by this Streamlit app.

## Assumptions
- Night is 00:00–03:59 IST.
- Night store costs are ₹2,300 per enabled store per calendar night,
  including nights with zero orders.
- Refund GMV is linked to delivered orders; net GMV includes the negative
  refund amount.
- Validate refund and margin assumptions with Finance before operational use.
