#!/usr/bin/env bash
# Second stage of the final render: everything after the desktop film. Waits until the cabin project has finished its desktop film.
# Finished frames are skipped, so stop and restart freely.   bash film/render_rest.sh > renders/final.log 2>&1
cd "$(dirname "$0")/.." || exit 1
X="${BLENDER:-tools/blender/blender.exe}"; B="$X --python-exit-code 1 -b film/build/bellona-final.blend -P film/render.py --"; G='^SHOT|Error|error|line [0-9]+, in'
W="${WAIT_FILE:-../cabin/renders/desktop.done}"; echo "waiting for $W $(date +%H:%M)"; while [ ! -f "$W" ]; do sleep 20; done
date > renders/final.lock; trap 'rm -f renders/final.lock' EXIT
gate() { while tasklist 2>/dev/null | grep -qi '^blender.exe'; do sleep 5; done; }
run() { for try in 1 2 3; do gate; echo "== $* $(date +%H:%M)"; $B clip "$@" 2>&1 | grep --line-buffered -E "$G"; [ "${PIPESTATUS[0]}" = 0 ] && return; done; echo "FAILED $*"; }
run film mobile
for c in doors drawer ice xin xloop; do for f in desktop mobile; do run "$c" $f; done; done
run turn desktop
echo "REST DONE $(date +%H:%M)"
