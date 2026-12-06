import os
import sqlite3
import sys

DB = os.environ.get('GATUS_DB', '/data/gatus.db')
RETENTION_DAYS = 90

if not os.path.exists(DB):
    sys.exit(0)

conn = sqlite3.connect(DB, timeout=20)
conn.execute('PRAGMA busy_timeout = 20000')
cur = conn.cursor()

cutoff_iso = f"-{RETENTION_DAYS} days"
cutoff_hour = conn.execute(
    "SELECT strftime('%s','now') - ? * 86400", (RETENTION_DAYS,)
).fetchone()[0]

try:
    cur.execute("DELETE FROM endpoint_results WHERE timestamp < datetime('now', ?)", (cutoff_iso,))
    results_deleted = cur.rowcount
    cur.execute("DELETE FROM endpoint_uptimes WHERE hour_unix_timestamp < ?", (cutoff_hour,))
    uptimes_deleted = cur.rowcount
    cur.execute("DELETE FROM endpoint_events WHERE event_timestamp < datetime('now', ?)", (cutoff_iso,))
    events_deleted = cur.rowcount
    conn.commit()
except Exception as exc:
    print(f'[maintenance] prune failed: {exc}')
    conn.close()
    sys.exit(1)

kept = cur.execute('SELECT COUNT(*) FROM endpoint_results').fetchone()[0]
conn.close()
print(
    f'[maintenance] pruned results={results_deleted} uptimes={uptimes_deleted} '
    f'events={events_deleted}; kept {kept} results (retention {RETENTION_DAYS}d)'
)
