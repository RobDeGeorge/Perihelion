// Free-flying viewer. Everything stands in its real place in metres: x starboard, y up, bow towards -z.
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { MeshoptDecoder } from 'meshoptimizer/decoder';
import { floorMirror } from './mirror.js';
import { pack, show, sync } from './pack.js';

const $ = id => document.getElementById(id), V3 = (...a) => new T.Vector3(...a), clamp = T.MathUtils.clamp;
const touch = matchMedia('(pointer: coarse)').matches, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = matchMedia('(max-width: 760px), (max-height: 520px) and (pointer: coarse)');
const view = $('view'), over = $('over'), pen = over.getContext('2d');

// ---- picture
// Lamps that are off or out of reach cost nothing: skip their share of the surface shader
T.ShaderChunk.lights_fragment_begin = T.ShaderChunk.lights_fragment_begin.replaceAll('RE_Direct( directLight,', 'if ( directLight.color != vec3( 0.0 ) ) RE_Direct( directLight,');
// A reversed depth buffer is as fine as a logarithmic one, but lets the graphics card skip what is hidden. Browsers without it get the logarithmic one
const reversed = !!document.createElement('canvas').getContext('webgl2')?.getExtension('EXT_clip_control');
const R = new T.WebGLRenderer({ canvas: view, antialias: false, reversedDepthBuffer: reversed, logarithmicDepthBuffer: !reversed, powerPreference: 'high-performance' });
R.debug.checkShaderErrors = false;      // the check makes the page wait for every shader; set it to true when changing one
R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.05;
const S = new T.Scene(); S.background = new T.Color('#04060a'); S.matrixWorldAutoUpdate = false;      // nearly everything stands still; what moves updates its own place
const cam = new T.PerspectiveCamera(62, 1, .05, 40000); cam.rotation.order = 'YXZ';
const sun = new T.DirectionalLight('#fff0dc', 4), fill = new T.DirectionalLight('#6f95ff', .7), aft = new T.DirectionalLight('#8fb6ff', 1.4), sky = new T.HemisphereLight('#a9b8cf', '#2a2c33', 1.1);
sun.position.set(.6, .75, -.35); fill.position.set(-.7, -.35, .5); aft.position.set(.35, .5, 1); S.add(sun, fill, aft, sky);
const LAMPS = touch ? 5 : 10, lamps = Array.from({ length: LAMPS }, () => { const l = new T.PointLight('#fff', 0, 8, 2); S.add(l); return l; });   // a fixed number: changing it would rebuild every shader
{ // stars ride with the camera and ignore the cutting planes
  const p = []; for (let i = 0; i < 1500; i++) { const y = Math.random() * 2 - 1, a = Math.random() * 6.283, r = Math.sqrt(1 - y * y); p.push(r * Math.cos(a), y, r * Math.sin(a)); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3));
  const s = new T.Points(g, new T.ShaderMaterial({ depthTest: false, depthWrite: false, vertexShader: 'varying float b;void main(){b=fract(position.x*917.);gl_Position=(projectionMatrix*vec4(mat3(viewMatrix)*position*100.,1.)).xyzw;gl_PointSize=b>.93?2.:1.;}', fragmentShader: 'varying float b;void main(){gl_FragColor=vec4(vec3(.62,.68,.78)*(.12+.88*b*b*b),1.);}' }));
  s.frustumCulled = false; s.renderOrder = -10; s.raycast = () => {}; S.add(s);
}
const E = new EffectComposer(R, new T.WebGLRenderTarget(1, 1, { type: T.HalfFloatType, samples: touch ? 0 : 4, depthTexture: reversed ? new T.DepthTexture(1, 1, T.FloatType) : null })), bloom = new UnrealBloomPass(new T.Vector2(1, 1), .2, .5, 1.1);

// The cutting planes count for the ship alone: the passes after it would need all their shaders again for every cut
let cuts = []; const uncut = [], cutting = (f, by = cuts) => { R.clippingPlanes = by; try { return f(); } finally { R.clippingPlanes = uncut; } };
const shipPass = new RenderPass(S, cam), draw = shipPass.render; shipPass.render = (...a) => cutting(() => draw.apply(shipPass, a)); E.addPass(shipPass); E.addPass(bloom); E.addPass(new OutputPass()); bloom.enabled = !touch;
// The picture is drawn only when something in it changes: `stir` asks for a while of drawing
let awake = 0; const stir = (ms = 300) => { awake = Math.max(awake, performance.now() + ms); };
let W = 1, H = 1, quality = 1, ratio = 1; const MOST = touch ? 1.6e6 : 4.2e6;      // pixels drawn at most, however big and fine the screen is
function size() { W = view.clientWidth; H = view.clientHeight; ratio = Math.min(devicePixelRatio, touch ? 1.5 : 1.75, Math.sqrt(MOST / Math.max(1, W * H))) * quality; R.setPixelRatio(ratio); R.setSize(W, H, false); E.setPixelRatio(ratio); E.setSize(W, H); stir(); cam.aspect = W / H; cam.updateProjectionMatrix(); const d = Math.min(devicePixelRatio, 2); const o = view.getBoundingClientRect(); $('aim').style.left = `${o.left + W / 2}px`; $('aim').style.top = `${o.top + H / 2}px`; over.width = W * d; over.height = H * d; pen.setTransform(d, 0, 0, d, 0, 0); }
new ResizeObserver(size).observe(view); size();
new ResizeObserver(([e]) => document.documentElement.style.setProperty('--foot', `${Math.ceil(e.borderBoxSize[0].blockSize)}px`)).observe(document.querySelector('.block'));

// ---- models: gzipped .glb files whose pictures are shared between them
const pictures = new Map(), TL = new T.ImageBitmapLoader().setOptions({ premultiplyAlpha: 'none', colorSpaceConversion: 'none' });      // unpacks pictures off the main thread
if (!touch) MeshoptDecoder.useWorkers(2);
const lean = touch || R.capabilities.maxTextureSize < 8192;      // the big sheets of screens at half size: see build.mjs
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).register(parser => ({
  name: 'shared_pictures',
  loadTexture(i) {
    const uri = parser.json.images[parser.json.textures[i].source ?? 0].uri;
    if (!pictures.has(uri)) pictures.set(uri, TL.loadAsync(`ships/${lean && /\/screens\w*_emissive/.test(uri) ? uri.replace('textures/', 'textures/half/') : uri}`).then(i => { const t = new T.Texture(i); t.needsUpdate = true; t.flipY = false; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; return t; }));
    return pictures.get(uri);
  },
}));
let loading = 0;
const status = m => { $('load').hidden = !m; $('load').textContent = m ?? ''; };
async function fetchModel(name) {
  loading++; status(loading > 1 ? `Loading ${loading} models` : 'Loading model');
  try {
    const r = await fetch(`ships/${name}.glb.gz`); if (!r.ok) throw Error(`${name}: ${r.status}`);
    const b = await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
    const { scene } = await loader.parseAsync(b, 'ships/'); scene.traverse(o => { if (o.material?.name === 'Deck') o.material.roughness = 1.5; }); return scene;      // floor plates duller than their picture says, or every lamp leaves a white patch on them
  } finally { loading--; status(loading ? `Loading ${loading} models` : null); }
}
const drop = o => o.traverse(m => { if (m.isBatchedMesh) m.dispose(); else m.geometry?.dispose(); if (m.material) m.material.dispose(); });
/** Builds the shaders and sends the pictures of a model before it is shown, so that flying does not stop for it */
let preparing = 0, warmed = false;
async function ready(o) {
  preparing++; try {
  R.setRenderTarget(E.readBuffer); const built = cutting(() => R.compileAsync(o, cam, S)); warmed = false; R.setRenderTarget(null); await built;
  const maps = new Set(); o.traverse(m => { for (const v of Object.values(m.material ?? {})) if (v?.isTexture) maps.add(v); });
  let since = performance.now(); for (const t of maps) if (!sent.has(t)) { sent.add(t); R.initTexture(t); if (performance.now() - since > 8) { await new Promise(r => setTimeout(r)); since = performance.now(); } } return o;
  } finally { preparing--; }
}
const sent = new WeakSet();

