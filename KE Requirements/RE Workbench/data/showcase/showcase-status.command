#!/bin/bash
# Double-click to see what each RE Workbench repository in GraphDB holds now. Changes nothing.
cd "$(dirname "$0")" || exit 1
python3 load_showcase.py --status
echo
read -n 1 -s -r -p "Press any key to close this window."
