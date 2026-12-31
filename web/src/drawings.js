import * as pdfjs from 'pdfjs-dist/build/pdf.min.mjs';
pdfjs.GlobalWorkerOptions.workerSrc = new URL('pdf.worker.min.mjs', import.meta.url).href;
const $ = id => document.getElementById(id), desk = $('desk');
const [set, ship] = await Promise.all(['cad/sheets.json', 'ship.json'].map(u => fetch(u).then(r => { if (!r.ok) throw Error(`${u}: ${r.status}`); return r.json(); })));
const mb = n => n < 1e6 ? `${Math.max(1, Math.round(n / 1e3))} KB` : `${(n / 1e6).toFixed(1)} MB`;

// ---- list of sheets, one fold per discipline
const all = set.sets.flatMap(s => s.sheets.map(q => Object.assign(q, { set: s }))), files = new Map();
const mkLink = (spans, href, down) => { const a = document.createElement('a'); a.className = 'sheet'; a.href = href; if (down) { a.download = ''; a.style.gridTemplateColumns = '1fr auto'; } for (const t of spans) { const e = document.createElement('span'); e.textContent = t; a.append(e); } return a; };
for (const s of set.sets) {
  const f = document.createElement('details'), h = document.createElement('summary'), n = document.createElement('span'); n.textContent = s.sheets.length; h.append(s.name, n); f.append(h); s.fold = f;
  for (const q of s.sheets) { const part = /[A-Z]$/.test(q.no) && q.sub.split(', ').at(-1); q.name = part ? `${q.title}, ${part}` : q.title; q.row = mkLink([q.no, q.name, q.scale], `#${q.no}`); f.append(q.row); }
  f.append(mkLink([`All ${s.name.toLowerCase()} sheets (PDF, A1)`, mb(s.size)], `cad/${s.file}`, true)); $('index').append(f);
}
{ const f = document.createElement('details'), h = document.createElement('summary'); h.textContent = 'Files'; f.append(h); const z = set.step['hull_massing.step.zip']; if (z) f.append(mkLink(['Hull shape (STEP, zipped)', mb(z)], 'cad/step/hull_massing.step.zip', true)); for (const [n, b] of Object.entries(set.schedules)) if (!/^(loads|points|open)_/.test(n)) f.append(mkLink([`${n.replace('.csv', '').replaceAll('_', ' ')} (CSV)`, mb(b)], `cad/schedules/${n}`, true)); $('index').append(f); }

// ---- search: every word must be in the number, the title, the line under it or the discipline
const said = t => t.toLowerCase().replaceAll('‑', '-'); for (const q of all) q.hay = said(`${q.no} ${q.no.replace('-', '')} ${q.name} ${q.sub} ${q.set.name} ${q.scale}`);
let found = all;
function seek() {
  const words = said($('seek').value).split(/\s+/).filter(Boolean), on = words.length > 0; found = on ? all.filter(q => words.every(w => q.hay.includes(w))) : all; const hit = new Set(found);
  for (const q of all) q.row.hidden = !hit.has(q);
  for (const f of $('index').querySelectorAll('details')) { const n = [...f.querySelectorAll('a.sheet[href^="#"]')].filter(a => !a.hidden).length; f.hidden = on && !n; f.open = on ? n > 0 : f === sheet?.set.fold; for (const a of f.querySelectorAll('a[download]')) a.hidden = on; }
  $('hits').textContent = on ? found.length ? `${found.length} of ${all.length}` : 'No sheet has all these words' : ''; $('index').classList.toggle('seeking', on); if (!on) sheet?.row.scrollIntoView({ block: 'nearest' });
}
$('seek').addEventListener('input', seek);
$('seek').addEventListener('keydown', e => { if (e.key === 'Enter' && found.length && $('seek').value.trim()) { location.hash = found[0].no; if (found[0] === sheet) document.body.classList.remove('index-open'); } if (e.key === 'Escape') { $('seek').value = ''; seek(); $('seek').blur(); } });
addEventListener('keydown', e => { if (e.key === '/' && !e.target.closest('input, select') && !e.ctrlKey && !e.metaKey) { e.preventDefault(); document.body.classList.add('index-open'); $('sheets').setAttribute('aria-expanded', true); $('seek').focus(); $('seek').select(); } });