const ship = await fetch('ship.json').then(r => r.json()).catch(e => { $('what').textContent = 'The ship plan did not load. Reload the page to try again.'; throw e; });
const byId = new Map(ship.rooms.map(r => [r.id, r]));
for (const r of ship.rooms) {
  r.mid = r.fp.reduce((a, p) => a.add(V3(...p)), V3()).divideScalar(r.fp.length); r.reach = Math.max(...r.fp.map(p => r.mid.distanceTo(V3(...p))));
  r.top = r.type.startsWith('Hangar bay') ? 23 : r.h;
}
const DECKS = [...new Set(ship.rooms.map(r => r.deck))].sort((a, b) => a - b), floorOf = n => 92 - 4 * n;
const inPoly = (fp, x, z) => { let c = false; for (let i = 0, j = fp.length - 1; i < fp.length; j = i++) { const [a, , b] = fp[i], [d, , e] = fp[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };
const spaceAt = p => ship.spaces.find(q => p.y > q.y && p.y < q.top && inPoly(q.fp, p.x, p.z));
for (const q of ship.spaces) { const b = new T.Box3().setFromPoints(q.fp.map(p => V3(...p))), z = b.getSize(V3()); q.mid = b.getCenter(V3()); q.size = `${z.z.toFixed(0)} m long, ${z.x.toFixed(0)} m wide, ${q.top - q.y} m high`; q.reach = Math.max(z.x, z.z) / 2; }
const roomAt = p => ship.rooms.find(r => p.y > r.y - (r.deck === 1 ? 1.6 : .3) && p.y < r.y + r.top && inPoly(r.fp, p.x, p.z));

// ---- state
const st = { hull: 'solid', cut: 'none', at: { deck: DECKS.indexOf(12), long: 0, cross: -212 }, dims: false, measure: false }, open = () => st.hull !== 'solid' || st.cut !== 'none';
const planes = [new T.Plane(), new T.Plane()]; let box = new T.Box3(V3(-196, -73, -500), V3(196, 132, 500));

// ---- hull
let hull; const ghost = new T.MeshBasicMaterial({ color: '#86b7dc', transparent: true, opacity: .032, depthWrite: false, side: T.DoubleSide });
function dress() {
  if (!hull) return; hull.visible = st.hull !== 'off'; stir(); const dressing = hull.userData.tree.getObjectByName('HangarDressing'); if (dressing) show(dressing, !halls.hangar_in?.node);
  hull.traverse(m => { if (!m.isMesh) return; m.userData.own ??= m.material; m.material = st.hull === 'ghost' ? ghost : m.userData.own; m.userData.own.side = st.cut === 'none' ? T.FrontSide : T.DoubleSide; });
}
// Every room with windows has its own glass in the full hull model: `Pane_<room id>`. Once the room behind it is there, the glass goes and you look straight in.
const panes = new Map(), present = id => standing.has(id) || !!halls[byId.get(id)?.shell]?.node, glaze = () => { for (const [id, o] of panes) if (show(o, !present(id))) stir(); };
const JETS = { EngineGlow: [.36, .62], JetCore: [.45, 1] }, jets = new Set(), BLUE = new T.Color(.42, .74, 1), PALE = new T.Color(.62, .84, 1);
/** The light of the engines, set for the bloom of this page: near, each engine can be seen in its bell; from afar they run together into one blue glow. The halo is wider near the stern: brighter gas would hide the engines */
function burn() { const far = T.MathUtils.smoothstep(Math.hypot(cam.position.x, cam.position.y, cam.position.z - 500), 150, 600); if (!indoors) bloom.strength += .24 * (1 - far); shine(far); for (const m of jets) { const [a, b] = JETS[m.name]; m.emissiveIntensity = m.userData.full * (a + (b - a) * far); if (m.name === 'EngineGlow') m.emissive.lerpColors(PALE, BLUE, far); } }
// Phones draw no bloom. There each bell and each nacelle gets one soft patch of light instead, found from the shape of the glowing parts: seen from astern only, never indoors or with the ship opened
const halos = [], HAZE = [new T.Color(.14, .42, 1), new T.Color(.22, .52, 1)], SOFT = touch && (() => { const c = document.createElement('canvas'), g = c.getContext('2d'), k = g.createRadialGradient(64, 64, 0, 64, 64, 64); c.width = c.height = 128; for (const [at, a] of [[0, .75], [.15, .5], [.4, .16], [.7, .04], [1, 0]]) k.addColorStop(at, `rgba(255,255,255,${a})`); g.fillStyle = k; g.fillRect(0, 0, 128, 128); return new T.CanvasTexture(c); })();
function halo(t) {
  for (const h of halos.splice(0)) { S.remove(h); h.material.dispose(); } const found = [], v = V3();
  t.traverse(o => { if (!o.isMesh || !/^Engine(Glow|Core)$/.test(o.material.name) || !o.geometry.index) return; const p = o.geometry.attributes.position, ix = o.geometry.index, par = Int32Array.from({ length: p.count }, (_, i) => i), top = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; }, parts = new Map(), same = new Map();
    for (let i = 0; i < p.count; i++) { const k = `${Math.round(p.getX(i) * 20)},${Math.round(p.getY(i) * 20)},${Math.round(p.getZ(i) * 20)}`, j = same.get(k); if (j === undefined) same.set(k, i); else par[top(i)] = top(j); }      // corners at one place belong together
    for (let i = 0; i < ix.count; i += 3) { const a = top(ix.getX(i)); par[top(ix.getX(i + 1))] = a; par[top(ix.getX(i + 2))] = a; }
    for (let i = 0; i < p.count; i++) { const k = top(i); if (!parts.has(k)) parts.set(k, new T.Box3()); parts.get(k).expandByPoint(v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld)); }
    for (const b of parts.values()) { const c = b.getCenter(V3()); found.push({ x: c.x, y: c.y, z: c.z, r: Math.max(b.max.x - b.min.x, b.max.y - b.min.y) / 2, core: o.material.name === 'EngineCore' }); } });
  const spots = []; for (const f of found.sort((a, b) => b.r - a.r)) { const s = spots.find(s => Math.hypot(s.x - f.x, s.y - f.y) < s.r); if (!s && f.r > 8) spots.push(f); }      // the biggest ring of each bell, and what lies inside it
  for (const s of spots) { const h = new T.Sprite(new T.SpriteMaterial({ map: SOFT, color: s.core ? HAZE[1] : HAZE[0], blending: T.AdditiveBlending, depthTest: false, depthWrite: false })); h.position.set(s.x, s.y, s.z); h.userData = s; h.renderOrder = 6; h.raycast = () => {}; halos.push(h); S.add(h); }
}
function shine(far) { for (const h of halos) { const aft = tmp.copy(cam.position).sub(h.position).normalize().z, a = indoors || open() ? 0 : T.MathUtils.smoothstep(aft, .08, .55), u = h.userData; h.visible = a > 0; h.material.opacity = a * (u.core ? 1 : .5 + .3 * far); h.scale.setScalar(u.r * (u.core ? 6 : 3)); h.updateMatrixWorld(); } }
async function setHull(name) { const t = await fetchModel(name), b = new T.Box3(); t.updateMatrixWorld(true);
  t.traverse(o => { if (!o.isMesh) return; const k = JETS[o.material.name]; if (!k) b.expandByObject(o); else if (!jets.has(o.material)) { o.material.userData.full = o.material.emissiveIntensity; jets.add(o.material); } });      // jets are no part of the size of the ship
  if (touch) halo(t); const h = await pack(t, !hull); if (hull) await ready(h); if (hull) { S.remove(hull); drop(hull); } hull = h; S.add(h); for (const m of jets) if (!h.children.some(c => c.material === m)) jets.delete(m); if (!b.isEmpty()) box = b; panes.clear(); t.traverse(o => { const m = /^Pane_(\w+)$/.exec(o.name); if (m) panes.set(m[1], o); }); glaze(); dress(); document.body.dataset.ready = name; }

