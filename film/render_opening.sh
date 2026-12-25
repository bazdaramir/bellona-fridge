#!/usr/bin/env bash
# New opening (light in the door seams) as whole frames, then only the wordmark for every other picture. Finished work is skipped.
cd "$(dirname "$0")/.." || exit 1
X="${BLENDER:-tools/blender/blender.exe}"; B="$X --python-exit-code 1 -b film/build/bellona-en.blend -P"; G='^SHOT|Error|error:|line [0-9]+, in|DONE'
L=renders/opening.raw
# starts again when nothing was finished for 90 seconds (a hanging picture gets a slightly different crop, see badge.py)
run() {
  for n in $(seq 40); do
    echo "== $* $(date +%H:%M)"; : > $L; $B "$@" > $L 2>&1 & p=$!; last=0; idle=0
    while kill -0 $p 2>/dev/null; do sleep 3; c=$(grep -cE '^(SHOT|BADGE)' $L); if [ "$c" != "$last" ]; then last=$c; idle=0; else idle=$((idle + 3)); fi; [ $idle -gt ${STALL:-90} ] && { echo "STALL $(grep -aoE 'Fra:[0-9]+' $L | tail -1)"; kill -9 $p; break; }; done
    wait $p; code=$?; grep -E "$G" $L; [ $code = 0 ] && return
  done
}
LAST=28 OUT=open run film/render.py -- clip film desktop
OUT=open run film/render.py -- sub film desktop 0-14:2,14-28:4
STALL=40 run film/badge.py -- film_desktop
STALL=40 run film/badge.py -- stills turn_desktop doors_desktop drawer_desktop ice_desktop xin_desktop xloop_desktop
LAST=18 OUT=open run film/render.py -- clip film mobile
STALL=40 run film/badge.py -- film_mobile doors_mobile drawer_mobile ice_mobile xin_mobile xloop_mobile
echo "OPENING DONE $(date +%H:%M)"
