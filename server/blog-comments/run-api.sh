#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
mkdir -p logs data
export PATH="/usr/local/bin:$PATH"
while true; do
  echo "[$(date -Is)] starting api" >> logs/api.log
  python3 server.py >> logs/api.log 2>&1
  code=$?
  echo "[$(date -Is)] api exited code=$code; restarting" >> logs/api.log
  sleep 2
done
