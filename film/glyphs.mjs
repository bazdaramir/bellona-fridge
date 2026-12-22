// Turns Vazirmatn text into outlines for Blender (shaping is done here). node film/glyphs.mjs
import ot from 'opentype.js'; import fs from 'node:fs'; import path from 'node:path';
const dir = process.argv[2], out = process.argv[3], T = { wordmark: ['بلونا', 700], four: ['۴', 700], deg: ['درجه', 400] }, o = {};
for (const [k, [t, w]] of Object.entries(T)) {
  const b = fs.readFileSync(path.join(dir, `vazirmatn-arabic-${w}-normal.woff`)), f = ot.parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), p = f.getPath(t, 0, 0, 1000);
  o[k] = { cmds: p.commands, box: p.getBoundingBox() };
}
fs.writeFileSync(out, JSON.stringify(o));