// ---- one sheet on the desk: only the part in view is drawn, so it stays sharp at any zoom. Every sheet is a small file of its own, cut from the set by build.mjs
const book = q => { const url = `cad/${q.set.id}/${q.no}.pdf`; for (const [k, d] of files) if (files.size > 5 && k !== url) { files.delete(k); d.then(f => f.destroy(), () => {}); }      // the last few stay open
  if (!files.has(url)) files.set(url, pdfjs.getDocument({ url }).promise.catch(e => { files.delete(url); $('wait').hidden = false; $('wait').textContent = `The drawings did not open (${e.message}). Reload the page to try again.`; throw e; })); return files.get(url); };
let page, sheet, view = { k: 1, x: 0, y: 0 }, drawn, canvas, job, timer;
const area = () => ({ w: desk.clientWidth, h: desk.clientHeight - $('strip').offsetHeight });
function place() { follow(); if (canvas && drawn) { const s = view.k / drawn.k; canvas.style.transform = `translate(${view.x - drawn.x * s}px,${view.y - drawn.y * s}px) scale(${s})`; } }
async function draw() {
  clearTimeout(timer); job?.cancel(); const p = page, v = { ...view }, { w, h } = area(), d = Math.min(devicePixelRatio, 2), c = document.createElement('canvas');
  c.width = w * d; c.height = h * d; c.style.width = `${w}px`; c.style.height = `${h}px`;
  const busy = setTimeout(() => { $('wait').hidden = false; $('wait').textContent = `Drawing ${sheet.no}`; }, 350);
  try {
    job = p.render({ canvas: c, viewport: p.getViewport({ scale: v.k * d, offsetX: v.x * d, offsetY: v.y * d }), background: '#cfd5da00' });
    // a white sheet lies under the ink
    const g = c.getContext('2d'), vp = p.getViewport({ scale: v.k * d }); g.fillStyle = '#fff'; g.fillRect(v.x * d, v.y * d, vp.width, vp.height);
    await job.promise; if (p !== page) return; canvas?.remove(); canvas = c; drawn = v; desk.prepend(c); place(); desk.dataset.sheet = sheet.no;
  } catch (e) { if (e.name !== 'RenderingCancelledException') throw e; } finally { clearTimeout(busy); $('wait').hidden = true; }
}
const later = () => { place(); clearTimeout(timer); timer = setTimeout(draw, 140); };
function fit() { const { w, h } = area(), v = page.getViewport({ scale: 1 }); view.k = Math.min((w - 24) / v.width, (h - 24) / v.height); view.x = (w - v.width * view.k) / 2; view.y = (h - v.height * view.k) / 2; }
function zoom(f, x = area().w / 2, y = area().h / 2) { const k = Math.min(30, Math.max(.1, view.k * f)); f = k / view.k; view = { k, x: x - (x - view.x) * f, y: y - (y - view.y) * f }; later(); }