// ---- corridors, hangar, and the rooms that take the shape of the hull (built in place, many to a file)
// A section with several decks comes as one file per deck. For the light it stays one place: `whole`. No two may share a name: build.mjs checks it
const halls = {}; for (const s of [...ship.sections, ...ship.shells.map(s => ({ ...s, lights: [], shell: true }))]) for (const q of s.parts ?? [s]) {
  const h = halls[q.deck ? `${s.name}.${q.deck}` : s.name] = { file: q.file, box: new T.Box3(V3(...q.min), V3(...q.max)), lights: s.lights, shell: s.shell }; if (s.parts) h.whole = new T.Box3(V3(...s.min), V3(...s.max));
  if (s.shell) { h.rooms = s.rooms.filter(id => byId.has(id) && (!q.deck || id.startsWith(q.deck))).map(id => byId.get(id)); for (const r of h.rooms) r.shell = q.deck ? `${s.name}.${q.deck}` : s.name; }
}
halls.hangar_in = { file: 'interior_hangar', box: new T.Box3(V3(-46, -62, -255), V3(46, -36, -180)), lights: [] };
halls.gates = { file: 'interior_gates', box: new T.Box3(V3(-90, -61, -480), V3(90, 45, 430)), lights: [], fittings: true };      // the pressure doors of all the big halls
const doors = [], turning = new Set(), WARM = [1, .9, .77], SOCKET = { Night: [100, 45, [.55, .7, 1]], Store: [330, 48, WARM], Soft: [330, 40, WARM], Work: [160, 30, WARM], Room: [45, 18, WARM], Niche: [12, 8, WARM], Water: [300, 48, [.35, .85, .95]], Cold: [340, 55, [.78, .9, 1]], Hot: [260, 26, [1, .4, .12]], Bay: [900, 60, WARM], Hall: [1100, 85, WARM], Sun: [950, 95, [1, .95, .85]], Core: [650, 80, [.16, .45, 1]] };   // brightness and reach by lamp name, as in bevy_demo/src/hangar.rs
/** Parts that turn or sway, read from their names: Spin_<axis>_<rate>_<name>, Swing_<axis>_<rate>_<reach>_<name>, Slide_ the same with the reach in cm. A part's own pieces repeat its name with a number after it */
function movers(root) {
  const list = []; root.updateMatrixWorld(true); root.traverse(o => { const m = /^(Spin|Swing|Slide)_([XYZ])_(-?\d+)_(?:(\d+)_)?/.exec(o.name); if (m && !(/^S(pin|wing|lide)_/.test(o.parent?.name ?? '') && o.name.startsWith(o.parent.name))) list.push({ o, swing: m[1] === 'Swing', axis: V3(+(m[2] === 'X'), +(m[2] === 'Y'), +(m[2] === 'Z')), rate: m[3] / 10, reach: (m[4] ?? 0) / 100, rest: o.quaternion.clone(), from: m[1] === 'Slide' && o.position.clone(), ball: new T.Box3().setFromObject(o).getBoundingSphere(new T.Sphere()) }); });
  for (const m of list) m.ball.radius += m.reach; return list;
}
// The floor of the cistern. Not on phones, and no more once the picture had to be made simpler
const POOL = 'cistern', mirror = touch ? null : floorMirror(), inPool = () => quality === 1 && bloom.enabled && !open() && !!halls[POOL]?.node && halls[POOL].box.containsPoint(cam.position); mirror?.lights([sun, fill, aft, sky, ...lamps]);
async function loadHall(k) {
  const h = halls[k]; h.busy = true;
  try {
    const t = await fetchModel(h.file), moving = movers(t); if (k === POOL) mirror?.fit(t, 'MirrorSteel', h.box); h.fixed ??= h.lights; h.lights = [...h.fixed];
    const node = await ready(await pack(t)); if (k === POOL) mirror?.reflect(node); h.node = node; S.add(node); stir();
    t.traverse(o => { if ((o.userData.room || h.fittings) && o.userData.slide) doors.push({ hall: h, o, shut: o.position.clone(), at: o.getWorldPosition(V3()), slide: o.userData.slide, room: o.userData.room, held: o.userData.held, open: 0 }); if (o.name.startsWith('Socket_Light_')) h.lights.push([...o.getWorldPosition(V3()), ...(SOCKET[o.name.split('_')[2]] ?? [45, 18, WARM])]); });
    node.userData.moving = moving; if (moving.length) turning.add(node);
    if (k === 'hangar_in') dress();
  } catch (e) { console.warn(e); h.retry = performance.now() + 8000; } h.busy = false;
}
function leaveHall(k) {
  const h = halls[k]; S.remove(h.node); turning.delete(h.node); drop(h.node); h.node = null; h.lights = h.fixed; stir();
  for (let i = doors.length; i--;) if (doors[i].hall === h) doors.splice(i, 1); if (k === 'hangar_in') dress(); if (k === POOL) mirror?.rest();
}

// ---- rooms: one model per type, a copy in each place near the camera
const kinds = new Map(), standing = new Map(); let fetching = 0;
function kind(type) {
  let k = kinds.get(type); if (k) { k.used = performance.now(); return k; }
  k = { used: performance.now(), retry: 0 }; kinds.set(type, k); fetching++;
  fetchModel(ship.templates[type].file).then(ready).then(n => { k.node = n; }, e => { console.warn(e); setTimeout(() => kinds.delete(type), 8000); }).finally(() => fetching--); return k;
}
function stand(r) {
  const t = ship.templates[r.model], n = kinds.get(r.model).node.clone(true), gone = []; n.position.set(...r.at); n.rotation.y = r.yaw;
  n.traverse(o => {
    const v = t.variants.indexOf(o.name), s = /^Shutter_(\d+)$/.exec(o.name); if (v >= 0 && v !== r.variant % t.variants.length || s && !r.shut.includes(+s[1])) gone.push(o);
    if (o.name === 'DoorPanel') o.position.x = r.slide;
  });
  for (const o of gone) o.removeFromParent(); const moving = movers(n); n.userData.moving = moving; S.add(n); standing.set(r.id, n); if (moving.length) turning.add(n); n.updateMatrixWorld(true); stir();
}
function unstand(id) { const n = standing.get(id); S.remove(n); turning.delete(n); standing.delete(id); stir(); }

const sight = new T.Frustum(), tmpM = new T.Matrix4(), look = V3(), focus = V3(), tmp = V3(); let wantFull = false, hulling = false, hullAt = '';
// Indoors, what lies behind closed doors comes when you get near: rooms from REACH metres, halls from HALL, both further the faster you go. Floors and ceilings hide more than walls, so height counts for more.
const REACH = 26, HALL = 60, aisles = ship.sections.filter(s => s.file.startsWith('corridors_')).flatMap(s => s.lights);
const inside = p => indoors || !!roomAt(p) || !!spaceAt(p) || aisles.some(([x, y, z]) => Math.abs(x - p.x) < 5 && Math.abs(z - p.z) < 5 && Math.abs(y - p.y) < 3);      // `indoors` is only known once something is loaded
const offLevel = (p, low, high) => Math.max(0, low - p.y, p.y - high), toRoom = (p, r) => Math.hypot(Math.max(0, Math.hypot(p.x - r.mid.x, p.z - r.mid.z) - r.reach), offLevel(p, r.y, r.y + r.top) * 10);
const toHall = (p, b) => Math.hypot(Math.max(0, b.min.x - p.x, p.x - b.max.x), Math.max(0, b.min.z - p.z, p.z - b.max.z), offLevel(p, b.min.y, b.max.y) * 7);
function stream() {
  const p = cam.position; cam.getWorldDirection(look); const within = !open() && inside(p), lead = Math.min(60, vel.length() * 3); let outside = !within && !open(), near = outside ? 75 : REACH + lead, most = outside ? touch ? 8 : 22 : touch ? 5 : 12, deck = null; focus.copy(p);
  if (st.cut === 'deck') { // what matters is the spot on the deck you are looking at
    deck = DECKS[st.at.deck]; const y = floorOf(deck); if (p.y > y + 3 && look.y < -.05) focus.addScaledVector(look, Math.min(400, (p.y - y) / -look.y)); focus.y = y; near = 75; most = touch ? 8 : 26;
  } else if (open()) { near = 70; most = touch ? 6 : 20; }
  // What is wholly on the side cut away is neither loaded nor drawn. The rest comes in the order you see it: what the cut goes through, or what is near and in view, then the far ends.
  // On a whole ship, sections left far behind go again, or a long flight would fill the memory
  const due = [], opened = open(); if (opened) sight.setFromProjectionMatrix(tmpM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), cam.coordinateSystem, cam.reversedDepth);
  for (const [k, h] of Object.entries(halls)) {
    const b = h.box, far = b.distanceToPoint(p), called = deck ? b.min.y < floorOf(deck) + 3 && b.max.y > floorOf(deck) - 1 : st.cut === 'long' ? b.min.x < st.at.long + 3 : st.cut === 'cross' ? b.max.z > st.at.cross - 3 : opened || (!within ? far < 60 : h.rooms ? h.rooms.some(r => toRoom(p, r) < REACH + lead) : toHall(p, b) < HALL + lead);
    if (h.node) { if (!called && !opened && far > 130) leaveHall(k); else { const on = called || !opened; if (h.node.visible !== on) { h.node.visible = on; stir(); } } }
    else if (called && !h.busy && !(h.retry > performance.now())) due.push([st.cut === 'long' ? Math.max(0, st.at.long - b.max.x) : st.cut === 'cross' ? Math.max(0, b.min.z - st.at.cross) : far + (opened && !sight.intersectsBox(b) ? 1000 : 0), k]);
  }
  due.sort((a, b) => a[0] - b[0]); for (const [, k] of due) if (loading < (opened ? 10 : 4)) loadHall(k);
  const flat = r => { if (within) return toRoom(p, r); tmp.copy(focus).sub(r.mid); if (!deck) tmp.y *= 3; return tmp.length() - r.reach; };
  const cutaway = r => st.cut === 'long' && r.mid.x - r.reach > st.at.long || st.cut === 'cross' && r.mid.z + r.reach < st.at.cross;
  const want = ship.rooms.filter(r => r.at && (!deck || r.deck === deck) && (!outside || r.win) && !cutaway(r)).map(r => [flat(r), r]).filter(([d]) => d < near).sort((a, b) => a[0] - b[0]).slice(0, most), ids = new Set(want.map(q => q[1].id));
  let placed = 0;
  for (const [, r] of want) { if (standing.has(r.id)) { kind(r.model); continue; } if (!kinds.has(r.model) && fetching >= 3) continue; if (kind(r.model).node && placed++ < 3) stand(r); }
  for (const id of standing.keys()) if (!ids.has(id)) { const r = byId.get(id); if ((deck && r.deck !== deck) || standing.size > most + 4 || flat(r) > near * 1.35) unstand(id); }
  glaze();
  // phones get the middle hull from afar, and the full one, with its real window openings, only when close; indoors only near a window
  if (wantFull && !hulling) { const close = box.distanceToPoint(p) < 160, name = close ? 'perihelion_lod0' : 'perihelion_lod1'; if (hullAt !== 'perihelion_lod0' && hullAt !== name && (!within || ship.rooms.some(r => r.win && toRoom(p, r) < REACH + lead))) { hulling = true; setHull(name).then(() => { hullAt = name; hulling = false; }, e => { console.warn(e); setTimeout(() => { hulling = false; }, 8000); }); } }
  // forget room models that nobody has been near for a while
  const loaded = [...kinds].filter(([, k]) => k.node).sort((a, b) => a[1].used - b[1].used), limit = touch ? 7 : 18;
  for (const [t, k] of loaded.slice(0, Math.max(0, loaded.length - limit))) if (![...standing.keys()].some(id => byId.get(id).model === t)) { drop(k.node); kinds.delete(t); }
}

