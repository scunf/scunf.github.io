#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
export PATH="/usr/local/bin:$PATH"
echo "--- tmux ---"
tmux ls 2>&1 || true
echo "--- health ---"
curl -fsS --max-time 5 http://127.0.0.1:8787/api/health 2>&1 || true
echo
echo "--- tunnel log (tail) ---"
tail -n 8 logs/tunnel.log 2>/dev/null || true
echo "--- api log (tail) ---"
tail -n 8 logs/api.log 2>/dev/null || true
