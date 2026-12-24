/** The BELLONA lettering, drawn for this site: round O, narrow E and L, wide A and N. One function draws it at any weight, so the giant one can be thin and the small one sturdy. */
const r = (n: number) => +n.toFixed(2);
const box = (x: number, y: number, w: number, h: number) => `M${r(x)} ${r(y)}h${r(w)}v${r(h)}h${r(-w)}z`;
const poly = (...p: [number, number][]) => 'M' + p.map(([x, y]) => `${r(x)} ${r(y)}`).join('L') + 'z';
type Glyph = { w: number; fill?: string; line?: string };
const glyph = (c: string, x: number, w: number): Glyph => {
  const a = w / 2, m = 48;
  if (c === 'L') return { w: 45, fill: box(x, 0, w, 100) + box(x, 100 - w, 45, w) };
  if (c === 'E') return { w: 49, fill: box(x, 0, w, 100) + box(x, 0, 49, w) + box(x, m - a, 43, w) + box(x, 100 - w, 49, w) };
  if (c === 'O') { const R = 51 - a; return { w: 102, line: `M${r(x + a)} 50a${r(R)} ${r(R)} 0 1 0 ${r(2 * R)} 0a${r(R)} ${r(R)} 0 1 0 ${r(-2 * R)} 0z` }; }
  if (c === 'B') { const p = (m - a) / 2, q = (100 - a - m) / 2; return { w: 30 + q + a, line: `M${r(x + a)} ${m}H${r(x + 27)}A${r(p)} ${r(p)} 0 0 0 ${r(x + 27)} ${r(a)}H${r(x + a)}V${r(100 - a)}H${r(x + 30)}A${r(q)} ${r(q)} 0 0 0 ${r(x + 30)} ${m}H${r(x + 26)}` }; }
  if (c === 'N') { const W = 82, t = w * 1.24; return { w: W, fill: box(x, 0, w, 100) + box(x + W - w, 0, w, 100) + poly([x, 0], [x + t, 0], [x + W, 100], [x + W - t, 100]) }; }
  if (c === 'A') { const W = 96, t = w * 1.1, s = (W / 2 - t / 2) / 100, h = (W / 2 - t) / s, at = (y: number) => t * .6 + s * (100 - y), y = 71; return { w: W, fill: poly([x, 100], [x + W / 2 - t / 2, 0], [x + W / 2 + t / 2, 0], [x + W, 100], [x + W - t, 100], [x + W / 2, 100 - h], [x + t, 100]) + poly([x + at(y - a), y - a], [x + W - at(y - a), y - a], [x + W - at(y + a), y + a], [x + at(y + a), y + a]) }; }
  return { w: 34 };
};
// room between two letters, in hundredths of the letter height, before tracking
const GAP: Record<string, number> = { BE: 25, EL: 21, LL: 18, LO: 5, ON: 21, NA: 9, NE: 28 };
export const mark = (text: string, weight: number, track = 0, cls = '') => {
  let x = 0, fill = '', line = ''; [...text].forEach((c, i) => { const g = glyph(c, x, weight); fill += g.fill ?? ''; line += g.line ?? ''; x += g.w; const n = text[i + 1]; if (n) x += n === ' ' || c === ' ' ? 14 : (GAP[c + n] ?? 20) + track; });
  return `<svg class="mark ${cls}" viewBox="0 -1 ${r(x)} 102" fill="currentColor" stroke="none" aria-hidden="true" focusable="false">${fill ? `<path d="${fill}"/>` : ''}${line ? `<path d="${line}" fill="none" stroke="currentColor" stroke-width="${weight}"/>` : ''}</svg>`;
};