// ---- plan: a coloured floor for every room, shown whenever the ship is opened up
const FAMILY = [['Sleeping', '#7aa6c9', /cabin/i], ['Living', '#d9a35c', /mess|galley|lounge|gym|observation|laundry/i], ['Working', '#8fae7c', /office|brief|operat|bridge|comput|laborat|workshop|control$|ready|drive/i], ['Health and safety', '#c9695a', /medbay|shelter|pods|eva/i], ['Plant', '#a08bbd', /reactor|machin|power|air|tank|hydro/i], ['Storage', '#a99f8c', /./]];
const family = r => FAMILY.find(f => f[2].test(r.type));
const plan = new T.Group(); plan.visible = false; S.add(plan);
{
  const pos = [], col = [], line = [], c = new T.Color();
  for (const r of ship.rooms) { c.set(family(r)[1]); const y = r.y - .04; for (let i = 1; i < r.fp.length - 1; i++) for (const p of [r.fp[0], r.fp[i], r.fp[i + 1]]) { pos.push(p[0], y, p[2]); col.push(c.r, c.g, c.b); } r.fp.forEach((p, i) => { const q = r.fp[(i + 1) % r.fp.length]; for (const h of [0, r.top]) line.push(p[0], y + h, p[2], q[0], y + h, q[2]); line.push(p[0], y, p[2], p[0], y + r.top, p[2]); }); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 3)); plan.add(new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide })));
  const l = new T.BufferGeometry(); l.setAttribute('position', new T.Float32BufferAttribute(line, 3)); const e = new T.LineSegments(l, new T.LineBasicMaterial({ color: '#c8d6e2', transparent: true, opacity: .35 })); e.raycast = () => {}; plan.add(e);
}

{ // big spaces: green outlines are modelled, amber ones are only planned
  const pos = [], col = [], c = new T.Color();
  for (const q of ship.spaces) { c.set(q.built ? '#8fd3a2' : '#f0b45c'); q.fp.forEach((p, i) => { const n = q.fp[(i + 1) % q.fp.length]; for (const y of [q.y, q.top]) pos.push(p[0], y, p[2], n[0], y, n[2]); const l = q.fp.at(i - 1), turn = Math.abs(Math.atan2(n[2] - p[2], n[0] - p[0]) - Math.atan2(p[2] - l[2], p[0] - l[0])), corner = Math.min(turn, 6.2832 - turn) > .35; if (corner) pos.push(p[0], q.y, p[2], p[0], q.top, p[2]); for (let k = 0; k < (corner ? 6 : 4); k++) col.push(c.r, c.g, c.b); }); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 3)); const e = new T.LineSegments(g, new T.LineBasicMaterial({ vertexColors: true })); e.raycast = () => {}; plan.add(e);
}

// ---- cutting
function applyCut() {
  const a = st.at, input = $('cutat'), n = $('cutname'); $('cutrow').hidden = st.cut === 'none'; let on = [];
  if (st.cut === 'deck') { const d = DECKS[a.deck], y = floorOf(d); planes[0].set(V3(0, -1, 0), y + 2.45); planes[1].set(V3(0, 1, 0), -(y - (d === 1 ? 1.7 : .5))); on = planes; Object.assign(input, { min: 0, max: DECKS.length - 1, step: 1, value: a.deck }); n.textContent = `Deck ${d}${ship.decks[d] ? `, ${ship.decks[d]}` : ''}`; }
  if (st.cut === 'long') { planes[0].set(V3(-1, 0, 0), a.long); on = [planes[0], planes[0]]; Object.assign(input, { min: Math.floor(box.min.x), max: Math.ceil(box.max.x), step: .5, value: a.long }); n.textContent = `${Math.abs(a.long).toFixed(1)} m ${a.long > 0 ? 'starboard' : a.long < 0 ? 'port' : 'centre line'}`; }
  if (st.cut === 'cross') { planes[0].set(V3(0, 0, 1), -a.cross); on = [planes[0], planes[0]]; Object.assign(input, { min: Math.floor(box.min.z), max: Math.ceil(box.max.z), step: .5, value: a.cross }); n.textContent = `${Math.abs(a.cross).toFixed(1)} m ${a.cross < 0 ? 'towards the bow' : 'towards the stern'}`; }
  // always two planes: another number would rebuild every shader
  cuts = on; plan.visible = open(); dress();
}
/** Builds the shaders of the other state, cut or whole, ahead of time in a quiet moment, so that the change does not make you wait */
function warm() {
  warmed = true; const own = new Set(), side = on => { for (const m of own) m.side = on ? T.DoubleSide : T.FrontSide; }, cut = st.cut !== 'none'; hull.traverse(m => { if (m.userData.own) own.add(m.userData.own); });
  side(!cut); R.setRenderTarget(E.readBuffer); try { cutting(() => R.compile(S, cam), cut ? uncut : [planes[0], planes[1]]); } finally { R.setRenderTarget(null); side(cut); }
}
function setCut(c, move = true) {
  st.cut = c; press('cut', c); applyCut(); if (!move) return;
  if (c === 'deck') deckView();
  if (c === 'long') jump(V3(430, 60, -215), V3(st.at.long, 20, -215));
  if (c === 'cross') jump(V3(0, 40, st.at.cross - 230), V3(0, 15, st.at.cross));
}
function visit(q) { picked = q; if (st.cut !== 'none') setCut('none', false); if (!q.built && st.hull === 'solid') { st.hull = 'ghost'; press('hull', 'ghost'); applyCut(); } const h = (q.top - q.y) / 2, m = q.mid.clone().setY(q.y + h); jump(q.built ? m.clone().add(V3(q.reach * .55, h * .3, q.reach * .55)) : m.clone().add(V3(q.mid.x < 0 ? -q.reach * 1.6 - 60 : q.reach * 1.6 + 60, q.reach * .7 + 50, -q.reach - 60)), m); if (small.matches) toggleRooms(false); }
function deckView() { const d = DECKS[st.at.deck], b = new T.Box3(); for (const r of ship.rooms) if (r.deck === d) for (const p of r.fp) if (d > 6 || r.mid.z < 0) b.expandByPoint(V3(...p)); const m = b.getCenter(V3()), s = b.getSize(V3()), h = clamp(Math.max(s.z * .8, s.x * .9 / Math.min(cam.aspect, 1.6)), 45, 260); jump(V3(m.x, floorOf(d) + h, m.z + h * .42), V3(m.x, floorOf(d), m.z)); }

