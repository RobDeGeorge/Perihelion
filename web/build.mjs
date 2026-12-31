// Builds the website into dist/: compressed models, shared pictures, ship.json, the drawing set and the pages.
// usage: npm ci && node build.mjs        SKIP_MODELS=1 rebuilds only the pages and data
import { execFileSync, spawn } from 'node:child_process';
import { cp, mkdir, readFile, readdir, rm, stat, writeFile } from 'node:fs/promises';
import { availableParallelism } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import esbuild from 'esbuild';
import { PDFDocument } from 'pdf-lib';
import sharp from 'sharp';
import { WEBP } from './webp.mjs';

const here = fileURLToPath(new URL('.', import.meta.url)), root = join(here, '..'), out = join(here, 'dist');
const src = join(root, 'bevy_demo/assets/ships'), cad = join(root, 'cad'), ships = join(out, 'ships');
const json = async f => JSON.parse(await readFile(f, 'utf8'));
const skip = !!process.env.SKIP_MODELS;
if (!skip) await rm(out, { recursive: true, force: true });
await mkdir(join(ships, 'textures/half'), { recursive: true }); const HALF = /^screens\w*_emissive/;

async function models() {
  const files = (await readdir(src)).filter(f => f.endsWith('.glb') && !f.endsWith('_collider.glb'));
  const sized = await Promise.all(files.map(async f => [f, (await stat(join(src, f))).size]));
  // biggest first into the emptiest lane
  const lanes = Array.from({ length: Math.min(4, availableParallelism()) }, () => ({ size: 0, files: [] }));
  for (const [f, size] of sized.sort((a, b) => b[1] - a[1])) { const l = lanes.reduce((a, b) => a.size <= b.size ? a : b); l.size += size; l.files.push(f); }
  await Promise.all(lanes.filter(l => l.files.length).map(l => new Promise((ok, bad) =>
    spawn(process.execPath, [join(here, 'models.mjs'), src, ships, ...l.files], { stdio: 'inherit' }).on('error', bad).on('exit', (c, signal) => c === 0 ? ok() : bad(new Error(`models.mjs ${signal ? `was stopped by ${signal}, often for lack of memory` : `failed (${c})`}`))))));
  for (const f of await readdir(join(src, 'textures'))) if (f.endsWith('.png')) {
    await sharp(join(src, 'textures', f)).webp(WEBP(f)).toFile(join(ships, 'textures', f.replace('.png', '.webp')));
    // the sheets of screens are up to 8192 high: more than some phones can take, and most of the picture memory. Phones get them at half size
    if (HALF.test(f)) { const { width } = await sharp(join(src, 'textures', f)).metadata(); await sharp(join(src, 'textures', f)).resize(Math.round(width / 2)).webp(WEBP(f)).toFile(join(ships, 'textures/half', f.replace('.png', '.webp'))); }
  }
}

