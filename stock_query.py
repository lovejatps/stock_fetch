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

def query_all(page=1, page_size=50):
    # Pagination: default 50 records per page
    if page < 1:
        page = 1
    offset = (page - 1) * page_size
    conn = _connect_db()
    cur = conn.cursor()
    cur.execute('SELECT code, name, latest_price, change_percent, change_amount, turnover_rate, main_net_inflow, volume_ratio, amplitude, volume, amount, trade_time FROM stocks LIMIT ? OFFSET ?', (page_size, offset))
    rows = cur.fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]

def filter_by_date(date_str, page=1, page_size=50):
    # date_str expected format YYYY-MM-DD
    if page < 1:
        page = 1
    offset = (page - 1) * page_size
    conn = _connect_db()
    cur = conn.cursor()
    cur.execute('SELECT code, name, latest_price, change_percent, change_amount, turnover_rate, main_net_inflow, volume_ratio, amplitude, volume, amount, trade_time FROM stocks WHERE DATE(trade_time)=? LIMIT ? OFFSET ?', (date_str, page_size, offset))
    rows = cur.fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]

def search(query, page=1, page_size=50):
    pattern = f"%{query}%"
    if page < 1:
        page = 1
    offset = (page - 1) * page_size
    conn = _connect_db()
    cur = conn.cursor()
    cur.execute('''SELECT code, name, latest_price, change_percent, change_amount, turnover_rate, main_net_inflow, volume_ratio, amplitude, volume, amount, trade_time FROM stocks WHERE code LIKE ? OR name LIKE ? LIMIT ? OFFSET ?''', (pattern, pattern, page_size, offset))
    rows = cur.fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]

def filter_by_time_range(start_str, end_str, page=1, page_size=50):
    # expects full datetime strings "YYYY-MM-DD HH:MM:SS"
    if page < 1:
        page = 1
    offset = (page - 1) * page_size
    conn = _connect_db()
    cur = conn.cursor()
    cur.execute('''SELECT code, name, latest_price, change_percent, change_amount, turnover_rate, main_net_inflow, volume_ratio, amplitude, volume, amount, trade_time FROM stocks WHERE trade_time BETWEEN ? AND ? LIMIT ? OFFSET ?''', (start_str, end_str, page_size, offset))
    rows = cur.fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]

def main():
    parser = argparse.ArgumentParser(description='Query stock_fetch_10min database')
    parser.add_argument('--date', help='Filter by date (YYYY-MM-DD)')
    parser.add_argument('--search', help='Search by code or name (case‑insensitive contains)')
    parser.add_argument('--start', help='Start datetime for time‑range filter (YYYY-MM-DD HH:MM:SS)')
    parser.add_argument('--end', help='End datetime for time‑range filter (YYYY-MM-DD HH:MM:SS)')
    parser.add_argument('--page', type=int, default=1, help='Page number for pagination (default 1)')
    parser.add_argument('--page-size', type=int, default=50, help='Number of records per page (default 50)')
    args = parser.parse_args()

    if args.date:
        result = filter_by_date(args.date, page=args.page, page_size=args.page_size)
    elif args.search:
        result = search(args.search, page=args.page, page_size=args.page_size)
    elif args.start and args.end:
        result = filter_by_time_range(args.start, args.end, page=args.page, page_size=args.page_size)
    else:
        result = query_all(page=args.page, page_size=args.page_size)

    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write('\n')

if __name__ == '__main__':
    main()
