#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p logs data
SESSION="wusi-blog-comments"

# An Altare quick tunnel reuses its public address when the previous one is
# offline. When the old process has just been stopped, the control plane can
# still report it as online for a short while, so wait before starting a new
# tunnel (up to 60 seconds) to avoid accidentally getting a different address.
wait_for_offline_tunnel() {
  for _ in $(seq 1 60); do
    if ! altr tunnel ls --json 2>/dev/null | python3 -c 'import json, sys
try:
    tunnels = json.load(sys.stdin)
except Exception:
    sys.exit(1)
sys.exit(0 if any(t.get("status") == "online" for t in tunnels) else 1)'; then
      return 0
    fi
    sleep 1
  done
  return 0
}

if tmux has-session -t "$SESSION" 2>/dev/null; then
  echo "already running"
else
  tmux new-session -d -s "$SESSION" -n api "$PWD/run-api.sh"
  wait_for_offline_tunnel
  tmux new-window -t "$SESSION" -n tunnel "$PWD/run-tunnel.sh"
fi
sleep 2
if curl -fsS --max-time 5 http://127.0.0.1:8787/api/health >/dev/null 2>&1; then
  echo "API: running"
else
  echo "API: not reachable yet (check logs/api.log)"
fi
