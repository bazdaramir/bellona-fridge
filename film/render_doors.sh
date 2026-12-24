#!/usr/bin/env bash
# Follows a running render_smooth.sh without giving the GPU away in between: twice as many frames while the doors open.   bash film/render_doors.sh
cd "$(dirname "$0")/.." || exit 1
until grep -qE 'EXTRA DONE|FAILED' renders/extra.log; do sleep 2; done; date > renders/final.lock
exec bash film/render_smooth.sh desktop 84-126:2
