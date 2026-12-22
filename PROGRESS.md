# PROGRESS (resume notes)

## Machine
- Intel Core Ultra 7 155H, Intel Arc iGPU, 15.5 GB RAM shared with the GPU. Only one Blender at a time: two fill the memory and both crawl.
- Blender 4.2.23 LTS portable in tools/blender (not in git). Cycles runs on the GPU through oneAPI. ffmpeg 9.1.

## Order of work
1. node film/fetch.mjs (CC0 scans), node film/glyphs.mjs (outlines; output kept in assets/font)
2. blender -P film/mist.py (fluid, about 4.5 min), film/ice.py (rigid bodies)
3. blender -P film/render.py -- build
4. film/render_all.sh : every final frame; finished frames are skipped, so it can be stopped and restarted
5. blender -P film/track.py, then in web/: npm run frames, npm run build, npm run check

## State
- [x] 1.1 setup  [x] 1.2-1.5 model, materials, light  [x] mist and ice solved  [x] film animation  [x] five rounds (film/rounds)  [ ] final render: running since 2026-12-22 17:32, log in renders/final.log, scene frozen as film/build/bellona-final.blend
- [x] website code  [ ] final frames in the website  [ ] tests  [ ] publish to bazdaramir/bellona-fridge
