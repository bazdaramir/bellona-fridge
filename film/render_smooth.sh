#!/usr/bin/env bash
# Extra true frames for a smoother film: four times as many while the fridge turns, twice as many while it opens into layers.
# Finished frames are skipped.   bash film/render_smooth.sh [desktop|mobile] [spec]
cd "$(dirname "$0")/.." || exit 1
X="${BLENDER:-tools/blender/blender.exe}"; F=${1:-desktop}; [ "$F" = desktop ] && D='28-72:4,22-28:2,72-84:2,176-196:2,224-248:2' || D='18-46:4,14-18:2,46-54:2,113-126:2,144-160:2'
date > renders/final.lock; trap 'rm -f renders/final.lock' EXIT; while tasklist 2>/dev/null | grep -qi '^blender.exe'; do sleep 5; done
for try in 1 2 3; do echo "== extra $F $(date +%H:%M)"; "$X" --python-exit-code 1 -b film/build/bellona-final.blend -P film/render.py -- sub film "$F" "${2:-$D}" 2>&1 | grep --line-buffered -E '^SHOT|Error|error|line [0-9]+, in'; [ "${PIPESTATUS[0]}" = 0 ] && { echo "EXTRA DONE $(date +%H:%M)"; exit 0; }; done; echo FAILED
