# Zippto Night Owl 🌙

Does midnight-to-4 AM delivery pay for itself? Analysis by **Harshit Sinha**.

- **Live dashboard:** https://zippto-night-owl-hs27.streamlit.app/
- **Report and CFO memo:** [report.pdf](zippto-night-owl/docs/report.pdf)

## Answer

Not in its current form. End free night delivery, keep Bengaluru nights, and test fewer night stores in the other three cities.

| Since 28 Sep 2026 | Night | Day |
|---|---|---|
| Contribution margin per order (Rs) | -21.52 | 97.17 |
| Average order value (Rs) | 475.08 | 575.30 |
| On-time delivery | 80.31% | 66.58% |

Free delivery raised night orders per user by 14.9%, but the weekly lift fell from 36.6% to 0% over 8 weeks.

## Data cleaning

340,249 raw rows became 316,981 delivered orders.

- Converted 102,224 UTC timestamps to IST
- Removed 3,702 duplicate rows
- Unified 13 city spellings into 4
- Removed test orders and cancelled orders
- Netted refund rows against their original orders

## Files (in `zippto-night-owl/`)

| File | Purpose |
|---|---|
| `sql/01_clean.sql` | Cleaning |
| `sql/02_questions.sql` | The 12 business questions |
| `analysis.py` | Experiment, unit economics, scenarios, forecast |
| `app.py` | Streamlit dashboard |

## Run it

```bash
cd zippto-night-owl
pip install -r requirements.txt duckdb scipy
python run.py
python analysis.py
streamlit run app.py
```

## Tools and AI use

DuckDB, Python and Streamlit. An AI assistant (Claude) wrote the code and drafted the report; details are in the report's AI judgment section.
