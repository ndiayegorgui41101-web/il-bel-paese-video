// Renderizza le parti "globe", "map" e "paper" di uno storyboard con mapcast (copia con la patch di ggt2).
// Uso: node render_map.mjs storyboard.json cartella_lavoro [--still 3.2,9.0] [--only id]
import { spawn } from 'node:child_process';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const MC = process.env.MAPCAST || path.join(HERE, 'mapcast');
const { prepare, openPage } = await import(path.join(MC, 'src/render.js'));
const { project } = await import(path.join(MC, 'src/geo.js'));

const [sbPath, work, ...rest] = process.argv.slice(2);
const opt = {}; for (let i = 0; i < rest.length; i += 2) opt[rest[i].replace(/^--/, '')] = rest[i + 1];
const SB = JSON.parse(await readFile(sbPath, 'utf8'));
await mkdir(work, { recursive: true });
const W = 1080, H = 1920, FPS = 30;
const LIB = await readFile(path.join(HERE, 'lib.js'), 'utf8');
const ORANGE = '#E8833A';

let t = 0; for (const p of SB.parts) { p.start = t; t += p.dur; }

function camBox([w, s, e, n]) {
  const [x0, y1] = project([w, s]), [x1, y0] = project([e, n]);
  return [(x0 + x1) / 2, (y0 + y1) / 2, Math.min(W / (x1 - x0), H / (y1 - y0))];
}
// evidenziazioni: "Italy" -> stile arancione tratteggiato con bordo luminoso
function hl(h, paper) {
  if (typeof h === 'string') h = { country: h };
  const c = { dark: '#1d1d1d', red: '#C62828', blue: '#2F6FDB', orange: ORANGE, green: '#2FA65A' };
  return { style: 'solid', opacity: paper ? 0.8 : 0.85, label: false, start: -10,
    border: paper ? false : { color: '#FFD9A8', width: 3, glow: 0.8 }, ...h, color: c[h.color] || h.color || ORANGE };
}
async function flags(els) {
  const out = {};
  for (const e of els.filter((e) => e.k === 'flag')) {
    const code = e.code.toLowerCase(); if (out[e.code]) continue;
    try { out[e.code] = 'data:image/png;base64,' + (await readFile(path.join(HERE, 'flags', `${code}.png`))).toString('base64'); continue; } catch {}
    try { const r = await fetch(`https://flagcdn.com/w320/${code}.png`); if (r.ok) out[e.code] = 'data:image/png;base64,' + Buffer.from(await r.arrayBuffer()).toString('base64'); } catch {}
  }
  return out;
}

let lastCam = null;
for (const P of SB.parts) {
  if (!['globe', 'map', 'paper'].includes(P.type)) { lastCam = null; continue; }
  if (opt.only && opt.only !== P.id) continue;
  const paper = P.type === 'paper';
  const scene = { aspect: '9:16', duration: P.dur, fps: FPS, basemap: paper ? 'paper' : (P.basemap || 'satellite'),
    highlights: (P.highlights || []).map((h) => hl(h, paper)) };
  if (P.type === 'globe') { scene.camera = { move: 'globe', fill: P.fill || 0.62 }; scene.highlights.forEach((h, i) => { if (i === 0 && h.start === -10) h.start = P.fill_at ?? 2.4; }); }
  const payload = await prepare(scene);
  payload.ggt = true;
  if (P.cam) payload.camKeys = P.cam.map(([tt, box]) => [tt, ...(box === 'prev' ? lastCam : camBox(box))]);
  const { browser, page } = await openPage(payload);
  try {
    const els = (P.elements || []).filter((e) => !e.screen_only);
    await page.addScriptTag({ content: LIB });
    await page.evaluate(async (fl) => {
      window.FLAGS = {};
      for (const [k, src] of Object.entries(fl)) { const im = new Image(); im.src = src; await im.decode(); window.FLAGS[k] = im; }
    }, await flags(els));
    await page.addScriptTag({ content: `window.ELS = ${JSON.stringify(els)}; window.T0 = ${P.start};
      window.overlay = (env) => { window.lastCam = env.cam; G.draw(window.ELS, env.t + window.T0, env); };` });
    await page.evaluate(() => document.fonts.load('800 40px Montserrat'));
    if (opt.still) {
      for (const g of opt.still.split(',').map(Number).filter((g) => g >= P.start && g < P.start + P.dur)) {
        await page.evaluate((x) => window.mapcast.draw(x), g - P.start);
        await page.screenshot({ path: path.join(work, `still_${g}.jpg`), type: 'jpeg', quality: 85 });
      }
      await page.evaluate((x) => window.mapcast.draw(x), P.dur - 1 / FPS);
    } else {
      const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', path.join(work, `part_${P.id}.mp4`)], { stdio: ['pipe', 'inherit', 'inherit'] });
      const n = Math.round(P.dur * FPS);
      for (let i = 0; i < n; i++) {
        await page.evaluate((x) => window.mapcast.draw(x), i / FPS);
        const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
        if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
      }
      ff.stdin.end(); await new Promise((r) => ff.on('close', r));
      await writeFile(path.join(work, `part_${P.id}.credits.txt`), String(payload.attribution || ''));
      console.log('parte', P.id, 'fatta');
    }
    const lc = await page.evaluate(() => window.lastCam);
    if (lc) lastCam = [lc.cx, lc.cy, lc.k];
  } finally { await browser.close(); }
}
