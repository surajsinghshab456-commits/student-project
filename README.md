# Student Performance and Attendance Analytic System

A Streamlit + Python academic analytics application for a Data Analytics with Python group project.

## Features
- SQLite database with automatic first-run setup and 50 demo students.
- Student CRUD, attendance entry, marks entry and data import.
- Attendance and performance summaries, charts, grade distribution and risk register.
- Demonstration Random Forest risk model using attendance and marks.
- Excel, CSV and PDF report downloads.

## Requirements
- Python 3.10 or newer recommended.
- VS Code with the Python extension.

## Run on Windows
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
The app opens in your browser. The SQLite database is created at `data/students.db`.

## Streamlit pages
The main dashboard is `app.py`. Additional modules are in `pages/` and are discovered automatically by Streamlit.

## Import format
CSV/XLSX must include `roll_no` and `name`. Optional columns: `course`, `semester`, `department`, `contact`. Existing roll numbers are skipped.

## Analytics notes
- Attendance percentage counts Present and Absent sessions; Leave is excluded from the denominator.
- Grade bands: A+ >=90, A >=80, B >=70, C >=60, D >=40, F <40.
- High risk means both attendance <75% and average marks <40%; medium risk means one of these thresholds is breached.
- The machine-learning demo uses rule-derived labels and should be described as an educational prototype, not a validated early-warning model.

## Reset demo data
Stop Streamlit and delete `data/students.db`. The next launch recreates the database and sample data. Back up the database before deleting it.

## Environment configuration
Copy `.env.example` to `.env`, then adjust the values as needed:

```text
APP_TITLE=Student Analytics
APP_ICON=📊
DATABASE_PATH=data/students.db
```

The `.env` file is ignored by Git. `DATABASE_PATH` may be relative to the project folder or an absolute Windows path.

## One-click start (Windows)
1. Extract the ZIP.
2. Ensure Python 3.10+ is installed and added to PATH.
3. Double-click `START_PROJECT.bat`.
The launcher creates a virtual environment, installs/checks dependencies, and starts Streamlit automatically. Internet access is needed for the first dependency installation.
