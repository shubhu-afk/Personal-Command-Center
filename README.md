# Personal Command Center

A modern desktop productivity application built with Python, CustomTkinter, and SQLite.

## Features
- Dashboard with task and finance summaries
- Tasks: create, search, complete, delete, priority, optional due date
- Notes: create, edit, browse, delete
- Expenses: record income and spending, categories, totals, history
- File Manager: browse folders and open items (no move/delete actions)
- System Info: OS, processor, Python, disk, RAM and CPU details (psutil)

## Run
Requires Python 3.10 or newer.

```bash
python -m pip install -r requirements.txt
python app.py
```

If `python` is not recognized on Windows, try `py` instead.

## Data
The app creates `data/command_center.db` automatically. Your tasks, notes and transactions are saved locally and remain after closing the app. The database is excluded from Git so personal data is not uploaded.

## Structure
```text
PersonalCommandCenter/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── core/
│   └── database.py
├── modules/
│   ├── tasks.py
│   ├── notes.py
│   ├── expenses.py
│   ├── file_manager.py
│   └── system_info.py
└── data/  (database is created on first run)
```

This is a local personal productivity app, not an operating system or financial service.