// ---- flying
const keys = new Set(), vel = V3(), stick = { x: 0, y: 0, up: 0 }; let yaw = 0, pitch = 0, gear = 1, here = null, zone = null, picked = null, indoors = false, moved = 0;
const face = t => { const d = t.clone().sub(cam.position).normalize(); yaw = Math.atan2(-d.x, -d.z); pitch = Math.asin(clamp(d.y, -1, 1)); };
function jump(p, t) { cam.position.copy(p); face(t); vel.set(0, 0, 0); cam.rotation.set(pitch, yaw, 0); cam.updateMatrixWorld(true); stream(); }
const home = () => { picked = null; if (st.cut !== 'none') setCut('none', false); jump(V3(455, 235, -720).multiplyScalar(Math.max(1, .98 / cam.aspect)), V3(5, 5, -25)); };
function enter(r) { picked = null;
  if (st.cut !== 'none') setCut('none', false); const eye = r.y + 1.65, m = r.mid.clone().setY(eye - .25), p = r.door ? V3(...r.door).setY(eye) : V3(...r.fp[0]).setY(eye).lerp(m, .2);
  if (r.door) p.lerp(m, Math.min(.35, .9 / Math.max(.1, p.distanceTo(m)))); jump(p, m); if (small.matches) toggleRooms(false);
}
const want = V3(), Y = V3(0, 1, 0); let lastPace = 4;
function fly(dt) {
  const k = c => +keys.has(c), f = k('KeyW') + k('ArrowUp') - k('KeyS') - k('ArrowDown') - stick.y, s = k('KeyD') + k('ArrowRight') - k('KeyA') - k('ArrowLeft') + stick.x, u = k('KeyE') + k('Space') - k('KeyQ') + stick.up;
  const away = box.distanceToPoint(cam.position), pace = lastPace = (indoors ? 4 : clamp(away * .6, 26, 420)) * gear * (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 4 : 1);
  cam.rotation.set(pitch, yaw, 0); want.set(clamp(s, -1, 1), 0, -clamp(f, -1, 1)).applyEuler(cam.rotation).addScaledVector(Y, clamp(u, -1, 1)); if (want.length() > 1) want.normalize();
  vel.lerp(want.multiplyScalar(pace), 1 - Math.exp(-dt * 9)); if (vel.length() < .002) vel.set(0, 0, 0); else moved = performance.now();
  cam.position.addScaledVector(vel, dt); if (cam.position.length() > 9000) cam.position.setLength(9000);
}
const steer = (dx, dy, k = .0022) => { yaw -= dx * k; pitch = clamp(pitch - dy * k, -1.55, 1.55); moved = performance.now(); };
const typing = e => e.target.matches?.('input[type=search], textarea') || $('help').open;
addEventListener('keydown', e => {
  if (typing(e)) { if (e.code === 'Escape') { toggleRooms(false); view.focus(); } return; } if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (/^(Key[WASDQE]|Space|Arrow\w+)$/.test(e.code) && !(e.target.closest?.('button, a, input') && /^(Space|Arrow)/.test(e.code))) { keys.add(e.code); e.preventDefault(); } if (e.key === 'Shift') keys.add(e.code); if (e.repeat) return;
  ({ KeyM: () => $('measure').click(), KeyN: () => $('dims').click(), KeyR: () => { toggleRooms(); e.preventDefault(); }, KeyH: () => help(), KeyO: home, Escape: () => { if (st.measure) $('measure').click(); toggleRooms(false); } })[e.code]?.();
});
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
const locked = () => document.pointerLockElement === view, fingers = new Map();
document.addEventListener('pointerlockchange', () => document.body.classList.toggle('locked', locked()));
document.addEventListener('mousemove', e => { if (locked()) steer(clamp(e.movementX, -300, 300), clamp(e.movementY, -300, 300)); });
view.addEventListener('wheel', e => { e.preventDefault(); gear = clamp(gear * Math.exp(-Math.sign(e.deltaY) * .16), .05, 12); note(`Speed ×${gear < 1 ? gear.toFixed(2) : gear.toFixed(1)}`); }, { passive: false });
view.addEventListener('pointerdown', e => {
  view.focus({ preventScroll: true }); if (locked()) return void (st.measure && mark(W / 2, H / 2)); view.setPointerCapture(e.pointerId);
  fingers.set(e.pointerId, { x: e.offsetX, y: e.offsetY, far: 0 }); if (fingers.size > 1) for (const f of fingers.values()) f.far = 99;
});
view.addEventListener('pointermove', e => {
  const f = fingers.get(e.pointerId); if (!f) return; const dx = e.offsetX - f.x, dy = e.offsetY - f.y, other = [...fingers.values()].find(q => q !== f), gap = other && Math.hypot(f.x - other.x, f.y - other.y); f.x = e.offsetX; f.y = e.offsetY; f.far += Math.abs(dx) + Math.abs(dy);
  if (!other) return void steer(dx, dy, e.pointerType === 'touch' ? .0042 : .0034);
  // two fingers: pinch to move in and out, drag to slide
  const k = clamp(lastPace, .5, 200) * .012, pull = Math.hypot(f.x - other.x, f.y - other.y) - gap; tmp.set(-dx * k / 2, dy * k / 2, -pull * k * 1.6).applyEuler(cam.rotation); cam.position.add(tmp); moved = performance.now();
});
for (const t of ['pointerup', 'pointercancel']) view.addEventListener(t, e => {
  const f = fingers.get(e.pointerId); fingers.delete(e.pointerId); if (!f) return;
  if (t === 'pointerup' && f.far < (e.pointerType === 'touch' ? 12 : 6)) { if (st.measure) mark(f.x, f.y); else if (e.pointerType === 'mouse') { try { view.requestPointerLock()?.catch?.(() => {}); } catch { /* dragging still works */ } } }
});
{ // the stick, bottom left on touch screens
  const pad = $('pad'), knob = pad.firstElementChild; let held = null;
  const push = e => { const b = pad.getBoundingClientRect(), m = b.width / 2 - 14; let x = (e.clientX - b.left - b.width / 2) / m, y = (e.clientY - b.top - b.height / 2) / m; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } knob.style.translate = `${x * m}px ${y * m}px`; const c = Math.min(1, l); stick.x = Math.abs(x) < .08 ? 0 : x * c; stick.y = Math.abs(y) < .08 ? 0 : y * c; };
  pad.onpointerdown = e => { held = e.pointerId; pad.setPointerCapture(held); push(e); e.preventDefault(); }; pad.onpointermove = e => { if (e.pointerId === held) push(e); };
  pad.onpointerup = pad.onpointercancel = pad.onlostpointercapture = () => { held = null; stick.x = stick.y = 0; knob.style.translate = ''; };
}
for (const b of document.querySelectorAll('[data-lift]')) { b.onpointerdown = e => { b.setPointerCapture(e.pointerId); stick.up = +b.dataset.lift; }; b.oncontextmenu = e => e.preventDefault(); b.onpointerup = b.onpointerleave = b.onpointercancel = () => { stick.up = 0; }; }

// ---- light: indoors only the lamps of the room or corridor you are in
let flood = false; 
// a big hall comes before the corridors round it; the main corridor runs under the garden's ridge and the cargo hold's road
const inHall = p => { const inside = Object.values(halls).filter(h => h.node && h.lights.length && (h.whole ?? h.box).clone().expandByVector(V3(.5, .2, .5)).containsPoint(p)), under = { interior_garden: 8.9, interior_cargo: 1.7, interior_fab: 1.7, interior_vehicle: 6.9 }; return inside.find(h => h.file.startsWith('interior_') && !(p.y < 3 && Math.abs(p.x) < under[h.file])) ?? inside[0]; };
function light() {
  const p = cam.position; here = roomAt(p); zone = here ? null : spaceAt(p) ?? (open() ? picked : null); const spots = []; let hall = null;
  const lampsOf = r => { if (r.lamps) for (const l of r.lamps) spots.push([V3(...l), 9, 11, WARM]); if (!r.at) return; const t = ship.templates[r.model], q = new T.Quaternion().setFromAxisAngle(Y, r.yaw), o = V3(...r.at); for (const l of t.lamps) spots.push([V3(...l.at).applyQuaternion(q).add(o), l.strength * 5.6, l.range * 1.25, l.colour]); };
  if (here?.at || here?.lamps) lampsOf(here);
  else if (!open() && !roomAt(p)) { hall = inHall(p); if (!hall) for (const r of ship.rooms) if (r.win && present(r.id) && r.mid.distanceTo(p) - r.reach < 45) lampsOf(r); }      // outside, the lamps burn in the rooms whose windows are nearest
  if (!here || hall) { hall = inHall(p); if (hall) for (const [x, y, z, k = 9, far = 15, c = WARM] of hall.lights) spots.push([V3(x, y, z), k, far, c]); }
  indoors = !!(here || hall); flood = open(); bloom.strength = indoors ? .07 : .2;      // the glow of the lamps would lie over a room like fog
  const work = flood && !(indoors && st.cut === 'none');
  spots.sort((a, b) => a[0].distanceToSquared(p) - b[0].distanceToSquared(p));
  lamps.forEach((l, i) => { const s = !work && spots[i]; l.intensity = s ? s[1] : 0; if (s) { l.position.copy(s[0]); l.distance = s[2]; l.color.setRGB(...s[3], T.LinearSRGBColorSpace); l.updateMatrixWorld(); } });
  burn(); sun.intensity = work ? 1.1 : indoors ? 0 : 4; fill.intensity = work ? .5 : indoors ? 0 : .7; aft.intensity = work || indoors ? 0 : 1.4; sky.intensity = work ? 4 : indoors ? 1.5 : 1.1;
}

