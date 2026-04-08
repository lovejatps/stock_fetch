# Stock Fetch Every 10 Minutes Skill

This skill fetches the latest 60 stock entries from the Tencent Finance stock list **every 10 minutes** during business hours (09:30‑12:00 and 13:00‑15:00 on weekdays).

## Features
- **Time‑window aware**: Silently exits when run outside the allowed schedule, producing no logs or notifications.
- **Lightweight**: Uses only the `requests` library.
- **Self‑contained**: All logic lives in a single Python script (`stock_fetch_10min.py`).

## Usage
1. **Schedule** – Add a cron entry (or any scheduler) to run the script every 10 minutes:
   ```cron
   */10 * * * * /usr/bin/python3 /path/to/skills/stock_fetch_10min/stock_fetch_10min.py >> /path/to/log/stock_fetch_10min.log 2>&1
   ```
2. **Dependencies** – Ensure Python 3 and the `requests` package are installed:
   ```bash
   pip install requests
   ```
3. **Execution** – The script will automatically respect the business‑hour windows and only log when a fetch occurs.

## Files
- `stock_fetch_10min.py` – Main implementation.
- `SKILL.md` – Detailed skill metadata used by OpenClaw.

## License
This skill is released under the MIT License.
