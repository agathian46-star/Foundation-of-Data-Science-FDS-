# College Attendance Tracker

A Foundation of Data Science course project with a Flask + SQLite attendance tracker and analytics dashboard.

Quick start

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Initialize database and run:

```powershell
set FLASK_APP=run.py
python run.py
# or use flask migration if you prefer
```

4. Open http://127.0.0.1:5000

Files

- `app/` — application package (models, routes, templates)
- `attendance.db` — SQLite DB (generated at runtime)

The app includes a Foundation of Data Science analytics dashboard at `/analytics`, with visual attendance charts for students and courses.

The analytics page also supports date filtering and export to CSV or Excel via the export buttons.

Next steps

- Add authentication, CSV export, and attendance reports.
