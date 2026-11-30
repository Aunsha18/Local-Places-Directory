# Local Places Directory

A Python Flask website based on the supplied **Everyday Innovators – Project #57: Local Places Directory** brief.

## Features
- Search by keyword, category, and status
- Add and delete directory records
- Input validation for required fields, distance (0–500 km), rating (0–5), and status
- Local JSON persistence (`places.json`)
- Analytics: totals, average distance, average rating, status and category summaries
- CSV and JSON report downloads
- Handles missing or invalid JSON by initializing the starter dataset

## Run on Windows
1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open Terminal and run:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python app.py
   ```

4. Open **http://127.0.0.1:5000** in your browser.

## Project structure
```text
local_places_directory/
├── app.py
├── places.json
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── index.html
│   └── summary.html
└── static/
    └── style.css
```

The sample places are demo data. Edit or add entries in the website to build your own directory.
