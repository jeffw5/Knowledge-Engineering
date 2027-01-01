#!/bin/bash
# The KE Workbench now starts with everything else: this hands over to start.command in the
# Knowledge-Engineering folder, the one start command. The KE Workbench is then at http://localhost:3000/KE%20Workbench/
exec "$(cd "$(dirname "$0")/.." && pwd)/start.command"
