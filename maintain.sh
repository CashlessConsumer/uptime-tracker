#!/bin/sh
set -e
echo "[maintain] $(date -u +%Y-%m-%dT%H:%M:%SZ)"
python3 /maintain.py
