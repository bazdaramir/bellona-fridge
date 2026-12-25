// Lays the re-rendered piece with the wordmark (film/badge.py) over a finished frame, with a soft border.
import sharp from 'sharp'; import fs from 'node:fs';
const seen = new Map();
/** The piece that belongs to a frame: { file, x, y } in pixels of the whole picture, or undefined. */
export const pieceOf = (set, name, root = '../renders/badge') => {
  if (!seen.has(set)) { const d = `${root}/${set}`, m = new Map(); if (fs.existsSync(d)) for (const f of fs.readdirSync(d)) { const q = f.match(/^(.+)\.x(\d+)y(\d+)\.png$/); if (q) m.set(q[1], { file: `${d}/${f}`, x: +q[2], y: +q[3] }); } seen.set(set, m); }
  return seen.get(set).get(name);
};
/** data: raw RGB of W x H, whose left top corner sits at (ox, oy) of the whole picture. */
export const lay = async (data, W, H, { file, x, y }, ox = 0, oy = 0, soft = 10) => {
  const m = await sharp(file).metadata(), w = Math.round(m.width / 2), h = Math.round(m.height / 2), p = await sharp(file).removeAlpha().resize(w, h, { kernel: 'lanczos3', fit: 'fill' }).toColourspace('srgb').raw().toBuffer();
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const X = x + i - ox, Y = y + j - oy; if (X < 0 || Y < 0 || X >= W || Y >= H) continue;
    const e = Math.min(x ? i : 99, y ? j : 99, w - 1 - i, h - 1 - j) / soft, t = e >= 1 ? 1 : e * e * (3 - 2 * e), a = (Y * W + X) * 3, b = (j * w + i) * 3;
    for (let k = 0; k < 3; k++) data[a + k] = Math.round(data[a + k] * (1 - t) + p[b + k] * t);
  }
};