// ---- overlay: dimensions, measurements and room names, drawn like a drawing's dimension lines
const marks = []; let half = null, noteText = '', noteTill = 0; const note = t => { noteText = t; noteTill = performance.now() + 1400; stir(1500); };
const toView = p => p.clone().applyMatrix4(cam.matrixWorldInverse), toScreen = v => { const q = v.clone().applyMatrix4(cam.projectionMatrix); return [(q.x + 1) * W / 2, (1 - q.y) * H / 2]; };
function line(a, b, text, c = '#fff') {
  let p = toView(a), q = toView(b); const n = -.06; if (p.z > n && q.z > n) return; if (p.z > n) p.lerp(q, (p.z - n) / (p.z - q.z)); else if (q.z > n) q.lerp(p, (q.z - n) / (q.z - p.z));
  const [x, y] = toScreen(p), [u, v] = toScreen(q), L = Math.hypot(u - x, v - y); if (L < 2) return; const i = (u - x) / L, j = (v - y) / L;
  pen.lineWidth = 3.5; pen.strokeStyle = '#04060ab0'; for (let k = 0; k < 2; k++) { pen.beginPath(); pen.moveTo(x, y); pen.lineTo(u, v); for (const [e, f] of [[x, y], [u, v]]) { pen.moveTo(e - j * 6 - i * 3, f + i * 6 - j * 3); pen.lineTo(e + j * 6 + i * 3, f - i * 6 + j * 3); } pen.stroke(); pen.lineWidth = 1.4; pen.strokeStyle = c; }
  // the label sits on the part of the line that is on screen
  let t0 = 0, t1 = 1; for (const [o, d, m] of [[x, u - x, W], [y, v - y, H]]) if (Math.abs(d) > 1e-6) { const s = [(24 - o) / d, (m - 24 - o) / d].sort((a, b) => a - b); t0 = Math.max(t0, s[0]); t1 = Math.min(t1, s[1]); } else if (o < 0 || o > m) return;
  if (t1 <= t0) return;
  // and clear of the panels
  let t = (t0 + t1) / 2; for (let k = 0; k < 13; k++) { const c = (t0 + t1) / 2 + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * (t1 - t0) / 13, a0 = x + (u - x) * c, b0 = y + (v - y) * c; if (!covers.some(r => a0 > r[0] - 45 && a0 < r[1] + 45 && b0 > r[2] - 14 && b0 < r[3] + 14)) { t = c; break; } }
  tag(x + (u - x) * t, y + (v - y) * t, text);
}
function tag(x, y, text, fg = '#25303b', bg = '#fff') { pen.font = "13px 'B612 Mono', monospace"; const w = pen.measureText(text).width + 12; pen.fillStyle = bg; pen.fillRect(x - w / 2, y - 10, w, 20); pen.fillStyle = fg; pen.textAlign = 'center'; pen.textBaseline = 'middle'; pen.fillText(text, x, y + 1); }
let covers = []; const measureCovers = () => { const o = view.getBoundingClientRect(); covers = ['.tools', '.block', '.rooms'].map(q => document.querySelector(q)).filter(e => e.offsetParent !== null || e.getClientRects().length).map(e => e.getBoundingClientRect()).map(b => [b.left - o.left, b.right - o.left, b.top - o.top, b.bottom - o.top]); };
const m2 = n => `${n.toFixed(2)} m`;
function overlay() {
  pen.clearRect(0, 0, W, H);
  if (st.dims) {
    if (here) {
      const f = here.fp.map(p => V3(...p).lerp(here.mid, .02).setY(here.y + .04)), n = f.length, real = i => V3(...here.fp[i]).distanceTo(V3(...here.fp[(i + 1) % n]));
      if (n === 4) { line(f[0], f[1], m2(here.w)); line(f[2], f[3], m2(here.w)); line(f[1], f[2], m2(here.d)); line(f[3], f[0], m2(here.d)); } else f.forEach((p, i) => line(p, f[(i + 1) % n], m2(real(i))));
      for (const i of [1, 3]) if (f[i]) line(f[i], f[i].clone().setY(here.y + here.h), m2(here.h));
    } else if (!indoors) { const a = box.min, b = box.max, x = b.x + 14, y = a.y; line(V3(x, y, a.z), V3(x, y, b.z), m2(b.z - a.z)); line(V3(a.x, y, a.z - 14), V3(b.x, y, a.z - 14), m2(b.x - a.x)); line(V3(x, y, a.z - 14), V3(x, b.y, a.z - 14), m2(b.y - y)); }
  }
  if (st.cut === 'deck') { // names of the rooms that are big enough on screen
    const d = DECKS[st.at.deck], used = []; pen.font = '12px B612, sans-serif'; pen.textAlign = 'center'; pen.textBaseline = 'middle';
    for (const r of ship.rooms) if (r.deck === d) { const v = toView(r.mid.clone().setY(r.y + .1)); if (v.z > -1) continue; const [x, y] = toScreen(v), px = r.reach * 2 * H / (-v.z * 2 * Math.tan(cam.fov * Math.PI / 360)); if (px < 44 || x < 0 || x > W || y < 0 || y > H) continue; const w = pen.measureText(r.type).width / 2 + 5; if (used.some(u => Math.abs(u[0] - x) < u[2] + w && Math.abs(u[1] - y) < 18)) continue; used.push([x, y, w]); pen.fillStyle = '#ffffffe6'; pen.fillRect(x - w, y - 9, w * 2, 18); pen.fillStyle = '#25303b'; pen.fillText(r.type, x, y + 1); }
  }
  if (open()) { // names of the big spaces, nearest first
    const y = floorOf(DECKS[st.at.deck]), used = []; pen.font = '12px B612, sans-serif'; pen.textAlign = 'center'; pen.textBaseline = 'middle';
    for (const [q, m] of ship.spaces.filter(q => st.cut !== 'deck' || q.y <= y && q.top > y).map(q => [q, q.mid.clone().setY(st.cut === 'deck' ? y : (q.y + q.top) / 2)]).filter(([, m]) => cuts.every(p => p.distanceToPoint(m) > -.6)).sort((a, b) => a[1].distanceToSquared(cam.position) - b[1].distanceToSquared(cam.position))) {
      const v = toView(m); if (v.z > -1) continue; const [x, u] = toScreen(v), w = pen.measureText(q.name).width / 2 + 5; if (x < 0 || x > W || u < 0 || u > H || used.some(k => Math.abs(k[0] - x) < k[2] + w && Math.abs(k[1] - u) < 20)) continue;
      used.push([x, u, w]); pen.fillStyle = q.built ? '#cdeed6' : '#f7dcae'; pen.fillRect(x - w, u - 9, w * 2, 18); pen.fillStyle = '#25303b'; pen.fillText(q.name, x, u + 1);
    }
  }
  for (const [a, b] of marks) line(a, b, m2(a.distanceTo(b)), '#ff8a70');
  if (half) { const v = toView(half); if (v.z < -.05) { const [x, y] = toScreen(v); pen.strokeStyle = '#ff8a70'; pen.lineWidth = 2; pen.strokeRect(x - 5, y - 5, 10, 10); } }
  if (performance.now() < noteTill) tag(W / 2, H * .72, noteText);
}
const ray = new T.Raycaster(); ray.near = .05;
function mark(x, y) {
  ray.setFromCamera(new T.Vector2(x / W * 2 - 1, 1 - y / H * 2), cam); const seen = o => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
  const things = [...Object.values(halls).map(h => h.node), ...standing.values(), plan, st.hull === 'solid' ? hull : null].filter(Boolean);
  S.updateMatrixWorld(); const hit = ray.intersectObjects(things, true).find(h => seen(h.object) && cuts.every(p => p.distanceToPoint(h.point) >= 0)); if (!hit) return note('Nothing there to measure');
  // snap to a corner of the surface if one is within 14 pixels
  const p = hit.point.clone(); let best = 14; const place = hit.batchId === undefined ? hit.object.matrixWorld : hit.object.getMatrixAt(hit.batchId, new T.Matrix4()); if (hit.face) for (const i of [hit.face.a, hit.face.b, hit.face.c]) { const v = V3().fromBufferAttribute(hit.object.geometry.attributes.position, i).applyMatrix4(place), s = toScreen(toView(v)), d = Math.hypot(s[0] - x, s[1] - y); if (d < best) { best = d; p.copy(v); } }
  if (!half) { half = p; note(touch ? 'Now tap the second point' : 'Now click the second point'); return; } marks.push([half, p]); const d = p.clone().sub(half); half = null; $('clear').hidden = false;
  note(`${m2(d.length())}   across ${Math.abs(d.x).toFixed(2)}   up ${Math.abs(d.y).toFixed(2)}   along ${Math.abs(d.z).toFixed(2)}`); noteTill += 5000; stir(6500);
}

