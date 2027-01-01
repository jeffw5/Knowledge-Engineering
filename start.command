#!/bin/bash
# The one start command for the Knowledge-Engineering repository: every workbench and the whole ecosystem.
# Double-click in Finder to (re)start everything, in the background.
#
#   1. Stops anything still listening on the servers' ports (3000, 3001, 3002 and the old RE Workbench port 8765),
#      so no old instance keeps running or overlaps.
#   2. Checks GraphDB on :7200 and, if it is down, starts GraphDB Desktop (or `graphdb -d` if that is installed).
#      GraphDB itself is never stopped.
#   3. Starts, in the background with logs instead of terminal windows:
#        serve.py                          the repository at http://localhost:3000/ (KE Workbench, KE Governance,
#                                          RE Workbench, SAE Dashboard; /graphdb, /api/ingest, /architecture)
#        KE Semantic Services/proxy.py     the Semantic Services Workbench at http://localhost:3001/
#        KE Roadmap/app/roadmap_server.py  the KE Roadmap at http://127.0.0.1:3002/
#   4. Makes sure the RE Workbench data is in GraphDB: creates any missing repository, loads the Customer 360 model,
#      and loads the showcase data (synthetic) when the instance repositories and the REG are empty. Real data is never
#      touched: if any is there, this step only says so.  (KE Requirements/RE Workbench/data/showcase/load_showcase.py)
#   5. Waits until all three servers answer, then opens the SAE Dashboard and the RE Workbench.
#
# Logs: ~/Library/Logs/Knowledge-Engineering/   Stop everything: stop.command in this folder.
# Settings: KE_ROOT, GRAPHDB_URL and PORT are passed to serve.py as usual.

cd "$(dirname "$0")"
ROOT="$(pwd)"
LOGS="$HOME/Library/Logs/Knowledge-Engineering"
mkdir -p "$LOGS"
PORT="${PORT:-3000}"
SSA_PORT=3001
ROADMAP_PORT=3002
PORTS="$PORT $SSA_PORT $ROADMAP_PORT 8765"
GRAPHDB="${GRAPHDB_URL:-http://127.0.0.1:7200}"

say() { printf '%s\n' "$*"; }
listening() { lsof -ti "tcp:$1" -sTCP:LISTEN 2>/dev/null; }
answers() { curl -s -o /dev/null --max-time 2 "$1"; }

say "Knowledge-Engineering: clean restart"
say ""

# 1. stop old instances
for p in $PORTS; do
  pids=$(listening "$p")
  if [ -n "$pids" ]; then
    say "  stopping the old server on port $p ($pids)"
    kill $pids 2>/dev/null
  fi
done
for i in 1 2 3 4 5 6 7 8 9 10; do
  busy=""; for p in $PORTS; do busy="$busy$(listening "$p")"; done
  [ -z "$busy" ] && break
  sleep 0.5
done
for p in $PORTS; do
  pids=$(listening "$p"); [ -n "$pids" ] && { say "  port $p still busy, forcing it ($pids)"; kill -9 $pids 2>/dev/null; }
done

# 2. GraphDB
if answers "$GRAPHDB/rest/repositories"; then
  say "✓ GraphDB is running ($GRAPHDB)"
else
  say "  GraphDB is not answering at $GRAPHDB; starting it"
  if open -a "GraphDB Desktop" 2>/dev/null || open -a "GraphDB" 2>/dev/null; then
    :
  elif command -v graphdb >/dev/null 2>&1; then
    graphdb -d >"$LOGS/graphdb.log" 2>&1
  else
    say "  ✗ couldn't find GraphDB Desktop or the graphdb command; start GraphDB yourself"
  fi
  for i in $(seq 1 60); do answers "$GRAPHDB/rest/repositories" && break; sleep 1; done
  answers "$GRAPHDB/rest/repositories" && say "✓ GraphDB is running" || say "  ✗ GraphDB is still not answering; the pages work, the GraphDB tools show offline"
fi

