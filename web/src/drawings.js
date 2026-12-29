import * as pdfjs from 'pdfjs-dist/build/pdf.min.mjs';
pdfjs.GlobalWorkerOptions.workerSrc = new URL('pdf.worker.min.mjs', import.meta.url).href;
const $ = id => document.getElementById(id), desk = $('desk');
const [set, ship] = await Promise.all(['cad/sheets.json', 'ship.json'].map(u => fetch(u).then(r => { if (!r.ok) throw Error(`${u}: ${r.status}`); return r.json(); })));
const mb = n => n < 1e6 ? `${Math.max(1, Math.round(n / 1e3))} KB` : `${(n / 1e6).toFixed(1)} MB`;

// ---- list of sheets
const group = no => no < 'A-100' ? 'General' : no < 'A-200' ? 'Decks' : 'Room types';
let last = '';
for (const s of set.sheets) {
  if (group(s.no) !== last) { const h = document.createElement('h2'); h.textContent = last = group(s.no); $('index').append(h); }
  const a = document.createElement('a'); a.className = 'sheet'; a.href = `#${s.no}`;
  const part = /[A-Z]$/.test(s.no) && s.sub.split(', ')[1]; s.name = part ? `${s.title}, ${part}` : s.title;   // a deck drawn on two sheets
  for (const t of [s.no, s.name, s.scale]) { const e = document.createElement('span'); e.textContent = t; a.append(e); }
  s.row = a; $('index').append(a);
}
const h = document.createElement('h2'); h.textContent = 'Whole ship'; $('index').append(h);
for (const [name, href, size] of [['All sheets (PDF, A1)', 'cad/perihelion_drawings.pdf', set.pdf], ['Hull shape (STEP, zipped)', 'cad/step/hull_massing.step.zip', set.step['hull_massing.step.zip']]]) if (size) {
  const a = document.createElement('a'); a.className = 'sheet'; a.href = href; a.download = ''; a.style.gridTemplateColumns = '1fr auto';
  for (const t of [name, mb(size)]) { const e = document.createElement('span'); e.textContent = t; a.append(e); } $('index').append(a);
}

// ---- one sheet on the desk: only the part in view is drawn, so it stays sharp at any zoom
const pdf = await pdfjs.getDocument({ url: 'cad/perihelion_drawings.pdf', disableAutoFetch: true }).promise.catch(e => { $('wait').textContent = `The drawings did not open (${e.message}). Reload the page to try again.`; throw e; });
let page, sheet, view = { k: 1, x: 0, y: 0 }, drawn, canvas, job, timer;
const area = () => ({ w: desk.clientWidth, h: desk.clientHeight - $('strip').offsetHeight });
function place() { if (canvas && drawn) { const s = view.k / drawn.k; canvas.style.transform = `translate(${view.x - drawn.x * s}px,${view.y - drawn.y * s}px) scale(${s})`; } }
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

const link = (text, href, file) => { const a = document.createElement('a'); a.textContent = text; a.href = href; if (file) a.download = ''; $('files').append(a); };
async function open() {
  const s = set.sheets.find(q => q.no === decodeURIComponent(location.hash.slice(1))) ?? set.sheets.find(q => q.no === 'A-010') ?? set.sheets[0];
  if (s === sheet) return; sheet?.row.removeAttribute('aria-current'); sheet = s; s.row.setAttribute('aria-current', 'page'); s.row.scrollIntoView({ block: 'nearest' });
  document.title = `${s.no} ${s.name}, ISV Perihelion`; $('name').textContent = `${s.no}  ${s.name}`; $('files').replaceChildren();
  const deck = /^Deck (\d+)/.exec(s.title)?.[1], room = ship.rooms.find(r => r.type === s.title);
  if (deck) { const n = deck.padStart(2, '0'); link('See it in 3D', `./#deck=${deck}`); for (const [kind, f] of [['dxf', `deck_${n}.dxf`], ['step', `deck_${n}.step.zip`]]) if (set[kind][f]) link(`${kind.toUpperCase()} (${mb(set[kind][f])}${f.endsWith('zip') ? ', zipped' : ''})`, `cad/${kind}/${f}`, true); }
  else if (room) link('See it in 3D', `./#room=${room.id}`);
  const p = await pdf.getPage(s.page); if (s !== sheet) return; page = p; fit(); draw();
}
addEventListener('hashchange', open); addEventListener('resize', () => { if (page) { fit(); later(); } });
$('fit').onclick = () => { fit(); later(); }; $('in').onclick = () => zoom(1.6); $('out').onclick = () => zoom(1 / 1.6);
desk.addEventListener('wheel', e => { e.preventDefault(); const b = desk.getBoundingClientRect(); zoom(Math.exp(-e.deltaY * (e.deltaMode ? .05 : .0016)), e.clientX - b.left, e.clientY - b.top); }, { passive: false });
desk.addEventListener('dblclick', e => { if (!e.target.closest('.strip')) { const b = desk.getBoundingClientRect(); zoom(2, e.clientX - b.left, e.clientY - b.top); } });
const fingers = new Map();
desk.addEventListener('pointerdown', e => { if (e.target.closest('.strip')) return; desk.setPointerCapture(e.pointerId); fingers.set(e.pointerId, e); desk.classList.add('drag'); });
desk.addEventListener('pointermove', e => {
  const was = fingers.get(e.pointerId); if (!was || !page) return; const other = [...fingers].find(([k]) => k !== e.pointerId)?.[1]; fingers.set(e.pointerId, e);
  if (!other) { view.x += e.clientX - was.clientX; view.y += e.clientY - was.clientY; return later(); }
  const b = desk.getBoundingClientRect(), gap = q => Math.hypot(q.clientX - other.clientX, q.clientY - other.clientY); zoom(gap(e) / Math.max(1, gap(was)), (e.clientX + other.clientX) / 2 - b.left, (e.clientY + other.clientY) / 2 - b.top);
});
for (const t of ['pointerup', 'pointercancel']) desk.addEventListener(t, e => { fingers.delete(e.pointerId); if (!fingers.size) desk.classList.remove('drag'); });
addEventListener('keydown', e => { const i = set.sheets.indexOf(sheet) + ({ ArrowRight: 1, PageDown: 1, ArrowLeft: -1, PageUp: -1 }[e.key] ?? NaN); if (set.sheets[i]) { e.preventDefault(); location.hash = set.sheets[i].no; } });
open();
