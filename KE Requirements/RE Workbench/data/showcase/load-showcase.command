#!/bin/bash
# Double-click to populate GraphDB with the RE Workbench showcase data (GraphDB must be running).
# To take it out again: open Terminal here and run  python3 load_showcase.py --remove
cd "$(dirname "$0")" || exit 1
python3 load_showcase.py "$@"
echo
read -n 1 -s -r -p "Press any key to close this window."
