#!/bin/bash
# Starts the KE Roadmap app on http://127.0.0.1:3002/ and opens the roadmap.
# If an older copy of the app is already running, it is stopped first so code changes take effect.
cd "$(dirname "$0")" || exit 1
for pid in $(lsof -tiTCP:3002 -sTCP:LISTEN 2>/dev/null); do
  if ps -o command= -p "$pid" | grep -q roadmap_server.py; then kill "$pid"; sleep 1; fi
done
exec python3 roadmap_server.py
