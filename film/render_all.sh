#!/usr/bin/env bash
# Every final frame, in order of importance. Finished frames are skipped, so stop and restart freely.
# renders/final.lock exists while this runs. Two Cycles jobs do not fit on one shared-memory GPU, so each step first waits for other headless Blenders.
cd "$(dirname "$0")/.." || exit 1
X="${BLENDER:-tools/blender/blender.exe}"; B="$X --python-exit-code 1 -b film/build/bellona-final.blend -P film/render.py --"; G='^SHOT|Error|error|line [0-9]+, in'
mkdir -p renders; date > renders/final.lock; trap 'rm -f renders/final.lock' EXIT
gate() { while tasklist 2>/dev/null | grep -qi '^blender.exe'; do sleep 5; done; }
run() { for try in 1 2 3; do gate; echo "== $* $(date +%H:%M)"; $B clip "$@" 2>&1 | grep --line-buffered -E "$G"; [ "${PIPESTATUS[0]}" = 0 ] && return; done; }
[ -f renders/stills/night-mobile.png ] || { gate; $B stills all desktop,mobile 2>&1 | grep --line-buffered -E "$G"; }
[ -f renders/stills/family-mobile.png ] || { gate; $X -b --factory-startup -P film/family.py 2>&1 | grep --line-buffered -E "$G"; }
for c in ${CLIPS:-film doors drawer ice xin xloop}; do for f in desktop mobile; do run "$c" $f; done; done
[ -n "$CLIPS" ] || run turn desktop
echo "ALL DONE $(date +%H:%M)"
