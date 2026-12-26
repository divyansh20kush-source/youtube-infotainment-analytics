# YouTube Infotainment Data Analytics

End-to-end data analytics pipeline analyzing YouTube infotainment channels and videos using **Python**, **MySQL**, and **Power BI**.

## Repository Structure

- `scripts/01_extract_youtube_data.py` — Extracts channel and video metadata via the YouTube Data API.
- `scripts/02_clean_data.py` — Cleans, formats, and prepares raw datasets with Pandas.
- `scripts/03_load_to_mysql.py` — Loads cleaned tables into MySQL.
- `analysis_queries.sql` — SQL queries for performance, duration, and engagement analysis.
- `data/` — Raw and cleaned CSV datasets (`raw/` and `clean/`).
- `PowerBI.pbix` — Interactive Power BI dashboard with a `channel_name` dropdown slicer.
- `.gitignore` — Excludes `.env`, `venv/`, and Python cache artifacts.

## Setup & Usage

1. **Create a virtual environment and install dependencies**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
