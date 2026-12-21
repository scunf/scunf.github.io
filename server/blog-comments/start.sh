#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p logs data
SESSION="wusi-blog-comments"
if tmux has-session -t "$SESSION" 2>/dev/null; then
  echo "already running"
else
  tmux new-session -d -s "$SESSION" -n api "$PWD/run-api.sh"
  tmux new-window -t "$SESSION" -n tunnel "$PWD/run-tunnel.sh"
fi
sleep 2
if curl -fsS --max-time 5 http://127.0.0.1:8787/api/health >/dev/null 2>&1; then
  echo "API: running"
else
  echo "API: not reachable yet (check logs/api.log)"
fi