# 2b. RE Workbench data: repositories, the Customer 360 model and, into an empty GraphDB, the showcase data
SHOW="$ROOT/KE Requirements/RE Workbench/data/showcase/load_showcase.py"
if [ -f "$SHOW" ] && answers "$GRAPHDB/rest/repositories"; then
  say "  checking the RE Workbench data in GraphDB…"
  GRAPHDB_URL="$GRAPHDB" python3 "$SHOW" --if-needed 2>&1 | tee "$LOGS/showcase.log" | sed 's/^/    /'
fi

# 3. start the servers in the background
# A double-clicked .command does not read your shell profile, so pick up the Anthropic API key (needed by the
# Semantic Services Workbench's agents and the KE Workbench's "Write with Claude") from ~/.ke-workbench.env, or
# else from your login shell's environment. The key is never printed.
if [ -z "$ANTHROPIC_API_KEY" ] && [ -f "$HOME/.ke-workbench.env" ]; then
  k=$(grep -E '^(export )?ANTHROPIC_API_KEY=' "$HOME/.ke-workbench.env" | tail -1 | sed -E 's/^(export )?ANTHROPIC_API_KEY=//; s/^["'"'"']//; s/["'"'"']$//')
  [ -n "$k" ] && export ANTHROPIC_API_KEY="$k"
fi
if [ -z "$ANTHROPIC_API_KEY" ] && command -v zsh >/dev/null 2>&1; then
  k=$(zsh -lic 'printf %s "$ANTHROPIC_API_KEY"' 2>/dev/null </dev/null)
  [ -n "$k" ] && export ANTHROPIC_API_KEY="$k"
fi
[ -n "$ANTHROPIC_API_KEY" ] && say "✓ Anthropic API key found" || say "  no ANTHROPIC_API_KEY found (in ~/.ke-workbench.env or your shell profile): the agents can't run until it is set"

nohup python3 serve.py >"$LOGS/serve.log" 2>&1 &
echo $! >"$LOGS/serve.pid"

SSA="$ROOT/KE Semantic Services"
if [ -f "$SSA/proxy.py" ]; then
  (
    cd "$SSA"
    [ -f .venv/bin/activate ] && source .venv/bin/activate
    nohup python3 proxy.py --no-open >"$LOGS/semantic-services.log" 2>&1 &
    echo $! >"$LOGS/semantic-services.pid"
  )
fi

ROADMAP="$ROOT/KE Roadmap/app"
if [ -f "$ROADMAP/roadmap_server.py" ]; then
  (
    cd "$ROADMAP"
    nohup python3 roadmap_server.py --port "$ROADMAP_PORT" >"$LOGS/roadmap.log" 2>&1 &
    echo $! >"$LOGS/roadmap.pid"
  )
fi

# 5. wait for them, then open the dashboard and the RE Workbench
ok_serve=no; ok_ssa=no; ok_roadmap=no
for i in $(seq 1 80); do
  answers "http://localhost:$PORT/" && ok_serve=yes
  answers "http://localhost:$SSA_PORT/" && ok_ssa=yes
  answers "http://127.0.0.1:$ROADMAP_PORT/" && ok_roadmap=yes
  [ "$ok_serve" = yes ] && [ "$ok_ssa" = yes ] && [ "$ok_roadmap" = yes ] && break
  sleep 0.5
done
say ""
[ "$ok_serve" = yes ] && say "✓ Repository        http://localhost:$PORT/   (SAE Dashboard, KE Workbench, KE Governance, RE Workbench)" \
                      || say "✗ Repository server did not start: see $LOGS/serve.log"
[ "$ok_ssa" = yes ]   && say "✓ Semantic Services http://localhost:$SSA_PORT/   (Semantic Services Workbench)" \
                      || say "✗ Semantic Services did not start: see $LOGS/semantic-services.log"
[ "$ok_roadmap" = yes ] && say "✓ KE Roadmap        http://127.0.0.1:$ROADMAP_PORT/web/roadmap.html" \
                        || say "✗ KE Roadmap did not start: see $LOGS/roadmap.log"
[ "$ok_serve" = yes ] && open "http://localhost:$PORT/Semantic%20Ecosystem/SAE%20Dashboard.html"
[ "$ok_serve" = yes ] && open "http://localhost:$PORT/KE%20Requirements/RE%20Workbench/"
say ""
say "Everything runs in the background. You can close this window."
say "Logs: $LOGS    Stop everything: stop.command"
