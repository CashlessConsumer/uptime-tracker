#!/bin/sh
set -e
echo "[archive] $(date -u +%Y-%m-%dT%H:%M:%SZ)"
python3 /archive.py
