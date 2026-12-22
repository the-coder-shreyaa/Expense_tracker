# Expense Tracker Web App

A responsive browser-based version of the original Expense Tracker desktop project. Built with Python, Flask, SQLite, HTML and CSS.

## Features

- Add expenses with name, amount, category, date and optional note
- View records by month or show all records
- Dashboard cards for total spending, current-month spending and record count
- Delete selected expenses
- Category-wise monthly report
- Export expense records to CSV (Excel-compatible)
- Responsive layout for desktop and mobile browsers
- SQLite database is created automatically

## Tech Stack

- Python 3
- Flask
- SQLite
- HTML5 and CSS3

## Run locally

1. Install Python 3.9 or newer.
2. Open a terminal in this folder.
3. Create and activate a virtual environment (recommended):

   **Windows PowerShell**
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Start the app:
   ```bash
   python app.py
   ```

6. Open `http://127.0.0.1:5000` in your browser.

## Deploy

This project can be deployed to a Python hosting provider that supports Flask. The included `render.yaml` can be used as a starting point for Render deployment. Important: the default SQLite database is stored inside the app folder. On hosts with an ephemeral filesystem (including a typical free web-service instance), saved expenses may be lost after a restart or redeploy. For persistent real-world use, connect a persistent database or configure a paid persistent disk and set `DB_PATH` to its mounted location.

## Project Structure

```text
expense_tracker_web/
├── app.py
├── requirements.txt
├── runtime.txt
├── render.yaml
├── README.md
├── .gitignore
├── templates/
│   ├── index.html
│   └── report.html
└── static/
    └── style.css
```

## Note

The original desktop version used Tkinter and SQLite. This web version keeps the same main expense-tracking features but provides a browser-based interface. Each deployment uses its own database; records from the old desktop `expenses.db` are not automatically imported.
