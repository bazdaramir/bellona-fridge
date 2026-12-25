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

## Render order (user, 2026-12-22 23:32)
- [x] film_desktop 280/280 final (211 min). Checked: complete, right size, light jumps are only the light sweep and the fast camera moves.
- [ ] then the cabin project's desktop film uses the GPU. film/render_rest.sh waits for ../cabin/renders/desktop.done, then renders film mobile (95/180 done), doors, drawer, ice, xin, xloop, turn.
- [ ] after each finished clip: copy renders/final/<clip> over renders/preview/<clip>, `cd web && node tools/frames.mjs preview <clip>`, build, tests, push. At the end: README numbers, docs and og pictures.

## Smoother film (user, 2026-12-23 00:05)
- Optical-flow in-between frames were tried (renders/flow.py) and rejected: torn edges and stains. Only true frames are used.
- web: player.ts handles uneven frame spacing (frames.json `x`, files 028_25.avif), film.ts mixes two neighbours while moving, play.ts runs 19 s instead of 27 s.
- [ ] film/render_smooth.sh desktop: 194 extra frames (turn x4, layers x2, about 65 min) into renders/extra/film_desktop. Then `node tools/frames.mjs preview film`, build, tests, push. Same for mobile later.
- [x] 145 of the 194 extra frames (whole turn x4) are in the site: 425 frames, 13.6 MB avif.
- [x] 410 of the 506 frames below are in the site: 835 frames, 30.8 MB avif (37 KB each).
- [x] 2026-12-24: the remaining 506 extra frames (doors, zooms, layers x4, the slow parts x2) render on a Colab T4 with the same scene and scripts; they come back as hero_NN.zip and go into renders/extra/film_desktop, then encode, build, tests, push.

## New first page (user, 2026-12-25)
- BELLONA in English as own lettering (src/mark.ts), full width on the first screen; it travels up and becomes the logo (src/head.ts). Font Estedad with light headlines instead of Vazirmatn 900.
- Menu with every section, chapter line under the film, small line drawings on the machine buttons, big dimensions above the table, "order in this colour". Ideas seen at Gaggenau, Fisher & Paykel and Sub-Zero; nothing copied.

## New opening and English name on the door (user, 2026-12-25)
- [x] All 651 in-between frames are here: 931 desktop frames.
- [x] The user's picture is the start of the film: the closed door in the dark, light only in its seams (animate.py film(), t < .1). 84 frames rendered whole into renders/open/.
- [x] BELLONA on the door: film/wordmark.py, fridge.wordmark(); scene film/build/bellona-en.blend (`render.py -- relabel`). Every other picture gets only the small piece of door around the name (film/badge.py -> renders/badge/), laid over by web/tools/badge.mjs while encoding.
- The laptop's graphics driver hangs on some of these small pieces; film/render_opening.sh kills and retries, but the T4 on Colab did the rest in a few minutes (renders/colab/badge/badges.py).
- [x] Phone clips have the new opening and name too.
- On low screens film.ts shows the foot of the picture at the opening, so the lit seam stays above the lettering.

## Denser turn on the first screen (user, 2026-12-25)
- [x] 228 more true frames, 15-72 at every eighth (renders/colab/turn/turn.py on a Colab T4, 21 min, scene bellona-en.blend). Name pieces for them too (tb.py): without these the name flickers, because the pieces are sharper than the frames. All in renders/extra/film_desktop and renders/badge: 1159 desktop frames.
- player.ts chooses neighbours by distance and skips evenly when there are more pictures than screen frames. Measured on a 120 Hz screen while it plays: 49 true pictures a second in the turn before, 91 after.
