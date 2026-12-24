# Zippto Night Owl
Report: [docs/report.pdf](docs/report.pdf) (CFO memo on page 1)

Run: `pip install -r requirements.txt duckdb scipy reportlab`, then `python run.py && python analysis.py && python report.py`; dashboard: `streamlit run app.py`.

- `sql/01_clean.sql` cleaning; `sql/02_questions.sql` the 12 questions
- `analysis.py` experiment, unit economics, scenarios, forecast
- `app.py` Streamlit dashboard
