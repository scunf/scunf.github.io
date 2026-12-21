#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
mkdir -p logs
export PATH="/usr/local/bin:$PATH"
if ! command -v altr >/dev/null 2>&1; then
  echo "[$(date -Is)] altr CLI not found" >> logs/tunnel.log
  exit 1
fi
while true; do
  echo "[$(date -Is)] starting tunnel on port 8787" >> logs/tunnel.log
  altr tunnel 8787 -q >> logs/tunnel.log 2>&1
  echo "[$(date -Is)] tunnel exited; restarting after 30s" >> logs/tunnel.log
  sleep 30
done
