#!/bin/sh
set -e
echo "[backup] Running at $(date -u +%Y-%m-%dT%H:%M:%SZ)"
python3 /backup.py
