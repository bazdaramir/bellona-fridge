import { defineConfig, type Plugin } from 'vite';
import fs from 'node:fs';
import { page } from './src/template.ts';
// The whole page is real HTML at build time; the script only brings it to life.
const prerender = (): Plugin => ({
  name: 'prerender-fa',
  transformIndexHtml: { order: 'pre', handler(html) {
    const c = JSON.parse(fs.readFileSync('src/content.fa.json', 'utf8')), site = process.env.SITE_URL || '';
    return html.replaceAll('<!--title-->', c.meta.title).replaceAll('<!--desc-->', c.meta.description).replaceAll('<!--og-->', `${site}/og.jpg`).replace('<!--app-->', () => page(c));
  } },
  handleHotUpdate({ file, server }) { if (/content\.fa\.json|template\.ts/.test(file)) server.ws.send({ type: 'full-reload' }); },
});
export default defineConfig({ base: process.env.BASE_PATH || '/', plugins: [prerender()], build: { target: 'es2022', assetsInlineLimit: 0 } });
