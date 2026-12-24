#!/usr/bin/env bash
# Last stage of the final render, desktop first, phone at the very end. Waits until the cabin project has finished its desktop film.
# Finished frames are skipped, so stop and restart freely.   bash film/render_rest.sh > renders/final.log 2>&1
cd "$(dirname "$0")/.." || exit 1
X="${BLENDER:-tools/blender/blender.exe}"; B="$X --python-exit-code 1 -b film/build/bellona-final.blend -P film/render.py --"; G='^SHOT|Error|error|line [0-9]+, in'
W="${WAIT_FILE:-../cabin/renders/desktop.done}"; echo "waiting for $W $(date +%H:%M)"; while [ ! -f "$W" ] || [ -f renders/final.lock ]; do sleep 20; done
date > renders/final.lock; trap 'rm -f renders/final.lock' EXIT
gate() { while tasklist 2>/dev/null | grep -qi '^blender.exe'; do sleep 5; done; }
run() { for try in 1 2 3; do gate; echo "== $* $(date +%H:%M)"; $B "$@" 2>&1 | grep --line-buffered -E "$G"; [ "${PIPESTATUS[0]}" = 0 ] && return; done; echo "FAILED $*"; }
run sub film desktop 126-140:2,160-176:2          # the two fast moves into the shelves and out again
for c in doors drawer xin xloop ice turn; do run clip $c desktop; done
echo "DESKTOP DONE $(date +%H:%M)"
[ -n "$NOPHONE" ] || { run clip film mobile; for c in doors drawer ice xin xloop; do run clip $c mobile; done; }
echo "REST DONE $(date +%H:%M)"
