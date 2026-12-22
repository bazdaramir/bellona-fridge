#!/usr/bin/env bash
# Every final frame, in order of importance. Finished frames are skipped, so stop and restart freely.
cd "$(dirname "$0")/.." || exit 1
B="${BLENDER:-tools/blender/blender.exe} -b film/build/bellona.blend -P film/render.py --"; G='^SHOT|Error|line [0-9]+, in'
run() { echo "== $* $(date +%H:%M)"; $B clip "$@" 2>&1 | grep --line-buffered -E "$G"; }
[ -f renders/stills/night-mobile.png ] || $B stills all desktop,mobile 2>&1 | grep --line-buffered -E "$G"
[ -f renders/stills/family-mobile.png ] || ${BLENDER:-tools/blender/blender.exe} -b --factory-startup -P film/family.py 2>&1 | grep --line-buffered -E "$G"
for f in mobile desktop; do run film $f; done
for c in doors drawer ice xin xloop; do for f in mobile desktop; do run $c $f; done; done
run turn desktop
echo "ALL DONE $(date +%H:%M)"
