# Time Table Management App

A Flask-based timetable management system for creating, managing, and exporting class schedules for batches, teachers, rooms, and subjects.

## Features

- Manage subjects, teachers, rooms, batches, and time slots
- Assign subjects to teachers and batches
- Create and manage timetable entries with conflict checks
- Auto-generate timetable entries
- Export timetable as Excel or PDF
- Export teacher-wise timetable as PDF
- View timetable by batch or full schedule
- Holiday management support

## Requirements

- Python 3.10+
- macOS terminal
- Homebrew (recommended for Python setup)

## Setup on a New Mac

1. Open Terminal.
2. Clone or open the project folder:
   ```bash
   cd /path/to/Time-table
   ```

3. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Run the app:
   ```bash
   python app.py
   ```

6. Open the app in your browser:
   ```text
   http://127.0.0.1:5000/
   ```

## Project Structure

- app.py: Main Flask application and routes
- models.py: Database models
- config.py: App configuration
- templates/: HTML templates for admin pages
- static/: Static assets (CSS/JS/images)

## Database

The app uses SQLite by default. On first run, the database file will be created automatically in the project folder.

## Common Commands

Activate environment:
```bash
source venv/bin/activate
```

Run app:
```bash
python app.py
```

Deactivate environment:
```bash
deactivate
```

## Notes

- If you get a Python version error, install Python 3.10+ via Homebrew:
  ```bash
  brew install python
  ```
- If `pip` is not found, use:
  ```bash
  python3 -m ensurepip --upgrade
  ```
