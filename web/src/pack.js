// Joins the many small parts of a model into one draw per material. The parts stay separate inside it:
// each keeps its own place, can be hidden and is left out when it is off screen.
import * as T from 'three';

const still = new T.Matrix4(), breath = () => new Promise(r => setTimeout(r));

/** Normals and colours come as three bytes; graphics cards want four, and would otherwise convert them on every upload */
function four(a, last) {
  if (!a || a.itemSize !== 3 || a.array.BYTES_PER_ELEMENT !== 1) return a;
  const out = new a.array.constructor(a.count * 4), from = a.array, step = a.isInterleavedBufferAttribute ? a.data.stride : 3, start = a.isInterleavedBufferAttribute ? a.offset : 0;
  for (let i = 0, j = start, k = 0; i < a.count; i++, j += step, k += 4) { out[k] = from[j]; out[k + 1] = from[j + 1]; out[k + 2] = from[j + 2]; out[k + 3] = last; }
  return new T.BufferAttribute(out, 4, a.normalized);
}
function slim(g) {
  const s = new T.BufferGeometry(); s.setIndex(g.index); s.boundingBox = g.boundingBox; s.boundingSphere = g.boundingSphere;
  for (const n of ['position', 'normal', 'uv', 'uv1', 'color']) { const a = g.getAttribute(n); if (a) s.setAttribute(n, n === 'color' ? four(a, 255) : n === 'normal' ? four(a, 0) : a); }
  return s;
}
const kindOf = m => { const g = m.geometry; return m.material.uuid + ['position', 'normal', 'uv', 'uv1', 'color'].map(n => { const a = g.getAttribute(n); return a ? `${n}${a.itemSize}${a.array.constructor.name}${a.normalized}` : ''; }); };

/** Takes a loaded model and gives back what to draw. The model itself stays in `userData.tree`, for names, places and moving parts; tell `sync` when one of them moves or hides */
export async function pack(tree, atOnce = false) {
  tree.updateMatrixWorld(true); const groups = new Map(), out = new T.Group(); out.userData.tree = tree;
  tree.traverse(o => { if (o.isMesh) { const k = kindOf(o); if (!groups.has(k)) groups.set(k, []); groups.get(k).push(o); } });
  let since = performance.now();
  for (const parts of groups.values()) {
    const shapes = new Map(); let points = 0, corners = 0;
    for (const m of parts) if (!shapes.has(m.geometry)) { shapes.set(m.geometry, -1); points += m.geometry.attributes.position.count; corners += m.geometry.index.count; }
    const b = new T.BatchedMesh(parts.length, points, corners, parts[0].material); b.sortObjects = !parts[0].material.transparent || parts.length > 1;
    for (const m of parts) {
      let id = shapes.get(m.geometry); if (id < 0) { id = b.addGeometry(slim(m.geometry)); shapes.set(m.geometry, id); }
      const n = b.addInstance(id); b.setMatrixAt(n, m.matrixWorld); m.userData.slot = [b, n];
      if (!atOnce && performance.now() - since > 8) { await breath(); since = performance.now(); }      // let the picture and the controls go on
    }
    lighten(b); b.computeBoundingSphere(); b.boundingSphere.radius += 25;      // room for doors, cranes and fans to move
    for (const m of parts) m.geometry = m.geometry.boundingSphere ? hollow(m.geometry) : m.geometry;
    b.matrixAutoUpdate = false; b.matrixWorld.copy(still); out.add(b);
  }
  sync(tree, false); return out;
}
/** The graphics card has its own copy of the shading data, so ours can go once it is sent. Measuring needs places and corners only */
function gone() { this.array = new this.array.constructor(0); }
function lighten(b) {
  const all = b.geometry.attributes; for (const n in all) if (n !== 'position') all[n].onUpload(gone);
  b.raycast = function (...a) { b.geometry.attributes = { position: all.position }; try { T.BatchedMesh.prototype.raycast.apply(b, a); } finally { b.geometry.attributes = all; } };
}
/** Only the size of a part is needed once its points are in the batch */
const hollows = new WeakMap();
function hollow(g) { let h = hollows.get(g); if (!h) { h = new T.BufferGeometry(); h.boundingBox = g.boundingBox; h.boundingSphere = g.boundingSphere; hollows.set(g, h); } return h; }

/** Passes the place and visibility of a part, and of all parts on it, to the batches */
export function sync(o, moved = true) {
  if (moved) o.updateWorldMatrix(false, true);
  let seen = true; for (let p = o.parent; p; p = p.parent) if (p.visible === false) { seen = false; break; }
  (function walk(n, seen) { seen &&= n.visible; const s = n.userData.slot; if (s) { if (moved) s[0].setMatrixAt(s[1], n.matrixWorld); s[0].setVisibleAt(s[1], seen); } for (const c of n.children) walk(c, seen); })(o, seen);
}
/** Hides or shows one part */
export function show(o, on) { if (o.visible === on) return false; o.visible = on; sync(o, false); return true; }
