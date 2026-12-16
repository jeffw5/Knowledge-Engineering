#!/usr/bin/env python3
"""Start the Semantic Services Workbench, the same way proxy.py starts the KE Workbench.

    python3 proxy.py              # serves this folder's index.html at http://localhost:3001/ and opens it
    python3 proxy.py --port 3005  # another port
    python3 proxy.py --demo       # sample data and scripted agents, no API calls
    python3 proxy.py --no-open    # don't open the browser

Runs, the agent registry, the document library and releases are stored in this folder
(runs/, registry/, docs/, releases/). Port 3001 keeps it clear of the KE Workbench on 3000.
Activate the project's virtual environment first so the anthropic package is available.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from ke_fabric.web.server import main  # noqa: E402

if __name__ == "__main__":
    args = sys.argv[1:]
    opener = [] if "--no-open" in args else ["--open"]
    args = [a for a in args if a != "--no-open"]
    sys.exit(main(["--home", str(HERE), "--port", "3001", *opener, *args]))
