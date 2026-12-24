// Rodar de dentro de rev1: node scripts/render.mjs
import { createRequire } from 'module';
import path from 'path';

const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1080, height: 1440 } });
await p.goto('file://' + path.resolve('slides.html'), { waitUntil: 'networkidle' });
await p.evaluate(() => document.fonts.ready);
const slides = await p.$$('section.slide');
for (let i = 0; i < slides.length; i++) {
  await slides[i].screenshot({ path: `out/${String(i + 1).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 93 });
}
await b.close();
