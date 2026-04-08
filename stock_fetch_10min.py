#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每10分钟抓取腾讯财经股票列表最新60条数据（仅示例），
仅在工作日的 09:30‑12:00 与 13:00‑15:00 之间执行；
超出时间窗口则直接退出，不产生任何抓取。
URL: https://stockapp.finance.qq.com/mstats/#mod=list&id=hs_hsj&module=hs&type=hsj
"""
import os, requests, re, json, sys, datetime, logging, sqlite3

# Logging (cron will capture stdout/stderr)
logging.basicConfig(level=logging.WARNING, format='%(asctime)s %(levelname)s %(message)s')

def within_schedule():
    """Return True if current time is within allowed windows on a weekday.
    Windows: 09:30‑12:00 and 13:00‑15:00.
    """
    now = datetime.datetime.now()
    if now.weekday() >= 5:
        return False
    morning_start = now.replace(hour=9, minute=30, second=0, microsecond=0)
    morning_end = now.replace(hour=12, minute=0, second=0, microsecond=0)
    afternoon_start = now.replace(hour=13, minute=0, second=0, microsecond=0)
    afternoon_end = now.replace(hour=15, minute=0, second=0, microsecond=0)
    return (morning_start <= now < morning_end) or (afternoon_start <= now < afternoon_end)

URL = "https://stockapp.finance.qq.com/mstats/#mod=list&id=hs_hsj&module=hs&type=hsj"

if not within_schedule():
    # Silent exit: no logs, no stdout/stderr when outside allowed window
    sys.exit(0)

try:
    resp = requests.get(URL, timeout=15)
    resp.raise_for_status()
    content = resp.text
    logging.info('Fetched length: %d', len(content))
    # 简单抽取可能的 JSON 数据块（页面中常有 data = {...}）
    # 这里仅打印前 500 字符作为示例
    print(content[:500])
    # --- Save raw HTML to SQLite DB ---
    db_path = os.path.join(os.path.dirname(__file__), 'stock_fetch_10min.db')
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute('''CREATE TABLE IF NOT EXISTS fetches (
            fetched_at TEXT,
            html TEXT
        )''')
        ts = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cur.execute('INSERT INTO fetches (fetched_at, html) VALUES (?, ?)', (ts, content))
        conn.commit()
        conn.close()
        logging.info('Saved fetched HTML to %s', db_path)
    except Exception as db_err:
        logging.error('Failed to save HTML to DB: %s', db_err)
except Exception as e:
    logging.error('Error fetching stock data: %s', e)
    sys.exit(1)
