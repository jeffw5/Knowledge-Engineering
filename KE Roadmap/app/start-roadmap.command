#!/bin/bash
# The KE Roadmap now starts with everything else: this hands over to start.command in the
# Knowledge-Engineering folder, the one start command. The roadmap is then at http://127.0.0.1:3002/web/roadmap.html
exec "$(cd "$(dirname "$0")/../.." && pwd)/start.command"
