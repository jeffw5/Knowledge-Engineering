#!/bin/bash
# Double-click to replace everything in the RE Workbench's instance repositories and REG with the showcase data.
# It lists what it will delete and asks you to type yes first. The Customer 360 model and the REG ontology stay.
cd "$(dirname "$0")" || exit 1
python3 load_showcase.py --replace
echo
read -n 1 -s -r -p "Press any key to close this window."
