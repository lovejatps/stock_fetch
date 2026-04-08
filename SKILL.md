# Stock Fetch Every 10 Minutes Skill

## Description
A lightweight skill that fetches the latest 60 stock entries from the Tencent Finance stock list **every 10 minutes** during business hours (09:30‑12:00 and 13:00‑15:00 on weekdays). The skill respects the time‑window logic and remains silent when invoked outside the allowed period.

## Usage
- **Trigger**: This skill is intended to be scheduled via `cron` (or any other scheduler) to run every 10 minutes.
- **Entry point**: `stock_fetch_10min.py` located in the same directory.
- **Output**: The script logs information only when a fetch occurs (INFO level). When the script exits because it is outside the time window, no log is emitted.

## Files
- `stock_fetch_10min.py` – the implementation (already present in the workspace root, a copy will be placed here for the skill).
- `README.md` – optional extra documentation.

## Installation
1. Ensure Python 3 and the `requests` library are available.
2. Add a cron entry, e.g.:
   ```cron
   */10 * * * * /usr/bin/python3 /path/to/skills/stock_fetch_10min/stock_fetch_10min.py >> /path/to/log/stock_fetch_10min.log 2>&1
   ```
3. The skill will automatically respect the time windows defined in the script.
