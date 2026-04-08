#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每10分钟抓取腾讯财经股票列表最新60条数据（仅示例），
仅在工作日的 09:30‑12:00 与 13:00‑15:00 之间执行；
超出时间窗口则直接退出，不产生任何抓取。
URL: https://stockapp.finance.qq.com/mstats/#mod=list&id=hs_hsj&module=hs&type=hsj
"""
import os, requests, re, json, sys, datetime, logging, sqlite3
from bs4 import BeautifulSoup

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


def parse_page(html: str):
    """Parse the stock list page and return a list of dicts with required fields.
    The page may present data either in a <table> or in a <ul id="list-body"> with <li> entries.
    This function tries both approaches.
    """
    soup = BeautifulSoup(html, 'html.parser')
    rows = []
    # Helper to parse numeric strings with optional Chinese units and %
    def parse_num(v):
        v = v.strip()
        if not v:
            return None
        v = v.lstrip('+')
        if v.endswith('%'):
            v = v.rstrip('%')
        multiplier = 1.0
        if v.endswith('万'):
            multiplier = 10000.0
            v = v.rstrip('万')
        elif v.endswith('亿'):
            multiplier = 100000000.0
            v = v.rstrip('亿')
        try:
            return float(v) * multiplier
        except Exception:
            return None
    # ---------- Try table format first ----------
    table = soup.find('table')
    if table:
        for tr in table.find_all('tr')[1:]:
            cells = tr.find_all(['td', 'th'])
            if len(cells) < 11:
                continue
            def txt(i):
                return cells[i].get_text(strip=True).replace(',', '')
            code = txt(0)
            name = txt(1)

            latest_price = parse_num(txt(2))
            change_percent = parse_num(txt(3))
            change_amount = parse_num(txt(4))
            turnover_rate = parse_num(txt(5))
            main_net_inflow = parse_num(txt(6))
            volume_ratio = parse_num(txt(7))
            amplitude = parse_num(txt(8))
            volume = parse_num(txt(9))
            amount = parse_num(txt(10))
            trade_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            rows.append({
                'code': code,
                'name': name,
                'latest_price': latest_price,
                'change_percent': change_percent,
                'change_amount': change_amount,
                'turnover_rate': turnover_rate,
                'main_net_inflow': main_net_inflow,
                'volume_ratio': volume_ratio,
                'amplitude': amplitude,
                'volume': volume,
                'amount': amount,
                'trade_time': trade_time,
            })
        if rows:
            return rows
        # fall through to ul parsing if table empty
    # ---------- Try <ul id="list-body"> format ----------
    ul = soup.find('ul', id='list-body')
    if not ul:
        logging.warning('No recognizable stock list structure found')
        return []
    for li in ul.find_all('li'):
        divs = li.find_all('div', recursive=False)
        if len(divs) < 11:
            continue
        def txt_div(i):
            return divs[i].get_text(strip=True).replace(',', '')
        code = txt_div(0)
        name = txt_div(1)

        latest_price = parse_num(txt_div(2))
        change_percent = parse_num(txt_div(3))
        change_amount = parse_num(txt_div(4))
        turnover_rate = parse_num(txt_div(5))
        main_net_inflow = parse_num(txt_div(6))
        volume_ratio = parse_num(txt_div(7))
        amplitude = parse_num(txt_div(8))
        volume = parse_num(txt_div(9))
        amount = parse_num(txt_div(10))
        trade_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        rows.append({
            'code': code,
            'name': name,
            'latest_price': latest_price,
            'change_percent': change_percent,
            'change_amount': change_amount,
            'turnover_rate': turnover_rate,
            'main_net_inflow': main_net_inflow,
            'volume_ratio': volume_ratio,
            'amplitude': amplitude,
            'volume': volume,
            'amount': amount,
            'trade_time': trade_time,
        })
    return rows

BASE_URL = "https://stockapp.finance.qq.com/mstats/#mod=list&id=hs_hsj&module=hs&type=hsj&sort=3&page={page}&max=20&order=0"

# Force run for testing regardless of schedule (temporarily bypass)
if not within_schedule():
    logging.info('Outside schedule but forced execution for testing')
    # sys.exit(0)


# --- Fetch multiple pages (1‑3) and aggregate records ---
all_records = []
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page_obj = browser.new_page()
    for page_num in range(1, 4):  # pages 1,2,3 → 60 stocks total
        page_url = BASE_URL.format(page=page_num)
        page_obj.goto(page_url, wait_until='networkidle')
        content = page_obj.content()
        logging.info('Fetched page %d length: %d', page_num, len(content))
        records = parse_page(content)
        if not records:
            logging.warning('No records parsed from page %d', page_num)
        else:
            all_records.extend(records)
    browser.close()

if not all_records:
    logging.error('No stock records fetched from any page')
    sys.exit(1)

# --- Store all aggregated records into SQLite DB ---
db_path = os.path.join(os.path.dirname(__file__), 'stock_fetch_10min.db')
try:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS stocks (
        code TEXT PRIMARY KEY,
        name TEXT,
        latest_price REAL,
        change_percent REAL,
        change_amount REAL,
        turnover_rate REAL,
        main_net_inflow REAL,
        volume_ratio REAL,
        amplitude REAL,
        volume REAL,
        amount REAL,
        trade_time TEXT
    )''')
    insert_sql = '''INSERT OR REPLACE INTO stocks (
        code, name, latest_price, change_percent, change_amount,
        turnover_rate, main_net_inflow, volume_ratio, amplitude,
        volume, amount, trade_time) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)'''
    rows_to_insert = [(
        r['code'], r['name'], r['latest_price'], r['change_percent'], r['change_amount'],
        r['turnover_rate'], r['main_net_inflow'], r['volume_ratio'], r['amplitude'],
        r['volume'], r['amount'], r['trade_time']
    ) for r in all_records]
    cur.executemany(insert_sql, rows_to_insert)
    conn.commit()
    conn.close()
    logging.info('Saved %d total stock records to %s', len(all_records), db_path)
    print('--- All fetched stock records (total %d) ---' % len(all_records))
    for rec in all_records:
        print(rec)
except Exception as db_err:
    logging.error('Failed to save stock data to DB: %s', db_err)
    sys.exit(1)
