#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Utility script to query the stock_fetch_10min SQLite database.
Provides JSON output for:
  1. Filter by date (YYYY-MM-DD)          -> --date DATE
  2. Search by code or name (contains)    -> --search QUERY
  3. Filter by time range (inclusive)     -> --start START --end END
If no arguments are supplied, all records are returned.
"""
import os, sys, json, argparse, sqlite3, datetime

def _connect_db():
    db_path = os.path.join(os.path.dirname(__file__), 'stock_fetch_10min.db')
    if not os.path.exists(db_path):
        sys.stderr.write(f"Database not found at {db_path}\n")
        sys.exit(1)
    return sqlite3.connect(db_path)

def _row_to_dict(row):
    keys = [
        'code', 'name', 'latest_price', 'change_percent', 'change_amount',
        'turnover_rate', 'main_net_inflow', 'volume_ratio', 'amplitude',
        'volume', 'amount', 'trade_time'
    ]
    return dict(zip(keys, row))

def query_all():
    conn = _connect_db()
    cur = conn.cursor()
    cur.execute('SELECT code, name, latest_price, change_percent, change_amount, turnover_rate, main_net_inflow, volume_ratio, amplitude, volume, amount, trade_time FROM stocks')
    rows = cur.fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]

def filter_by_date(date_str):
    # date_str expected format YYYY-MM-DD
    conn = _connect_db()
    cur = conn.cursor()
    cur.execute('SELECT code, name, latest_price, change_percent, change_amount, turnover_rate, main_net_inflow, volume_ratio, amplitude, volume, amount, trade_time FROM stocks WHERE DATE(trade_time)=?', (date_str,))
    rows = cur.fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]

def search(query):
    pattern = f"%{query}%"
    conn = _connect_db()
    cur = conn.cursor()
    cur.execute('''SELECT code, name, latest_price, change_percent, change_amount, turnover_rate, main_net_inflow, volume_ratio, amplitude, volume, amount, trade_time FROM stocks WHERE code LIKE ? OR name LIKE ?''', (pattern, pattern))
    rows = cur.fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]

def filter_by_time_range(start_str, end_str):
    # expects full datetime strings "YYYY-MM-DD HH:MM:SS"
    conn = _connect_db()
    cur = conn.cursor()
    cur.execute('''SELECT code, name, latest_price, change_percent, change_amount, turnover_rate, main_net_inflow, volume_ratio, amplitude, volume, amount, trade_time FROM stocks WHERE trade_time BETWEEN ? AND ?''', (start_str, end_str))
    rows = cur.fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]

def main():
    parser = argparse.ArgumentParser(description='Query stock_fetch_10min database')
    parser.add_argument('--date', help='Filter by date (YYYY-MM-DD)')
    parser.add_argument('--search', help='Search by code or name (case‑insensitive contains)')
    parser.add_argument('--start', help='Start datetime for time‑range filter (YYYY-MM-DD HH:MM:SS)')
    parser.add_argument('--end', help='End datetime for time‑range filter (YYYY-MM-DD HH:MM:SS)')
    args = parser.parse_args()

    if args.date:
        result = filter_by_date(args.date)
    elif args.search:
        result = search(args.search)
    elif args.start and args.end:
        result = filter_by_time_range(args.start, args.end)
    else:
        result = query_all()

    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write('\n')

if __name__ == '__main__':
    main()
