#!/bin/bash
# Double-click in Finder to stop the Knowledge-Engineering servers that start.command started:
# the repository server (port 3000), KE Semantic Services (3001), KE Roadmap (3002) and the old RE Workbench server (8765).
# GraphDB keeps running.
PORT="${PORT:-3000}"
stopped=0
for p in "$PORT" 3001 3002 8765; do
  pids=$(lsof -ti "tcp:$p" -sTCP:LISTEN 2>/dev/null)
  if [ -n "$pids" ]; then echo "stopping port $p ($pids)"; kill $pids 2>/dev/null; stopped=1; fi
done
sleep 1
for p in "$PORT" 3001 3002 8765; do
  pids=$(lsof -ti "tcp:$p" -sTCP:LISTEN 2>/dev/null); [ -n "$pids" ] && kill -9 $pids 2>/dev/null
done
rm -f "$HOME/Library/Logs/Knowledge-Engineering/"*.pid
[ $stopped = 1 ] && echo "Stopped." || echo "Nothing was running."