async function data() {
  const [plan, rooms, interiors] = await Promise.all(['deck_plan', 'rooms', 'interiors'].map(n => json(join(src, `${n}.json`))));
  const place = new Map(rooms.rooms.map(r => [r.id, r]));
  const git = (...a) => execFileSync('git', a, { cwd: root, encoding: 'utf8' }).trim();
  const files = new Set((await readdir(ships)).map(f => f.replace('.glb.gz', '')));
  const templates = Object.fromEntries(Object.entries(rooms.templates).map(([k, t]) => [k, { ...t, file: t.file.replace('.glb', ''), collider: undefined }]));
  for (const [k, t] of Object.entries(templates)) if (!files.has(t.file)) throw new Error(`${k}: no model ${t.file}`);
  const spaces = await json(join(src, 'space_plan.json')).catch(() => []), shells = await json(join(src, 'shells.json')).catch(() => ({})), lampsOf = Object.assign({}, ...Object.values(shells).map(s => s.rooms));
  // files that models.mjs split up by deck; only the measurements of the parts, the viewer does the rest
  const cm = v => v.map(x => Math.round(x * 100) / 100), split = async file => (files.has(`${file}.parts.json`) ? await json(join(ships, `${file}.parts.json`)) : []).map(p => ({ ...p, min: cm(p.min), max: cm(p.max) })), parts = async file => { const p = await split(file); return p.length ? { parts: p } : {}; };
  const ship = {
    commit: git('rev-parse', '--short', 'HEAD'), date: git('log', '-1', '--format=%cI'), window: plan.window, templates, decks: interiors.decks,
    sections: await Promise.all(interiors.sections.filter(s => !s.name.startsWith('shells_')).map(async s => ({ ...s, file: s.file.replace('.glb', ''), collider: undefined, ...await parts(s.file.replace('.glb', '')) }))),
    shells: await Promise.all(Object.entries(shells).map(async ([name, s]) => ({ name: `shells_${name}`, file: s.file.replace('.glb', ''), min: s.min, max: s.max, rooms: Object.keys(s.rooms), ...await parts(s.file.replace('.glb', '')) }))),
    rooms: plan.rooms.map(r => { const p = place.get(r.id); return { id: r.id, type: r.type, area: r.area, deck: r.deck, y: r.floor_y, side: r.side, w: r.width, d: r.depth, h: r.height, fp: r.footprint, win: r.windows.length, door: r.door, at: p?.at, model: p?.type, yaw: p?.yaw, slide: p?.door, variant: p?.variant, shut: p?.shut, lamps: lampsOf[r.id] }; }),
    // outlines come as metres to starboard and towards the bow; the viewer has the bow towards -z
    spaces: spaces.map(s => ({ id: s.id, name: s.name + (s.side ? s.side === 'S' ? ', starboard' : ', port' : ''), kind: s.kind, use: s.use, built: s.built, y: s.floor, top: s.top, area: s.area, volume: s.volume, fp: s.outline.map(([x, y]) => [x, s.floor, -y]) })),
  };
  // the viewer keeps all of these in one list by name: with two of the same name, one would silently never load. The first two are its own
  const names = ['hangar_in', 'gates', ...[...ship.sections, ...ship.shells].flatMap(s => s.parts ? s.parts.map(p => p.deck ? `${s.name}.${p.deck}` : s.name) : s.name)], twice = [...new Set(names.filter((n, i) => names.indexOf(n) !== i))];
  if (twice.length) throw new Error(`two sections with the same name, one would never load: ${twice.join(', ')}`);
  await writeFile(join(out, 'ship.json'), JSON.stringify(ship));
}

async function drawings() {
  // one PDF and one .json (sheet list with the place and scale of every view) per discipline, as cad/sheet.py writes them
  await mkdir(join(out, 'cad/step'), { recursive: true });
  const order = 'GASMPFETC', names = (await readdir(join(cad, 'pdf'))).filter(f => /^[A-Z]\.json$/.test(f)).sort((a, b) => order.indexOf(a[0]) - order.indexOf(b[0]));
  const sets = await Promise.all(names.map(async n => { const s = await json(join(cad, 'pdf', n)), file = `${s.id}.pdf`; await cp(join(cad, 'pdf', file), join(out, 'cad', file)); return { ...s, file, size: (await stat(join(out, 'cad', file))).size }; }));
  if (!sets.length) throw new Error('no drawing sets in cad/pdf');
  // Every sheet also as a file of its own, cad/<set>/<number>.pdf: to show one page of a set, a browser would have to fetch nearly all of its file, up to 23 MB
  for (const s of sets) {
    const all = await PDFDocument.load(await readFile(join(cad, 'pdf', s.file))); await mkdir(join(out, 'cad', s.id), { recursive: true });
    if (all.getPageCount() < Math.max(...s.sheets.map(q => q.page))) throw new Error(`${s.file} has fewer pages than ${s.id}.json lists`);
    for (const q of s.sheets) { if (!/^[\w.-]+$/.test(q.no)) throw new Error(`sheet number ${q.no} cannot be a file name`); const one = await PDFDocument.create(), [page] = await one.copyPages(all, [q.page - 1]); one.addPage(page); one.setTitle(`${q.no} ${q.title}`); await writeFile(join(out, 'cad', s.id, `${q.no}.pdf`), await one.save()); }
  }
  for (const d of ['dxf', 'schedules']) await cp(join(cad, d), join(out, 'cad', d), { recursive: true }).catch(e => { if (e.code !== 'ENOENT') throw e; });
  await cp(join(cad, 'keyplan.json'), join(out, 'cad/keyplan.json'));
  const steps = (await readdir(join(cad, 'step'))).filter(f => f.endsWith('.step'));
  if (!skip) await Promise.all(steps.map(f => new Promise((ok, bad) => spawn('zip', ['-jq9', join(out, 'cad/step', `${f}.zip`), join(cad, 'step', f)]).on('error', bad).on('exit', (c, signal) => c === 0 ? ok() : bad(new Error(`zip ${f}: ${signal ?? c}`))))));
  const size = async d => Object.fromEntries(await Promise.all((await readdir(join(out, 'cad', d)).catch(() => [])).map(async f => [f, (await stat(join(out, 'cad', d, f))).size])));
  await writeFile(join(out, 'cad/sheets.json'), JSON.stringify({ sets, dxf: await size('dxf'), step: await size('step'), schedules: await size('schedules') }));
}