// ---- steel and services as straight lengths, from the drawings
const LAYERS = { S: ['Structure', '#d2553c'], M: ['Air', '#5fa8e0'], P: ['Water', '#2fa37c'], F: ['Fire', '#e02f55'], E: ['Power', '#e8a628'], T: ['Data', '#a778e0'], C: ['Controls', '#7fc9c4'] }, layers = new Map();
async function layer(k) {
  const { sys, v } = await fetch(`layers/${k}.json`).then(r => { if (!r.ok) throw Error(r.status); return r.json(); }), g = new T.Group(), m = new T.Matrix4(), x = V3(), y = V3(), z = V3(), a = V3(), b = V3(), mat = new T.MeshLambertMaterial({ color: LAYERS[k][1], emissive: LAYERS[k][1], emissiveIntensity: .25 });
  // a second, pale drawing goes through walls and ceilings, but only near the camera and on its deck
  const thru = new T.MeshLambertMaterial({ color: LAYERS[k][1], emissive: LAYERS[k][1], emissiveIntensity: .45, transparent: true, depthTest: false, depthWrite: false });
  thru.onBeforeCompile = q => { q.fragmentShader = q.fragmentShader.replace('#include <dithering_fragment>', '#include <dithering_fragment>\nfloat near_ = length(vViewPosition); float up_ = -(transpose(mat3(viewMatrix)) * vViewPosition).y; if (near_ > 16. || up_ < -1.9 || up_ > 2.4) discard; gl_FragColor.a = .55 * smoothstep(16., 7., near_);'); };
  for (const round of [true, false]) {
    const at = []; for (let i = 0; i < v.length; i += 11) if ((v[i + 7] === 0) === round) at.push(i); if (!at.length) continue;
    const mesh = new T.InstancedMesh(round ? new T.CylinderGeometry(.5, .5, 1, 8, 1, true).rotateX(Math.PI / 2) : new T.BoxGeometry(1, 1, 1), mat, at.length);
    at.forEach((i, n) => {
      const q = v.slice(i, i + 10).map(e => e / 1000); a.set(q[0], q[2], -q[1]); b.set(q[3], q[5], -q[4]); z.subVectors(b, a); const far = Math.max(z.length(), .001); z.divideScalar(far);
      if (q[8] || q[9]) y.set(q[8], 0, -q[9]); else y.set(0, 1, 0); if (Math.abs(y.dot(z)) > .99) y.set(1, 0, 0); x.crossVectors(y, z).normalize(); y.crossVectors(z, x);
      m.makeBasis(x.multiplyScalar(q[6]), y.multiplyScalar(q[7] || q[6]), z.multiplyScalar(far)).setPosition(a.add(b).multiplyScalar(.5)); mesh.setMatrixAt(n, m);
    });
    mesh.frustumCulled = false; const near = new T.InstancedMesh(mesh.geometry, thru, at.length); near.instanceMatrix = mesh.instanceMatrix; near.frustumCulled = false; near.renderOrder = 5; g.add(mesh, near);
  }
  g.userData.sys = sys; return g;
}
async function showLayer(k, on) {
  $('layers').querySelector(`[value=${k}]`)?.setAttribute('aria-pressed', on); stir(); if (!on) return void (layers.has(k) && (layers.get(k).visible = false));
  if (!open()) { st.hull = 'ghost'; press('hull', 'ghost'); applyCut(); }      // behind a solid hull there would be nothing to see
  if (!layers.has(k)) try { const g = await layer(k); if (layers.has(k)) return; g.updateMatrixWorld(true); layers.set(k, g); S.add(g); } catch { note(`${LAYERS[k][0]} did not load`); return void $('layers').querySelector(`[value=${k}]`)?.setAttribute('aria-pressed', false); }
  layers.get(k).visible = $('layers').querySelector(`[value=${k}]`).getAttribute('aria-pressed') === 'true'; stir();
}
fetch('layers/index.json').then(r => r.json()).then(q => { for (const k of Object.keys(LAYERS).filter(k => q[k])) { const b = document.createElement('button'), i = document.createElement('i'); b.value = k; b.setAttribute('aria-pressed', false); i.style.setProperty('--c', LAYERS[k][1]); b.append(i, LAYERS[k][0]); $('layers').append(b); } $('layerset').hidden = !$('layers').children.length; }).catch(() => {});
$('layers').onclick = e => { const b = e.target.closest('button'); if (b) showLayer(b.value, b.getAttribute('aria-pressed') !== 'true'); };

// ---- controls
const press = (id, v) => { for (const b of $(id).children) b.setAttribute('aria-pressed', b.value === v); };
$('hull').onclick = e => { const v = e.target.value; if (!v) return; st.hull = v; press('hull', v); applyCut(); };
$('cut').onclick = e => { if (e.target.value) setCut(e.target.value); };
$('cutat').oninput = e => { const was = floorOf(DECKS[st.at.deck]); st.at[st.cut] = +e.target.value; applyCut(); if (st.cut === 'deck') { cam.position.y += floorOf(DECKS[st.at.deck]) - was; moved = performance.now(); } };
$('dims').onclick = () => { st.dims = !st.dims; $('dims').setAttribute('aria-pressed', st.dims); };
$('measure').onclick = () => { st.measure = !st.measure; half = null; $('measure').setAttribute('aria-pressed', st.measure); document.body.classList.toggle('measuring', st.measure); if (st.measure) showTools(false); if (st.measure) note(touch ? 'Tap the first point' : 'Click the first point'); };
$('clear').onclick = () => { marks.length = 0; half = null; $('clear').hidden = true; };
const help = () => { document.exitPointerLock?.(); keys.clear(); if (!$('help').open) $('help').showModal(); };
$('helpb').onclick = help; $('go').onclick = () => { $('help').close(); view.focus(); };
$('help').addEventListener('close', () => { try { localStorage.setItem('perihelion-help', '1'); } catch { /* private window */ } });
$('copy').onclick = async () => { const u = address(); history.replaceState(null, '', u); try { await navigator.clipboard.writeText(location.href); note('Link copied'); } catch { note('The link is in the address bar'); } };

const rows = [];
for (const d of DECKS) { const li = document.createElement('li'), h = document.createElement('h2'); h.textContent = `Deck ${d}${ship.decks[d] ? `, ${ship.decks[d]}` : ''}`; li.append(h); for (const r of ship.rooms) if (r.deck === d) { const b = document.createElement('button'); for (const t of [r.id, r.type, `${r.w.toFixed(1)} × ${r.d.toFixed(1)} m`]) { const s = document.createElement('span'); s.textContent = t; b.append(s); } b.firstChild.className = 'mono'; b.onclick = () => enter(r); li.append(b); rows.push([b, li, `${r.id} ${r.type} deck ${d} ${r.area} ${r.side}`.toLowerCase()]); } $('rows').append(li); }
if (ship.spaces.length) { const li = document.createElement('li'), h = document.createElement('h2'); h.textContent = 'Big spaces'; li.append(h); for (const q of ship.spaces) { const b = document.createElement('button'); for (const t of [q.id, q.name, q.built ? 'built' : 'planned']) { const s = document.createElement('span'); s.textContent = t; b.append(s); } b.firstChild.className = 'mono'; b.onclick = () => visit(q); li.append(b); rows.push([b, li, `${q.id} ${q.name} ${q.kind} ${q.use} ${q.built ? 'built' : 'planned'} big space`.toLowerCase()]); } $('rows').prepend(li); }
$('find').oninput = e => { const w = e.target.value.toLowerCase().split(/\s+/).filter(Boolean), some = new Set(); for (const [b, li, t] of rows) { b.hidden = !w.every(q => t.includes(q)); if (!b.hidden) some.add(li); } for (const li of $('rows').children) li.hidden = !some.has(li); };
function toggleRooms(on = $('rooms').hidden) { if ($('rooms').hidden !== on) return; $('rooms').hidden = !on; $('list').setAttribute('aria-pressed', on); if (on) { document.exitPointerLock?.(); keys.clear(); if (!touch) $('find').focus(); } }
$('list').onclick = () => toggleRooms(); $('shut').onclick = () => toggleRooms(false);

