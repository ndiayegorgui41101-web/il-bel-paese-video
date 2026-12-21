// Scarica in anticipo le tessere delle mappe (satellite per mapcast, rilievo/fondali per il 3D) così il motore
// funziona anche dove i siti delle mappe sono bloccati: il pacchetto va su GitHub (il-bel-paese-media/cache).
// Uso: node prefetch.mjs [cartella_cache3d]
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { mkdir, writeFile, access } from 'node:fs/promises';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const MC = process.env.MAPCAST || path.join(HERE, 'mapcast');
const { fetchTile } = await import(path.join(MC, 'src/tiles.js'));
const C3D = process.argv[2] || path.join(HERE, 'cache3d');
await mkdir(C3D, { recursive: true });

const lon2x = (lon, z) => Math.floor(((lon + 180) / 360) * 2 ** z);
const lat2y = (lat, z) => { const r = (lat * Math.PI) / 180; return Math.floor(((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2) * 2 ** z); };
function tiles([w, s, e, n], z) {
  const out = []; for (let x = lon2x(w, z); x <= lon2x(e, z); x++) for (let y = lat2y(n, z); y <= lat2y(s, z); y++) out.push([z, x, y]); return out;
}
async function pool(list, fn, k = 8) {
  let i = 0, done = 0, fail = 0;
  await Promise.all(Array.from({ length: k }, async () => { while (i < list.length) { const t = list[i++]; try { await fn(t); } catch { fail++; } if (++done % 500 === 0) console.log(done, '/', list.length); } }));
  return fail;
}
const WORLD = [-180, -85, 180, 85], EUMED = [-15, 25, 45, 62], ITALY = [5, 35, 21, 48];
// satellite (mapcast): mondo z0-5 (globo), Europa e Mediterraneo z6-8, Italia e dintorni z9-10
let sat = [];
for (let z = 0; z <= 5; z++) sat.push(...tiles(WORLD, z));
for (let z = 6; z <= 8; z++) sat.push(...tiles(EUMED, z));
for (let z = 9; z <= 10; z++) sat.push(...tiles(ITALY, z));
console.log('satellite:', sat.length, 'tessere');
console.log('fallite', await pool(sat, ([z, x, y]) => fetchTile('satellite', z, x, y)));
// rilievo e fondali (AWS Terrain Tiles, terrarium): Europa-Mediterraneo z3-7, Italia z8-9
let dem = [];
for (let z = 3; z <= 7; z++) dem.push(...tiles(EUMED, z));
for (let z = 8; z <= 9; z++) dem.push(...tiles(ITALY, z));
console.log('rilievo:', dem.length, 'tessere');
console.log('fallite', await pool(dem, async ([z, x, y]) => {
  const f = path.join(C3D, `dem_${z}_${x}_${y}.png`);
  try { await access(f); return; } catch {}
  const r = await fetch(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${z}/${x}/${y}.png`);
  if (!r.ok) throw new Error(r.status); await writeFile(f, Buffer.from(await r.arrayBuffer()));
}));
