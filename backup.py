import sqlite3, os, json, urllib.request, sys, shutil

DB = '/data/gatus.db'
TURSO_URL = os.environ.get('TURSO_URL', '')
TURSO_TOKEN = os.environ.get('TURSO_TOKEN', '')

if not os.path.exists(DB):
    sys.exit(0)

try:
    src = DB
    shutil.copy2(src, '/tmp/gatus_pipe.db')
except Exception as e:
    print(f'[backup] Copy failed: {e}')
    sys.exit(1)

if not TURSO_URL or not TURSO_TOKEN:
    print('[backup] Local snapshot only — no Turso configured')
    sys.exit(0)

conn = sqlite3.connect('/tmp/gatus_pipe.db')
statements = []
for line in conn.iterdump():
    if line.startswith('INSERT INTO') or line.startswith('CREATE TABLE'):
        statements.append(line)
conn.close()

BATCH = 50
for i in range(0, len(statements), BATCH):
    batch = statements[i:i+BATCH]
    sql = 'BEGIN TRANSACTION;' + chr(10) + chr(10).join(batch) + chr(10) + 'COMMIT;'
    body = json.dumps({'requests': [{'type': 'execute', 'stmt': {'sql': sql}}]}).encode()
    req = urllib.request.Request(
        f'{TURSO_URL}/v2/pipeline',
        data=body,
        headers={
            'Authorization': f'Bearer {TURSO_TOKEN}',
            'Content-Type': 'application/json'
        },
        method='POST'
    )
    try:
        resp = urllib.request.urlopen(req, timeout=30)
        print(f'[backup] Batch {i//BATCH+1}/{(len(statements)+BATCH-1)//BATCH} OK ({resp.status})')
    except Exception as e:
        print(f'[backup] Batch {i//BATCH+1} failed: {e}')

os.remove('/tmp/gatus_pipe.db')
print('[backup] Done')
