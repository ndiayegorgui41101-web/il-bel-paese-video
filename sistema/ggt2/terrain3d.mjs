// Render di una ripresa 3D con MapLibre: rilievo vero (AWS Terrain Tiles, con fondali) + Sentinel-2 cloudless 2016.
import { chromium } from 'playwright';
import { readFile, mkdir, writeFile, access } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import { PNG } from 'pngjs';
// Ripresa 3D di una parte "terrain3d" dello storyboard (MapLibre + AWS Terrain Tiles + Sentinel-2 cloudless 2016).
// Uso: node terrain3d.mjs storyboard.json cartella_lavoro id_parte [--still 0,3]
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const [,, sbPath, work, partId, flag, stillAt0] = process.argv;
const stillAt = flag === '--still' ? stillAt0 : null;
const SB = JSON.parse(await readFile(sbPath, 'utf8'));
const cfg = SB.parts.find((p) => p.id === partId);
const out = path.join(work, `raw3d_${partId}.mp4`);
const W = 1080, H = 1920, FPS = +(cfg.fps || 15);
const CACHE = path.join(HERE, 'cache3d');
await mkdir(CACHE, { recursive: true });
async function get(url, key) {
  const f = path.join(CACHE, key.replace(/\//g, '_'));
  try { await access(f); return await readFile(f); } catch {}
  const r = await fetch(url); if (!r.ok) return null;
  const b = Buffer.from(await r.arrayBuffer()); await writeFile(f, b); return b;
}
// colori del fondale per profondità (m): abissi blu scuro -> pendii azzurri -> cime arancioni
const STOPS = cfg.stops || [[-3600, [10, 26, 60]], [-2200, [22, 66, 125]], [-1200, [45, 125, 175]], [-650, [235, 140, 70]], [-350, [250, 190, 110]], [-150, [150, 200, 205]], [0, [175, 215, 215]], [1, [120, 110, 90]], [1500, [200, 190, 170]]];
function col(h) { for (let i = 1; i < STOPS.length; i++) if (h <= STOPS[i][0]) { const [a, ca] = STOPS[i - 1], [b, cb] = STOPS[i]; const t = Math.max(0, Math.min(1, (h - a) / (b - a))); return ca.map((v, j) => v + (cb[j] - v) * t); } return STOPS.at(-1)[1]; }
async function relief(z, x, y) {
  const buf = await get(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${z}/${x}/${y}.png`, `dem_${z}_${x}_${y}.png`);
  if (!buf) return null; const p = PNG.sync.read(buf);
  for (let i = 0; i < p.data.length; i += 4) { const h = p.data[i] * 256 + p.data[i + 1] + p.data[i + 2] / 256 - 32768; const c = col(h); p.data[i] = c[0]; p.data[i + 1] = c[1]; p.data[i + 2] = c[2]; p.data[i + 3] = 255; }
  return PNG.sync.write(p);
}
import { existsSync } from 'node:fs';
const GLARGS = { args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] };
const SYS = [process.env.CHROME, '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find((p) => p && existsSync(p));
let browser; try { browser = await chromium.launch(SYS ? { ...GLARGS, executablePath: SYS } : GLARGS); } catch { browser = await chromium.launch(GLARGS); }
const page = await browser.newPage({ viewport: { width: W, height: H } });
page.setDefaultTimeout(300000);
await page.route('**/*', async (route) => {
  const u = new URL(route.request().url());
  try {
    if (u.host === 'app.local') {
      const p = u.pathname === '/' ? path.join(HERE, 'terrain3d.html') : path.join(HERE, 'node_modules/maplibre-gl/dist/', u.pathname.slice(5));
      const type = p.endsWith('.html') ? 'text/html' : p.endsWith('.css') ? 'text/css' : 'text/javascript';
      return route.fulfill({ body: await readFile(p), contentType: type });
    }
    if (u.host === 't.local') {
      const [, kind, z, x, yy] = u.pathname.split('/'); const y = yy.split('.')[0];
      let body = null;
      if (kind === 'dem' || kind === 'dem2') body = await get(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${z}/${x}/${y}.png`, `dem_${z}_${x}_${y}.png`);
      if ((kind === 'dem' || kind === 'dem2') && cfg.mode === 'sat' && body) { const p = PNG.sync.read(body); for (let i = 0; i < p.data.length; i += 4) { if (p.data[i] < 128) { p.data[i] = 128; p.data[i + 1] = 0; p.data[i + 2] = 0; } } body = PNG.sync.write(p); }
      if (kind === 'sat') body = await get(`https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/${z}/${y}/${x}.jpg`, `sat_${z}_${x}_${y}.jpg`);
      if (kind === 'rel') body = await relief(+z, +x, +y);
      return body ? route.fulfill({ body, contentType: kind === 'sat' ? 'image/jpeg' : 'image/png' }) : route.fulfill({ status: 404 });
    }
    return route.fulfill({ status: 404 });
  } catch (e) { return route.fulfill({ status: 404 }); }
});
page.on('pageerror', (e) => console.log('ERR', e.message));
await page.goto('https://app.local/');
await page.waitForFunction(() => window.start);
const lerp = (a, b, t) => a + (b - a) * t, ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);
const camAt = (t) => { const K = cfg.keys; let i = 1; while (i < K.length - 1 && t > K[i].t) i++; const a = K[i - 1], b = K[i]; const p = ease(Math.max(0, Math.min(1, (t - a.t) / (b.t - a.t))));
  return { center: [lerp(a.center[0], b.center[0], p), lerp(a.center[1], b.center[1], p)], zoom: lerp(a.zoom, b.zoom, p), pitch: lerp(a.pitch, b.pitch, p), bearing: lerp(a.bearing, b.bearing, p) }; };
await page.evaluate((o) => window.start(o), { mode: cfg.mode || 'sat', exag: cfg.exag || 1.6, cam: camAt(0) });
if (stillAt) {
  for (const s of stillAt.split(',')) { await page.evaluate((c) => window.go(c), camAt(+s)); await page.screenshot({ path: path.join(work, `still3d_${partId}_${s}.jpg`), type: 'jpeg', quality: 85 }); }
} else {
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(cfg.dur * FPS) + 1; const t0 = Date.now();
  for (let i = 0; i < n; i++) {
    await page.evaluate((c) => window.go(c), camAt(i / FPS));
    // fotogramma letto direttamente dal canvas della mappa (più veloce e senza timeout dello screenshot)
    const url = await page.evaluate(() => window.map.getCanvas().toDataURL('image/jpeg', 0.92));
    const b = Buffer.from(url.split(',')[1], 'base64');
    if (!ff.stdin.write(b)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % 15 === 0) console.log('3D', i, '/', n);
  }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r)); console.log('fatto', out, ((Date.now() - t0) / n).toFixed(0), 'ms/frame');
}
await browser.close();
