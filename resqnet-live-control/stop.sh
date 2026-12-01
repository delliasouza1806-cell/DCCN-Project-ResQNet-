#!/bin/bash
cd "$(dirname "$0")"
echo "=== Stopping ResQNet Live Control Centre ==="
[ -f .backend.pid ] && kill $(cat .backend.pid) 2>/dev/null && echo "  Backend stopped" && rm -f .backend.pid
[ -f .frontend.pid ] && kill $(cat .frontend.pid) 2>/dev/null && echo "  Frontend stopped" && rm -f .frontend.pid
echo "Done."
