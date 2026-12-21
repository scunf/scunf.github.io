#!/usr/bin/env bash
tmux kill-session -t wusi-blog-comments 2>/dev/null || true
echo "stopped"
