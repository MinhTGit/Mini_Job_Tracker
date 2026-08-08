# Flask Job Tracker

A simple Flask + SQLite web application for tracking job applications.

## Features

- Add job applications
- Track company, position, date, status, and notes
- Update application status
- Delete applications
- SQLite database

## Run locally

### 1. Create a virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the application

```bash
python app.py
```

Open:

http://127.0.0.1:5000

The SQLite database (`jobs.db`) is created automatically when the app starts.
