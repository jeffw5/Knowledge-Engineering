#!/usr/bin/env python3
"""Start the KE Roadmap app on http://127.0.0.1:3002/ (standard library only).

    python3 roadmap_server.py            # opens the roadmap in the browser
    python3 roadmap_server.py --no-open
    python3 roadmap_server.py --port 3005
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ke_roadmap.server import main  # noqa: E402

if __name__ == "__main__":
    args = sys.argv[1:]
    opener = [] if "--no-open" in args else ["--open"]
    sys.exit(main([a for a in args if a != "--no-open"] + opener))