// ---- phones: a row of buttons at the bottom; the view tools and the title block open on demand
const GEARS = [1, 3, .3]; let gearAt = 0;
const showTools = on => { document.body.classList.toggle('tools-open', on); $('dview').setAttribute('aria-expanded', on); };
$('dview').onclick = () => { toggleRooms(false); showTools(!document.body.classList.contains('tools-open')); }; $('drooms').onclick = () => { showTools(false); toggleRooms(); }; $('dhome').onclick = () => { showTools(false); toggleRooms(false); home(); }; $('dhelp').onclick = help;
$('dspeed').onclick = () => { gear = GEARS[gearAt = (gearAt + 1) % GEARS.length]; $('dspeed').textContent = `Speed ×${gear}`; };
$('title').onclick = () => { if (small.matches) document.body.classList.toggle('block-open'); }; view.addEventListener('pointerdown', () => { showTools(false); document.body.classList.remove('block-open'); });
view.addEventListener('webglcontextlost', e => { e.preventDefault(); R.setAnimationLoop(null); status('The phone took back its graphics memory. Tap here to reload.'); $('load').onclick = () => { history.replaceState(null, '', address()); location.reload(); }; });

// ---- readout
let sheets = []; fetch('cad/sheets.json').then(r => r.json()).then(s => { sheets = s.sets.flatMap(d => d.sheets); }, () => {});
let shown = null; const built = new Date(ship.date).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
function readout() {
  const p = cam.position, n1 = v => (Math.round(v * 10) / 10 + 0).toFixed(1); $('px').textContent = n1(p.x); $('py').textContent = n1(p.y); $('pz').textContent = n1(-p.z);
  const deck = st.cut === 'deck' ? DECKS[st.at.deck] : here?.deck ?? (indoors ? DECKS.find(d => p.y > floorOf(d) - .3 && p.y < floorOf(d) + 3.7) : null), key = `${here?.id}|${zone?.id}|${deck}|${sheets.length}`; if (key === shown) return; shown = key;
  if (here) { $('where').textContent = `${here.type} ${here.id}`; $('what').textContent = `Deck ${here.deck}, ${here.area.toLowerCase()}. ${here.w.toFixed(2)} × ${here.d.toFixed(2)} × ${here.h.toFixed(2)} m${here.win && here.type !== 'Bridge' ? `, ${here.win} window${here.win > 1 ? 's' : ''}` : ''}.`; }
  else if (zone && st.cut !== 'deck') { $('where').textContent = zone.name; $('what').textContent = `${zone.built ? 'Built' : 'Planned, not modelled yet'}. ${zone.size}. ${zone.use}`; }
  else if (deck) { const n = ship.rooms.filter(r => r.deck === deck); $('where').textContent = `Deck ${deck}${ship.decks[deck] ? `, ${ship.decks[deck]}` : ''}`; $('what').textContent = `${n.length} room${n.length > 1 ? 's' : ''}. Floor at ${floorOf(deck)} m.`; }
  else { $('where').textContent = 'ISV Perihelion'; $('what').textContent = `${ship.rooms.length} rooms. Model as of ${built} (${ship.commit}).`; }
  const s = here && sheets.find(q => q.title === here.type) || deck && sheets.find(q => /^A-1/.test(q.no) && q.views.some(v => v.z === floorOf(deck))); $('sheet').textContent = s ? `Drawing ${s.no}` : 'All drawings'; $('sheet').href = `drawings.html${s ? `#${s.no}` : ''}`;
}
function address() { const p = cam.position, n = v => +v.toFixed(2), q = [`at=${[p.x, p.y, p.z, yaw, pitch].map(n)}`]; if (st.hull !== 'solid') q.push(`hull=${st.hull}`); if (st.cut !== 'none') q.push(`cut=${st.cut},${st.cut === 'deck' ? DECKS[st.at.deck] : st.at[st.cut]}`); return `#${q.join('&')}`; }
function arrive() {
  const q = new URLSearchParams(location.hash.slice(1)), at = q.get('at')?.split(',').map(Number), [c, v] = (q.get('cut') ?? (q.has('deck') ? `deck,${q.get('deck')}` : '')).split(',');
  st.hull = ['ghost', 'off'].includes(q.get('hull')) ? q.get('hull') : 'solid'; press('hull', st.hull);      // what the address does not name is back to normal
  if (['deck', 'long', 'cross'].includes(c) && Number.isFinite(+v)) { if (c === 'deck') { const i = DECKS.indexOf(+v); if (i >= 0) st.at.deck = i; } else st.at[c] = +v; setCut(c, !at); } else setCut('none', false);
  if (at?.length === 5 && at.every(Number.isFinite)) { cam.position.set(at[0], at[1], at[2]); [, , , yaw, pitch] = at; } else if (byId.has(q.get('room'))) enter(byId.get(q.get('room'))); else if (!c) home();
  return location.hash.length > 1;
}
addEventListener('hashchange', arrive);

// ---- every frame
const linked = arrive(); let seen = false; try { seen = !!localStorage.getItem('perihelion-help'); } catch { /* private window */ } if (!linked && !seen) help();
for (const t of ['pointerdown', 'pointerup', 'click', 'keydown', 'keyup', 'wheel', 'input']) addEventListener(t, () => stir(), { capture: true, passive: true });
document.fonts?.ready.then(() => stir()); S.updateMatrixWorld(true);
let then = performance.now(), tick = 0, slow = 0, frames = 0, drawn = 0, busyTill = 0, cost = 0; const was = new T.Matrix4(), active = [];
/** Fans, cranes and the like turn only while they are on screen and near enough to see it */
function pickMovers() {
  active.length = 0; if (still) return; sight.setFromProjectionMatrix(tmpM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), cam.coordinateSystem, cam.reversedDepth);
  for (const n of turning) if (n.visible) for (const m of n.userData.moving) if (m.ball.center.distanceTo(cam.position) < 40 + m.ball.radius * 30 && sight.intersectsSphere(m.ball)) active.push(m);
}
function frame(now) {
  const raw = (now - then) / 1e3, dt = Math.min(.05, raw); then = now; fly(dt); cam.updateMatrixWorld(true);
  if (!was.equals(cam.matrixWorld)) { was.copy(cam.matrixWorld); stir(); }
  if (now > tick) { tick = now + 200; stream(); light(); readout(); pickMovers(); if (st.dims || marks.length) measureCovers(); }
  for (const d of doors) { const near = (d.held || cam.position.distanceToSquared(d.at) < (d.room ? 10 : 16)) && (!d.room || present(d.room)), o = clamp(d.open + (near ? 2.4 : -1.6) * dt, 0, 1); if (o !== d.open) { d.open = o; d.o.position.copy(d.shut).add(tmp.set(d.slide * o * o * (3 - 2 * o), 0, 0).applyQuaternion(d.o.quaternion)); sync(d.o); stir(); } }
  const stirred = now < awake, work = loading + fetching + preparing > 0;
  if (!warmed && !work && !stirred && hull && now > busyTill + 1000 && now - moved > 1500) warm();
  if (now - drawn < raw * 1500) cost = raw * 1e3;      // how long a picture takes here
  if (work && cost > 40 && now - moved > 400 && now - drawn < Math.min(2500, cost * 3)) return;      // a slow computer that shows a still view gives its time to loading
  if (!stirred && !(active.length && now - drawn > 30)) { slow = frames = 0; return; }      // machines alone turn at 30 pictures a second
  for (const m of active) { if (m.from) m.o.position.copy(m.from).addScaledVector(m.axis, m.reach * Math.sin(now / 1e3 * m.rate)); else m.o.quaternion.copy(m.rest).multiply(q0.setFromAxisAngle(m.axis, m.swing ? m.reach * Math.sin(now / 1e3 * m.rate) : now / 1e3 * m.rate % 6.28318531)); sync(m.o); }
  drawn = now; mirror?.draw(R, S, cam, inPool()); E.render(); overlay();
  // drop picture quality step by step if this computer cannot keep up; pauses while models load do not count
  if (work) busyTill = now + 1000;
  if (!document.hidden && stirred && raw < 1 && now > busyTill) { slow += raw; if (++frames === 45) { if (slow / 45 > .026) { if (quality > .8) { quality = .75; size(); } else if (bloom.enabled) bloom.enabled = false; else if (quality > .6) { quality = .55; size(); } } frames = slow = 0; } }
}
const q0 = new T.Quaternion(); R.setAnimationLoop(frame);
window.perihelion = { panes, present, get hull() { return hull; }, cam, st, standing, halls, kinds, ship, R, busy: () => loading + fetching + preparing + Object.values(halls).filter(h => h.busy).length, get here() { return here; }, get marks() { return marks; }, get zone() { return zone; } };   // for the console and check.mjs
// something to look at quickly, then the full hull
setHull('perihelion_lod2').then(() => touch ? void (wantFull = true) : setHull('perihelion_lod0')).catch(e => { console.error(e); status('The hull did not load. Reload the page to try again.'); });
