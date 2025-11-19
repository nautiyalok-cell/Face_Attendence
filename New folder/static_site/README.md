# Local Static Site for Attendance

This directory contains a simple static webpage to view today's attendance CSV and quick run instructions.

How to use

1. From the project root run:

```powershell
python static_site/serve_site.py
# then open http://127.0.0.1:8000/static_site/index.html
```

2. The page will attempt to fetch `/attendance/attendance_YYYY-MM-DD.csv` and render it as a table.

Notes

- Camera-based operations (registration, recognition) still need to be run from the terminal app or the Flask app.
- If you want a more advanced UI (live camera stream, start/stop recognition from the page), I can implement that next.
