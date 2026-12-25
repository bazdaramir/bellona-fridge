# CREDITS

Everything in the pictures was modelled, lit and simulated for this project, except the items below.

## 3D scans (Poly Haven, CC0 1.0)
https://polyhaven.com/license

| Asset | Author | Page |
|---|---|---|
| Food Apple 01 | Oliver Harries | https://polyhaven.com/a/food_apple_01 |
| Food Pomegranate 01 | Oliver Harries | https://polyhaven.com/a/food_pomegranate_01 |
| Lemon | Kuutti Siitonen | https://polyhaven.com/a/lemon |
| Food Lime 01 | Oliver Harries | https://polyhaven.com/a/food_lime_01 |
| Yellow Onion | Kuutti Siitonen | https://polyhaven.com/a/yellow_onion |
| Pot Enamel 01 | Kuutti Siitonen | https://polyhaven.com/a/pot_enamel_01 |

The scans are not stored in this repository; `node film/fetch.mjs` downloads them.

## Fonts
The page is set in Estedad by the Estedad Project Authors, SIL Open Font License 1.1, through `@fontsource-variable/estedad`.
https://github.com/aminabedi68/Estedad

The BELLONA lettering is drawn for this project (`web/src/mark.ts` on the page, `film/wordmark.py` on the door).

On the machine itself: Vazirmatn by Saber Rastikerdar, SIL Open Font License 1.1. The digits on the display are outlines of this font (`assets/font/glyphs.json`).
https://github.com/rastikerdar/vazirmatn

## Software
- Blender 4.2 LTS with Cycles, Mantaflow and Open Image Denoise (GPL-3.0-or-later; OIDN Apache-2.0)
- ffmpeg, only for contact sheets while working
- GSAP with ScrollTrigger (GSAP Standard License, free of charge)
- Lenis (MIT), Vite (MIT), TypeScript (Apache-2.0), sharp (Apache-2.0), playwright-core (Apache-2.0, tests only), opentype.js (MIT, used once for the outlines)

## Made here
All sound is synthesised in the browser with Web Audio; there are no audio files. The mist is a fluid simulation and the ice is a rigid-body simulation (`film/mist.py`, `film/ice.py`). The refrigerator, its brand and its other family members are fictional.
