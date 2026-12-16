#!/usr/bin/env python3
"""Copy Gatus SQLite history to a Turso (libSQL) archive database.

Gatus keeps only the most recent results on the Fly volume (2016 per
endpoint, about seven days at a five-minute interval). This script ships new
rows incrementally to Turso over its HTTP pipeline API so history survives
local retention and the dashboard keeps working off the local SQLite file.

Environment:
  GATUS_DB             local SQLite path (default /data/gatus.db)
  ARCHIVE_STATE        cursor file (default /data/archive_state.json)
  TURSO_DATABASE_URL   libsql://... or https://... database URL
  TURSO_AUTH_TOKEN     database token
  ARCHIVE_BATCH_ROWS   result rows per HTTP request (default 500)

Current state (after the first full sync):
  endpoint_results and endpoint_result_conditions new rows (by row id)
  endpoint_events (by row id)
  endpoint_uptimes (rolling 2h window so the current hour is updated)
  endpoints (re-upserted every run)
"""

import argparse
import json
import os
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.request

DB = os.environ.get("GATUS_DB", "/data/gatus.db")
STATE_PATH = os.environ.get("ARCHIVE_STATE", "/data/archive_state.json")
URL = os.environ.get("TURSO_DATABASE_URL", "").strip()
TOKEN = os.environ.get("TURSO_AUTH_TOKEN", "").strip()
BATCH_ROWS = int(os.environ.get("ARCHIVE_BATCH_ROWS", "500"))

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS endpoints (
        endpoint_key TEXT PRIMARY KEY,
        endpoint_name TEXT NOT NULL,
        endpoint_group TEXT NOT NULL,
        archived_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS endpoint_results (
        endpoint_key TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        success INTEGER NOT NULL,
        errors TEXT NOT NULL,
        connected INTEGER NOT NULL,
        status INTEGER NOT NULL,
        dns_rcode TEXT NOT NULL,
        certificate_expiration INTEGER NOT NULL,
        domain_expiration INTEGER NOT NULL,
        hostname TEXT NOT NULL,
        ip TEXT NOT NULL,
        duration INTEGER NOT NULL,
        suite_result_id INTEGER,
        PRIMARY KEY (endpoint_key, timestamp)
    )""",
    """CREATE INDEX IF NOT EXISTS idx_archive_results_ts
        ON endpoint_results(timestamp)""",
    """CREATE TABLE IF NOT EXISTS endpoint_result_conditions (
        endpoint_key TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        condition_text TEXT NOT NULL,
        success INTEGER NOT NULL,
        PRIMARY KEY (endpoint_key, timestamp, condition_text)
    )""",
    """CREATE INDEX IF NOT EXISTS idx_archive_conditions_ts
        ON endpoint_result_conditions(timestamp)""",
    """CREATE TABLE IF NOT EXISTS endpoint_events (
        endpoint_key TEXT NOT NULL,
        event_type TEXT NOT NULL,
        event_timestamp TEXT NOT NULL,
        PRIMARY KEY (endpoint_key, event_type, event_timestamp)
    )""",
    """CREATE INDEX IF NOT EXISTS idx_archive_events_ts
        ON endpoint_events(event_timestamp)""",
    """CREATE TABLE IF NOT EXISTS endpoint_uptimes (
        endpoint_key TEXT NOT NULL,
        hour_unix_timestamp INTEGER NOT NULL,
        total_executions INTEGER NOT NULL,
        successful_executions INTEGER NOT NULL,
        total_response_time INTEGER NOT NULL,
        PRIMARY KEY (endpoint_key, hour_unix_timestamp)
    )""",
    """CREATE INDEX IF NOT EXISTS idx_archive_uptimes_ts
        ON endpoint_uptimes(hour_unix_timestamp)""",
]

RESULT_SQL = """INSERT INTO endpoint_results
    (endpoint_key, timestamp, success, errors, connected, status, dns_rcode,
     certificate_expiration, domain_expiration, hostname, ip, duration,
     suite_result_id)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(endpoint_key, timestamp) DO UPDATE SET
        success=excluded.success,
        errors=excluded.errors,
        connected=excluded.connected,
        status=excluded.status,
        dns_rcode=excluded.dns_rcode,
        certificate_expiration=excluded.certificate_expiration,
        domain_expiration=excluded.domain_expiration,
        hostname=excluded.hostname,
        ip=excluded.ip,
        duration=excluded.duration,
        suite_result_id=excluded.suite_result_id"""

CONDITION_SQL = """INSERT INTO endpoint_result_conditions
    (endpoint_key, timestamp, condition_text, success)
    VALUES (?, ?, ?, ?)
    ON CONFLICT(endpoint_key, timestamp, condition_text) DO UPDATE SET
        success=excluded.success"""

EVENT_SQL = """INSERT INTO endpoint_events
    (endpoint_key, event_type, event_timestamp)
    VALUES (?, ?, ?)
    ON CONFLICT(endpoint_key, event_type, event_timestamp) DO NOTHING"""

UPTIME_SQL = """INSERT INTO endpoint_uptimes
    (endpoint_key, hour_unix_timestamp, total_executions,
     successful_executions, total_response_time)
    VALUES (?, ?, ?, ?, ?)
    ON CONFLICT(endpoint_key, hour_unix_timestamp) DO UPDATE SET
        total_executions=excluded.total_executions,
        successful_executions=excluded.successful_executions,
        total_response_time=excluded.total_response_time"""

ENDPOINT_SQL = """INSERT INTO endpoints
    (endpoint_key, endpoint_name, endpoint_group, archived_at)
    VALUES (?, ?, ?, ?)
    ON CONFLICT(endpoint_key) DO UPDATE SET
        endpoint_name=excluded.endpoint_name,
        endpoint_group=excluded.endpoint_group,
        archived_at=excluded.archived_at"""


def normalize_ts(value):
    """Gatus writes Go time.Time strings; make them sortable UTC ISO-8601."""
    if not value:
        return value
    m = re.match(
        r"^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2})(?:\.(\d+))? \+0000 UTC$",
        value,
    )
    if m:
        frac = (m.group(3) or "").ljust(9, "0")[:9]
        return f"{m.group(1)}T{m.group(2)}.{frac}Z"
    return value


def typed_arg(value):
    if value is None:
        return {"type": "null"}
    if isinstance(value, bool):
        return {"type": "integer", "value": "1" if value else "0"}
    if isinstance(value, int):
        return {"type": "integer", "value": str(value)}
    if isinstance(value, float):
        return {"type": "float", "value": repr(value)}
    return {"type": "text", "value": str(value)}


def pipeline_url():
    url = URL
    if url.startswith("libsql://"):
        url = "https://" + url[len("libsql://"):]
    elif url.startswith("wss://"):
        url = "https://" + url[len("wss://"):]
    url = url.rstrip("/")
    if not url.endswith("/v2/pipeline"):
        url += "/v2/pipeline"
    return url


def execute_pipeline(statements, url=None, token=None, attempts=4):
    url = url or pipeline_url()
    token = TOKEN if token is None else token
    requests = [
        {"type": "execute", "stmt": {"sql": sql, "args": [typed_arg(a) for a in args]}}
        for sql, args in statements
    ]
    requests.append({"type": "close"})
    payload = json.dumps({"requests": requests}).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    last_error = None
    for attempt in range(attempts):
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read()
            break
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:500]
            last_error = f"HTTP {exc.code}: {detail}"
            if exc.code in (429, 500, 502, 503, 504) and attempt + 1 < attempts:
                time.sleep(2 * (attempt + 1))
                continue
            raise RuntimeError(last_error) from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = str(exc)
            if attempt + 1 < attempts:
                time.sleep(2 * (attempt + 1))
                continue
            raise RuntimeError(f"Turso request failed: {last_error}") from exc
    else:
        raise RuntimeError(f"Turso request failed: {last_error}")

    data = json.loads(body.decode("utf-8"))
    for i, item in enumerate(data.get("results", [])):
        if item.get("type") == "error":
            raise RuntimeError(f"Turso statement {i} failed: {item.get('error')}")
    return data


def load_state(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_state(path, state):
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=1, sort_keys=True)
    os.replace(tmp, path)


def chunks(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def multi_stmt(sql, rows):
    """Expand a single-row INSERT ... VALUES (?, ...) into a multi-row statement."""
    if not rows:
        return None
    head, tail = sql.split("VALUES ", 1)
    values_part, sep, conflict = tail.partition(" ON CONFLICT")
    ncols = values_part.count("?")
    tuple_sql = "(" + ",".join("?" * ncols) + ")"
    new_sql = head + "VALUES " + ", ".join(tuple_sql for _ in rows) + sep + conflict
    args = tuple(a for row in rows for a in row)
    return new_sql, args


def sync_endpoints(conn, state, now_iso, dry_run=False):
    rows = conn.execute(
        "SELECT endpoint_key, endpoint_name, endpoint_group FROM endpoints"
    ).fetchall()
    if not rows:
        return 0
    # Keep a small, stable set: endpoint metadata can change without affecting keys.
    values = [(key, name, group, now_iso) for key, name, group in rows]
    if not dry_run:
        execute_pipeline([multi_stmt(ENDPOINT_SQL, values)])
    state["endpoints_count"] = len(rows)
    return len(rows)


def sync_results(conn, state, dry_run=False):
    # Local row ids are monotonically increasing. If the DB was rebuilt and ids
    # restarted lower than the cursor, reset and replay from the start.
    max_id = conn.execute("SELECT COALESCE(MAX(endpoint_result_id), 0) FROM endpoint_results").fetchone()[0]
    cursor = int(state.get("result_cursor", 0))
    if cursor > max_id:
        cursor = 0
    processed = 0
    while True:
        rows = conn.execute(
            """SELECT r.endpoint_result_id, e.endpoint_key, r.timestamp, r.success,
                      r.errors, r.connected, r.status, r.dns_rcode,
                      r.certificate_expiration, r.domain_expiration, r.hostname,
                      r.ip, r.duration, r.suite_result_id
               FROM endpoint_results r
               JOIN endpoints e ON e.endpoint_id = r.endpoint_id
               WHERE r.endpoint_result_id > ?
               ORDER BY r.endpoint_result_id
               LIMIT ?""",
            (cursor, BATCH_ROWS),
        ).fetchall()
        if not rows:
            break
        ids = [r[0] for r in rows]
        placeholders = ",".join("?" for _ in ids)
        cond_rows = conn.execute(
            f"""SELECT endpoint_result_id, condition, success
                FROM endpoint_result_conditions
                WHERE endpoint_result_id IN ({placeholders})""",
            ids,
        ).fetchall()
        cond_by_result = {}
        for rid, cond, success in cond_rows:
            cond_by_result.setdefault(rid, []).append((cond, success))

        result_values = []
        cond_values = []
        for r in rows:
            rid, key, ts = r[0], r[1], normalize_ts(r[2])
            result_values.append((key, ts) + tuple(r[3:10]) + (r[10], r[11], r[12], r[13]))
            for cond, success in cond_by_result.get(rid, []):
                cond_values.append((key, ts, cond, success))

        if not dry_run:
            stmts = [multi_stmt(RESULT_SQL, result_values)]
            if cond_values:
                stmts.extend(multi_stmt(CONDITION_SQL, batch) for batch in chunks(cond_values, max(BATCH_ROWS, 1)))
            execute_pipeline(stmts)
        cursor = ids[-1]
        processed += len(rows)
        # Save progress after every batch so an interrupted backfill resumes.
        if not dry_run:
            state["result_cursor"] = cursor
            save_state(STATE_PATH, state)
        if len(rows) < BATCH_ROWS:
            break
    if not dry_run:
        state["result_cursor"] = cursor
    return processed


def sync_events(conn, state, dry_run=False):
    max_id = conn.execute("SELECT COALESCE(MAX(endpoint_event_id), 0) FROM endpoint_events").fetchone()[0]
    cursor = int(state.get("event_cursor", 0))
    if cursor > max_id:
        cursor = 0
    processed = 0
    while True:
        rows = conn.execute(
            """SELECT ev.endpoint_event_id, e.endpoint_key, ev.event_type, ev.event_timestamp
               FROM endpoint_events ev
               JOIN endpoints e ON e.endpoint_id = ev.endpoint_id
               WHERE ev.endpoint_event_id > ?
               ORDER BY ev.endpoint_event_id
               LIMIT ?""",
            (cursor, BATCH_ROWS),
        ).fetchall()
        if not rows:
            break
        values = [
            (key, event_type, normalize_ts(ts))
            for _, key, event_type, ts in rows
        ]
        if not dry_run:
            execute_pipeline([multi_stmt(EVENT_SQL, batch) for batch in chunks(values, max(BATCH_ROWS, 1))])
            cursor = rows[-1][0]
            state["event_cursor"] = cursor
            save_state(STATE_PATH, state)
        processed += len(rows)
        if len(rows) < BATCH_ROWS:
            break
    if not dry_run:
        state["event_cursor"] = cursor
    return processed


def sync_uptimes(conn, state, dry_run=False):
    max_hour = conn.execute("SELECT COALESCE(MAX(hour_unix_timestamp), 0) FROM endpoint_uptimes").fetchone()[0]
    cursor = int(state.get("uptime_cursor", 0))
    if cursor > max_hour + 7200:
        cursor = 0
    # Replay the last two hours on every run: the current hour bucket is
    # rewritten by Gatus as new probes land.
    start = 0 if cursor == 0 else max(0, cursor - 7200)
    rows = conn.execute(
        """SELECT e.endpoint_key, u.hour_unix_timestamp, u.total_executions,
                  u.successful_executions, u.total_response_time
           FROM endpoint_uptimes u
           JOIN endpoints e ON e.endpoint_id = u.endpoint_id
           WHERE u.hour_unix_timestamp >= ?
           ORDER BY u.hour_unix_timestamp, e.endpoint_key""",
        (start,),
    ).fetchall()
    if not rows:
        return 0
    values = [tuple(r) for r in rows]
    if not dry_run:
        execute_pipeline([multi_stmt(UPTIME_SQL, batch) for batch in chunks(values, max(BATCH_ROWS, 1))])
        state["uptime_cursor"] = max(int(r[1]) for r in rows)
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true",
                        help="ignore cursors and replay all local rows")
    parser.add_argument("--dry-run", action="store_true",
                        help="read and count without sending to Turso")
    args = parser.parse_args()

    if not os.path.exists(DB):
        print(f"[archive] local DB missing: {DB}")
        return 0
    if not args.dry_run and (not URL or not TOKEN):
        print("[archive] TURSO_DATABASE_URL / TURSO_AUTH_TOKEN not set; skipping")
        return 1

    state = {} if args.full else load_state(STATE_PATH)
    conn = sqlite3.connect(DB, timeout=30)
    conn.execute("PRAGMA busy_timeout = 30000")
    now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    if not args.dry_run:
        execute_pipeline([(sql, []) for sql in SCHEMA])

    n_endpoints = sync_endpoints(conn, state, now_iso, args.dry_run)
    n_results = sync_results(conn, state, args.dry_run)
    n_events = sync_events(conn, state, args.dry_run)
    n_uptimes = sync_uptimes(conn, state, args.dry_run)
    if not args.dry_run:
        state["last_run"] = now_iso
        save_state(STATE_PATH, state)
    conn.close()
    print(
        f"[archive] endpoints={n_endpoints} results={n_results} "
        f"events={n_events} uptimes={n_uptimes}"
        + (" (dry-run)" if args.dry_run else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
