// Builds the website into dist/: compressed models, shared pictures, ship.json, the drawing set and the pages.
// usage: npm ci && node build.mjs        SKIP_MODELS=1 rebuilds only the pages and data
import { execFileSync, spawn } from 'node:child_process';
import { cp, mkdir, readFile, readdir, rm, stat, writeFile } from 'node:fs/promises';
import { availableParallelism } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import esbuild from 'esbuild';
import sharp from 'sharp';
import { WEBP } from './webp.mjs';

const here = fileURLToPath(new URL('.', import.meta.url)), root = join(here, '..'), out = join(here, 'dist');
const src = join(root, 'bevy_demo/assets/ships'), cad = join(root, 'cad'), ships = join(out, 'ships');
const json = async f => JSON.parse(await readFile(f, 'utf8'));
const skip = !!process.env.SKIP_MODELS;
if (!skip) await rm(out, { recursive: true, force: true });
await mkdir(join(ships, 'textures'), { recursive: true });

async function models() {
  const files = (await readdir(src)).filter(f => f.endsWith('.glb') && !f.endsWith('_collider.glb'));
  const sized = await Promise.all(files.map(async f => [f, (await stat(join(src, f))).size]));
  // biggest first into the emptiest lane
  const lanes = Array.from({ length: Math.min(4, availableParallelism()) }, () => ({ size: 0, files: [] }));
  for (const [f, size] of sized.sort((a, b) => b[1] - a[1])) { const l = lanes.reduce((a, b) => a.size <= b.size ? a : b); l.size += size; l.files.push(f); }
  await Promise.all(lanes.filter(l => l.files.length).map(l => new Promise((ok, bad) =>
    spawn(process.execPath, [join(here, 'models.mjs'), src, ships, ...l.files], { stdio: 'inherit' }).on('exit', c => c ? bad(new Error(`models.mjs failed (${c})`)) : ok()))));
  for (const f of await readdir(join(src, 'textures'))) if (f.endsWith('.png')) await sharp(join(src, 'textures', f)).webp(WEBP(f)).toFile(join(ships, 'textures', f.replace('.png', '.webp')));
}

async function data() {
  const [plan, rooms, interiors] = await Promise.all(['deck_plan', 'rooms', 'interiors'].map(n => json(join(src, `${n}.json`))));
  const place = new Map(rooms.rooms.map(r => [r.id, r]));
  const git = (...a) => execFileSync('git', a, { cwd: root, encoding: 'utf8' }).trim();
  const files = new Set((await readdir(ships)).map(f => f.replace('.glb.gz', '')));
  const templates = Object.fromEntries(Object.entries(rooms.templates).map(([k, t]) => [k, { ...t, file: t.file.replace('.glb', ''), collider: undefined }]));
  for (const [k, t] of Object.entries(templates)) if (!files.has(t.file)) throw new Error(`${k}: no model ${t.file}`);
  const spaces = await json(join(src, 'space_plan.json')).catch(() => []);
  await writeFile(join(out, 'ship.json'), JSON.stringify({
    commit: git('rev-parse', '--short', 'HEAD'), date: git('log', '-1', '--format=%cI'), window: plan.window, templates, decks: interiors.decks,
    sections: interiors.sections.map(s => ({ ...s, file: s.file.replace('.glb', ''), collider: undefined })),
    rooms: plan.rooms.map(r => { const p = place.get(r.id); return { id: r.id, type: r.type, area: r.area, deck: r.deck, y: r.floor_y, side: r.side, w: r.width, d: r.depth, h: r.height, fp: r.footprint, win: r.windows.length, door: r.door, at: p?.at, yaw: p?.yaw, slide: p?.door, variant: p?.variant, shut: p?.shut }; }),
    // outlines come as metres to starboard and towards the bow; the viewer has the bow towards -z
    spaces: spaces.map(s => ({ id: s.id, name: s.name + (s.side ? s.side === 'S' ? ', starboard' : ', port' : ''), kind: s.kind, use: s.use, built: s.built, y: s.floor, top: s.top, area: s.area, volume: s.volume, fp: s.outline.map(([x, y]) => [x, s.floor, -y]) })),
  }));
}

async function drawings() {
  await cp(join(cad, 'perihelion_drawings.pdf'), join(out, 'cad/perihelion_drawings.pdf'));
  await cp(join(cad, 'dxf'), join(out, 'cad/dxf'), { recursive: true });
  await mkdir(join(out, 'cad/step'), { recursive: true });
  const steps = (await readdir(join(cad, 'step'))).filter(f => f.endsWith('.step'));
  if (!skip) await Promise.all(steps.map(f => new Promise((ok, bad) => spawn('zip', ['-jq9', join(out, 'cad/step', `${f}.zip`), join(cad, 'step', f)]).on('error', bad).on('exit', c => c ? bad(new Error(`zip ${f}`)) : ok()))));
  // sheet list, read from the title block of each page (positions in mm, as cad/drawings.py writes them)
  const { getDocument } = await import('pdfjs-dist/legacy/build/pdf.mjs');
  const pdf = await getDocument({ data: new Uint8Array(await readFile(join(cad, 'perihelion_drawings.pdf'))), verbosity: 0 }).promise, sheets = [];
  for (let n = 1; n <= pdf.numPages; n++) {
    const page = await pdf.getPage(n), { items } = await page.getTextContent(), mm = 72 / 25.4;
    const cell = (x0, x1, y0, y1) => items.filter(i => i.str?.trim() && i.transform[4] / mm >= x0 && i.transform[4] / mm < x1 && i.transform[5] / mm >= y0 && i.transform[5] / mm < y1).sort((a, b) => a.transform[4] - b.transform[4]).map(i => i.str).join('').trim();
    const no = cell(689, 736, 31, 40), title = cell(689, 829, 62, 72);
    if (!/^[A-Z]-\d+/.test(no) || !title) throw new Error(`page ${n}: title block not found ("${no}", "${title}")`);
    sheets.push({ page: n, no, title, sub: cell(689, 829, 51, 60), scale: cell(736, 782, 31, 40) });
  }
  const size = async d => Object.fromEntries(await Promise.all((await readdir(join(out, 'cad', d))).map(async f => [f, (await stat(join(out, 'cad', d, f))).size])));
  await writeFile(join(out, 'cad/sheets.json'), JSON.stringify({ sheets, pdf: (await stat(join(out, 'cad/perihelion_drawings.pdf'))).size, dxf: await size('dxf'), step: await size('step') }));
}

async function pages() {
  await esbuild.build({ entryPoints: [join(here, 'src/viewer.js'), join(here, 'src/drawings.js'), join(here, 'src/style.css')], bundle: true, minify: true, format: 'esm', target: 'es2022', outdir: out, loader: { '.woff2': 'file', '.woff': 'empty' }, assetNames: 'fonts/[name]' });
  await cp(join(here, 'node_modules/pdfjs-dist/build/pdf.worker.min.mjs'), join(out, 'pdf.worker.min.mjs'));
  const v = Date.now().toString(36);                            // new address for scripts on every build, so nobody runs yesterday's
  for (const f of ['index.html', 'drawings.html']) await writeFile(join(out, f), (await readFile(join(here, 'src', f), 'utf8')).replaceAll('{v}', v));
  await writeFile(join(out, '.nojekyll'), '');
}

if (!skip) await models();
await Promise.all([data(), drawings(), pages()]);
