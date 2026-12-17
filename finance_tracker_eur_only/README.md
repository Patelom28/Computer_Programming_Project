# Personal Finance Tracker — EUR-only edition

A simple local Python/Tkinter application for tracking income and expenses in euros. It automatically suggests categories, shows spending by category and month, saves transactions in CSV and exports text reports. No API, internet connection, API key or third-party Python package is required.

## Run

Install Python 3 with Tkinter. In the extracted project directory, run `python main.py` (or `python3 main.py` on macOS/Linux). On Windows, select your installed Python interpreter in VS Code. On Debian/Ubuntu, install `python3-tk` if missing.

## Tests

Run `python check_logic.py` (or `python3 check_logic.py`).

## Data

The application creates `data/transactions.csv` and `data/report.txt` beside the project. The new CSV schema is date, description, amount, kind, category. Extract this edition into a new folder. Do not copy the older multi-currency CSV into it: incompatible headers are rejected rather than silently misinterpreted. Keep backups of older data.