// ---- live map: the red box is the part of the ship you are looking at. Click the map to go there on the open plan
const NS = 'http://www.w3.org/2000/svg', shape = (tag, at) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(at)) e.setAttribute(k, v); $('ship').append(e); return e; }, MM = 72 / 25.4, TOP = 0, SIDE = -190; let keep = null;
fetch('cad/keyplan.json').then(r => r.json()).then(k => { const p = (rs, o) => rs.map(r => `M${r.map(([x, y]) => `${x},${o - y}`).join('L')}Z`).join(''); $('ship').prepend(...[[k.side, SIDE], [k.top, TOP]].map(([r, o]) => shape('path', { class: 'hull', d: p(r, o) }))); });
const boxTop = shape('rect', { class: 'here' }), boxSide = shape('rect', { class: 'here' }), put = (e, x0, y0, x1, y1) => { for (const [k, v] of Object.entries({ x: x0, y: y0, width: Math.max(4, x1 - x0), height: Math.max(4, y1 - y0) })) e.setAttribute(k, v); };
const planOf = s => s?.views.filter(v => v.kind === 'plan') ?? [], high = () => page.getViewport({ scale: 1 }).height;
/** part of the sheet on screen, in mm from its lower left corner */
const seen = () => { const { w, h } = area(), f = x => x / view.k / MM; return [f(-view.x), high() / MM - f(h - view.y), f(w - view.x), high() / MM - f(-view.y)]; };
function lookAt() { const v = planOf(sheet)[0]; if (!v || !page) return null; const [a, b, c, d] = seen(); return [v.o[0] + ((a + c) / 2 - v.mm[0]) * v.k, v.o[1] + ((b + d) / 2 - v.mm[1]) * v.k, view.k / fitK() * 1]; }
const fitK = () => { const { w, h } = area(), v = page.getViewport({ scale: 1 }); return Math.min((w - 24) / v.width, (h - 24) / v.height); };
/** centre the desk on a place of the ship: metres towards the bow, metres to port */
function goTo(x, y, z = Math.max(3, view.k / fitK())) { const v = planOf(sheet)[0]; if (!v) return; if (z > 1.05) { view.k = fitK() * z; const { w, h } = area(), mx = v.mm[0] + (x - v.o[0]) / v.k, my = v.mm[1] + (y - v.o[1]) / v.k; view.x = w / 2 - mx * MM * view.k; view.y = h / 2 - (high() - my * MM) * view.k; } later(); }
function follow() {
  const vs = planOf(sheet); $('map').hidden = !vs.length; if (!vs.length || !page) return; const [a, b, c, d] = seen(), on = vs.map(v => { const x0 = Math.max(a, v.mm[0]), y0 = Math.max(b, v.mm[1]), x1 = Math.min(c, v.mm[0] + v.mm[2]), y1 = Math.min(d, v.mm[1] + v.mm[3]); return x1 > x0 && y1 > y0 && { v, r: [v.o[0] + (x0 - v.mm[0]) * v.k, v.o[1] + (y0 - v.mm[1]) * v.k, v.o[0] + (x1 - v.mm[0]) * v.k, v.o[1] + (y1 - v.mm[1]) * v.k], s: (x1 - x0) * (y1 - y0) }; }).filter(Boolean).sort((p, q) => q.s - p.s)[0];
  for (const e of [boxTop, boxSide]) e.style.display = on ? '' : 'none'; if (!on) { $('spot').textContent = 'Not on the plan'; return; }
  const [x0, y0, x1, y1] = on.r, z = on.v.z; put(boxTop, x0, TOP - y1, x1, TOP - y0); put(boxSide, x0, SIDE - z - 4, x1, SIDE - z); const y = (y0 + y1) / 2; $('spot').textContent = `Deck ${Math.round((92 - z) / 4)}  ${Math.round((x0 + x1) / 2)} m  ${Math.abs(Math.round(y))} m ${y < -.5 ? 'stbd' : y > .5 ? 'port' : 'mid'}`;
}
$('ship').addEventListener('click', e => { const m = $('ship').getScreenCTM(), p = new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse()); goTo(p.x, p.y > -110 ? TOP - p.y : 0); });

