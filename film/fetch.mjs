// Downloads the CC0 food scans from Poly Haven (2k .blend with textures) and records their authors.
// node film/fetch.mjs
import fs from 'node:fs'; import path from 'node:path';
const IDS = process.argv.slice(2).length ? process.argv.slice(2) : ['food_pomegranate_01','lemon','food_lime_01','food_apple_01','pot_enamel_01','yellow_onion','food_pears_asian_01','food_kiwi_01'];
const H = { 'User-Agent': 'asset-fetch' }, root = 'assets/models', meta = {};
const get = async (u, f) => { if (fs.existsSync(f)) return; fs.mkdirSync(path.dirname(f), { recursive: true }); const r = await fetch(u, { headers: H }); if (!r.ok) throw new Error(r.status + ' ' + u); fs.writeFileSync(f, Buffer.from(await r.arrayBuffer())); };
await Promise.all(IDS.map(async id => {
  const [files, info] = await Promise.all([`files/${id}`, `info/${id}`].map(p => fetch('https://api.polyhaven.com/' + p, { headers: H }).then(r => r.json())));
  const b = files.blend['2k']?.blend || files.blend['1k'].blend;
  await get(b.url, `${root}/${id}/${id}.blend`);
  await Promise.all(Object.entries(b.include || {}).map(([p, v]) => get(v.url, `${root}/${id}/${p}`)));
  meta[id] = { name: info.name, authors: Object.keys(info.authors) };
}));
fs.writeFileSync(root + '/meta.json', JSON.stringify(meta, null, 1)); console.log(meta);
