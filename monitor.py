"""Live read-only terminal dashboard. Ctrl+C to quit."""
import sqlite3
import time
from contextlib import closing
from config import REFRESH_SECONDS
from datetime import datetime
from database import DB_PATH, init_db

def fmt(x):
    return '-' if x is None else f'{x:.3f}'

def show():
    with closing(sqlite3.connect(DB_PATH, timeout=10)) as conn:
        conn.row_factory = sqlite3.Row
        inside = conn.execute('SELECT person_id, entry_time FROM inside_people ORDER BY entry_time').fetchall()
        counts = dict(conn.execute('SELECT event_type, COUNT(*) FROM recognition_events GROUP BY event_type').fetchall())
        recent = conn.execute("SELECT * FROM recognition_events ORDER BY id DESC LIMIT 15").fetchall()
    print('\033[2J\033[H', end='')
    print('=== ENTRY / EXIT LIVE MONITOR ===', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    print('Database:', DB_PATH)
    print(f'INSIDE: {len(inside)} | NEW ENTRY: {counts.get("ENTRY_NEW",0)} | EXIT: {counts.get("EXIT",0)} | UNKNOWN EXIT: {counts.get("UNKNOWN_EXIT",0)}')
    print('\n--- CURRENTLY INSIDE ---')
    for r in inside: print(f'ID {r["person_id"]:<5} entry={r["entry_time"]}')
    print('\n--- RECENT RECOGNITIONS (last 15) ---')
    print("TIME / EVENT / ID / BEST / TOTAL")
    for r in recent:
        print(f'{r["created_at"]} {r["event_type"]} ID={r["person_id"] or "-"} BEST={r["best_candidate_id"] or "-"} TOTAL={fmt(r["total_score"])}')
        print(f'  ReID={fmt(r["reid_similarity"])} FACE={fmt(r["face_similarity"])} COLOR={fmt(r["color_score"])} ATTR={fmt(r["attribute_score"])}')
    print('\nCtrl+C to stop. Refresh every 2 seconds.')

if __name__ == '__main__':
    init_db()
    try:
        while True:
            show()
            time.sleep(REFRESH_SECONDS)
    except KeyboardInterrupt:
        print('\nMonitor stopped.')