const link = (text, href, file) => { const a = document.createElement('a'); a.textContent = text; a.href = href; if (file) a.download = ''; $('files').append(a); };
async function open() {
  const s = all.find(q => q.no === decodeURIComponent(location.hash.slice(1))) ?? all.find(q => q.no === 'G-010') ?? all[0];
  if (s === sheet) return; sheet?.row.removeAttribute('aria-current'); sheet = s; s.row.setAttribute('aria-current', 'page'); if (!s.row.hidden) s.set.fold.open = true; document.body.classList.remove('index-open'); $('sheets').setAttribute('aria-expanded', false); $('spot').textContent = ''; s.row.scrollIntoView({ block: 'nearest' });
  document.title = `${s.no} ${s.name}, ISV Perihelion`; $('name').textContent = `${s.no}  ${s.name}`; $('files').replaceChildren();
  const z = s.views.find(v => v.z !== undefined)?.z, deck = z === undefined ? null : String(Math.round((92 - z) / 4)), room = ship.rooms.find(r => r.type === s.title);
  if (deck) { const n = deck.padStart(2, '0'); link('See it in 3D', `./#deck=${deck}`); const twin = all.filter(q => q === s || q.views.some(v => v.z === z)); $('same').hidden = twin.length < 2; $('trade').replaceChildren(...twin.map(q => new Option(`${q.no} ${q.name}`, q.no, q === s, q === s))); if (s.set.id === 'A') for (const [kind, f] of [['dxf', `deck_${n}.dxf`], ['step', `deck_${n}.step.zip`]]) if (set[kind][f]) link(`${kind.toUpperCase()} (${mb(set[kind][f])}${f.endsWith('zip') ? ', zipped' : ''})`, `cad/${kind}/${f}`, true); }
  else $('same').hidden = true; if (!deck && room) link('See it in 3D', `./#room=${room.id}`);
  const p = await (await book(s)).getPage(1); if (s !== sheet) return; page = p; fit(); if (keep) { goTo(...keep); keep = null; } draw(); follow();
}
addEventListener('hashchange', open); addEventListener('resize', () => { if (page) { fit(); later(); } });
$('trade').onchange = e => { keep = lookAt(); location.hash = e.target.value; }; $('sheets').onclick = () => { const on = document.body.classList.toggle('index-open'); $('sheets').setAttribute('aria-expanded', on); if (on && matchMedia('(pointer: fine)').matches) $('seek').focus(); };
$('prev').onclick = () => { const q = all[all.indexOf(sheet) - 1]; if (q) location.hash = q.no; }; $('next').onclick = () => { const q = all[all.indexOf(sheet) + 1]; if (q) location.hash = q.no; };
new ResizeObserver(() => document.documentElement.style.setProperty('--stripe', `${$('strip').offsetHeight}px`)).observe($('strip'));
$('fit').onclick = () => { fit(); later(); }; $('in').onclick = () => zoom(1.6); $('out').onclick = () => zoom(1 / 1.6);
desk.addEventListener('wheel', e => { e.preventDefault(); const b = desk.getBoundingClientRect(); zoom(Math.exp(-e.deltaY * (e.deltaMode ? .05 : .0016)), e.clientX - b.left, e.clientY - b.top); }, { passive: false });
desk.addEventListener('dblclick', e => { if (!e.target.closest('.strip, .map')) { const b = desk.getBoundingClientRect(); zoom(2, e.clientX - b.left, e.clientY - b.top); } });
const fingers = new Map();
desk.addEventListener('pointerdown', e => { if (e.target.closest('.strip, .map')) return; desk.setPointerCapture(e.pointerId); fingers.set(e.pointerId, e); desk.classList.add('drag'); });
desk.addEventListener('pointermove', e => {
  const was = fingers.get(e.pointerId); if (!was || !page) return; const other = [...fingers].find(([k]) => k !== e.pointerId)?.[1]; fingers.set(e.pointerId, e);
  if (!other) { view.x += e.clientX - was.clientX; view.y += e.clientY - was.clientY; return later(); }
  const b = desk.getBoundingClientRect(), gap = q => Math.hypot(q.clientX - other.clientX, q.clientY - other.clientY); zoom(gap(e) / Math.max(1, gap(was)), (e.clientX + other.clientX) / 2 - b.left, (e.clientY + other.clientY) / 2 - b.top);
});
for (const t of ['pointerup', 'pointercancel']) desk.addEventListener(t, e => { fingers.delete(e.pointerId); if (!fingers.size) desk.classList.remove('drag'); });
addEventListener('keydown', e => { const i = all.indexOf(sheet) + ({ ArrowRight: 1, PageDown: 1, ArrowLeft: -1, PageUp: -1 }[e.key] ?? NaN); if (all[i] && !e.target.closest('select, input')) { e.preventDefault(); location.hash = all[i].no; } });
open();