// Steel, ducts, pipes and cable ways as straight lengths, for the layers in the viewer: whole millimetres, [start xyz, end xyz, width, height, facing xy, system] each
async function layers() {
  await mkdir(join(out, 'layers'), { recursive: true }); const dir = join(cad, 'routes'), sizes = {};
  for (const f of (await readdir(dir).catch(() => [])).filter(f => /^[A-Z]\.json$/.test(f))) {
    const sys = [], v = [], mm = x => Math.round(x * 1000);
    for (const r of await json(join(dir, f))) { let i = sys.indexOf(r.sys); if (i < 0) i = sys.push(r.sys) - 1; for (let k = 1; k < r.pts.length; k++) v.push(...r.pts[k - 1].map(mm), ...r.pts[k].map(mm), mm(r.d ?? r.w), r.d ? 0 : mm(r.h), ...(r.n ?? [0, 0]).map(mm), i); }
    await writeFile(join(out, 'layers', f), JSON.stringify({ sys, v })); sizes[f[0]] = v.length / 11;
  }
  await writeFile(join(out, 'layers/index.json'), JSON.stringify(sizes)); console.log('layers', sizes);
}

async function pages() {
  await esbuild.build({ entryPoints: [join(here, 'src/viewer.js'), join(here, 'src/drawings.js'), join(here, 'src/style.css')], bundle: true, minify: true, format: 'esm', target: 'es2022', outdir: out, loader: { '.woff2': 'file', '.woff': 'empty' }, assetNames: 'fonts/[name]' });
  await cp(join(here, 'node_modules/pdfjs-dist/build/pdf.worker.min.mjs'), join(out, 'pdf.worker.min.mjs'));
  const v = Date.now().toString(36);                            // new address for scripts on every build, so nobody runs yesterday's
  for (const f of ['index.html', 'drawings.html']) await writeFile(join(out, f), (await readFile(join(here, 'src', f), 'utf8')).replaceAll('{v}', v));
  await writeFile(join(out, 'app.webmanifest'), JSON.stringify({ name: 'ISV Perihelion', short_name: 'Perihelion', start_url: './', display: 'fullscreen', background_color: '#04060a', theme_color: '#ffffff', icons: [{ src: 'icon.svg', sizes: 'any', type: 'image/svg+xml' }] }));
  await writeFile(join(out, 'icon.svg'), "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' fill='#25303b'/><path d='M16 4 24 28 16 23 8 28z' fill='#fff'/></svg>");
  await writeFile(join(out, '.nojekyll'), '');
}

if (!skip) await models();
await Promise.all([data(), drawings(), layers(), pages()]);
