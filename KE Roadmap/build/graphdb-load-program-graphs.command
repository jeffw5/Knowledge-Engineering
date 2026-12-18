#!/bin/bash
# Loads the KE Roadmap program graphs into GraphDB (default http://localhost:7200, repository value-kb).
# Reads graphs.json next to the TTL files: PUT replaces a graph, POST appends (used for the ontology additions).
# Usage: double-click, or   GRAPHDB=http://localhost:7200 REPO=value-kb ./graphdb-load-program-graphs.command
set -euo pipefail
if [[ "${1:-}" != "--force" ]]; then
  echo "The KE Roadmap app (KE Roadmap/app) now owns the program graphs in GraphDB."
  echo "Loading the step 0 files would overwrite changes made in the app. Use the app's Export and Publish instead."
  echo "To load the step 0 graphs anyway: $0 --force"
  exit 1
fi
HERE="$(cd "$(dirname "$0")" && pwd)"
GRAPHS="$HERE/../graphs"
GRAPHDB="${GRAPHDB:-http://localhost:7200}"
REPO="${REPO:-value-kb}"

echo "Rebuilding graphs from the repository…"
python3 "$HERE/build_program_graphs.py" || { echo "Build or checks failed; nothing loaded."; exit 1; }

python3 - "$GRAPHS/graphs.json" <<'PY' | while IFS=$'\t' read -r method graph file; do
import json, sys
for g in json.load(open(sys.argv[1]))["graphs"]:
    print(f'{g["method"]}\t{g["graph"]}\t{g["file"]}')
PY
  enc=$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1],safe=""))' "$graph")
  code=$(curl -s -o /tmp/ke-load.out -w '%{http_code}' -X "$method" \
    -H 'Content-Type: text/turtle;charset=UTF-8' --data-binary @"$GRAPHS/$file" \
    "$GRAPHDB/repositories/$REPO/rdf-graphs/service?graph=$enc")
  if [[ "$code" =~ ^2 ]]; then echo "  $method $file → <$graph>  ok"; else echo "  $method $file → <$graph>  HTTP $code"; cat /tmp/ke-load.out; exit 1; fi
done
echo "Done. Check: SELECT ?g (COUNT(*) AS ?n) WHERE { GRAPH ?g { ?s ?p ?o } FILTER(STRSTARTS(STR(?g),'https://www.insperity.com/resource/delivery-roadmap/')) } GROUP BY ?g"
