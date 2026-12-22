#!/bin/bash
# film/round.sh N  : ten stills for one art-direction round
cd "$(dirname "$0")/.."; tools/blender/blender.exe -b film/build/bellona.blend -P film/render.py -- look ${2:-front,tq,side,open,macro,handle,hinge,display,explode,end} 1280 48 film/rounds/round$1 2>&1 | grep --line-buffered -E '^SHOT|Error|line [0-9]+, in'
