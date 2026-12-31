// Shrinks one ship model for the web: drops tangents (the browser derives them), snaps positions to a fine grid,
// packs normals, colours and texture coordinates, and compresses with meshopt. Node names and transforms are untouched,
// because the viewer finds doors, fans, settings and blinds by name.
// Files with rooms or corridors of several decks become one file per deck, `<name>.<deck>`; what serves all decks (stairs, lifts) stays in `<name>`.
// Their sizes go to <name>.parts.json for build.mjs.
// Worker: node models.mjs <src dir> <out dir> file.glb ...
import { writeFile } from 'node:fs/promises';
import { gzipSync } from 'node:zlib';
import { basename, join } from 'node:path';
import { Logger, NodeIO, getBounds } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { cloneDocument, dedup, prune, quantize, reorder, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import sharp from 'sharp';
import { WEBP } from './webp.mjs';

const [src, out, ...files] = process.argv.slice(2);
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });

const GRID = { hull: 2 ** 10, inside: 2 ** 13, picture: 2 ** 12, screen: 2 ** 13 };      // steps in a metre, and in the width of a picture
/** Deck of a part, from its name: Shell_12TC05_3, RoomDoor_12TC05, Deck1210, Bulkhead_PD-23-5_1 */
const deckOf = n => /^(?:Shell_|RoomDoor_|Deck|Bulkhead(?:Frame)?_PD-)(\d\d)/.exec(n.getName())?.[1] ?? '';

/** Numbers on a grid are stored as whole steps with a fixed exponent. Nothing is lost and it packs much better than plain decimals */
function steps(json, bin) {
  const step = new Map(); json.meshes.forEach(m => m.primitives.forEach(p => { for (const [k, a] of Object.entries(p.attributes)) if (k === 'POSITION' || k.startsWith('TEXCOORD')) { const v = json.accessors[a].bufferView; if (json.accessors[a].componentType === 5126) step.set(v, true); } }));
  const chunks = []; let at = 0;
  json.bufferViews.forEach((v, i) => {
    const x = v.extensions.EXT_meshopt_compression; let data = bin.subarray(x.byteOffset ?? 0, (x.byteOffset ?? 0) + x.byteLength);
    if (step.has(i) && x.mode === 'ATTRIBUTES' && (x.filter ?? 'NONE') === 'NONE') {
      const raw = new Uint8Array(x.count * x.byteStride); MeshoptDecoder.decodeGltfBuffer(raw, x.count, x.byteStride, data, x.mode); const f = new Float32Array(raw.buffer), q = new Int32Array(f.length);
      let e = 13; while (e > 0 && f.some(n => Math.abs(n * 2 ** e) > 8388607)) e--;
      if (f.every((n, k) => { const w = Math.round(n * 2 ** e); q[k] = w & 0xffffff | (-e & 255) << 24; return w / 2 ** e === n; })) { data = MeshoptEncoder.encodeVertexBufferLevel(new Uint8Array(q.buffer), x.count, x.byteStride, 3, 0); x.filter = 'EXPONENTIAL'; }
    }
    x.byteOffset = at; x.byteLength = data.length; const rest = (4 - data.length % 4) % 4; chunks.push(data, Buffer.alloc(rest)); at += data.length + rest;
  });
  json.buffers[0].byteLength = at; return Buffer.concat(chunks);
}

for (const file of files) {
  const doc = await io.read(join(src, file));
  doc.setLogger(new Logger(Logger.Verbosity.ERROR));
  const hull = file.startsWith('perihelion_');
  const grid = hull ? GRID.hull : GRID.inside;                 // 1 mm on the hull, 0.12 mm indoors, where decals sit half a millimetre proud
  // pictures become shared .webp files next to the models; build.mjs converts them
  for (const t of doc.getRoot().listTextures()) {
    const uri = t.getURI();
    if (uri) { t.setURI(`textures/${basename(uri).replace(/\.png$/, '.webp')}`); continue; }
    t.setURI(`textures/${hull ? file.replace('.glb', '') : 'x'}_${t.getName() || doc.getRoot().listTextures().indexOf(t)}.webp`.replace(/[^\w./-]/g, '_'));
  }
  for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
    const t = p.getAttribute('TANGENT'); if (t) p.setAttribute('TANGENT', null);
    const a = p.getAttribute('POSITION').getArray(); for (let i = 0; i < a.length; i++) a[i] = Math.round(a[i] * grid) / grid;
    const uv = p.getAttribute('TEXCOORD_0')?.getArray(), fine = p.getMaterial()?.getEmissiveTexture() ? GRID.screen : GRID.picture; if (uv) for (let i = 0; i < uv.length; i++) uv[i] = Math.round(uv[i] * fine) / fine;
  }
  await doc.transform(prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }), dedup({ propertyTypes: ['Accessor', 'Mesh'] }), weld(),
    quantize({ pattern: /^(NORMAL|COLOR_0)$/, quantizeNormal: 8, quantizeColor: 8 }), reorder({ encoder: MeshoptEncoder, target: 'size' }));
  // one file per deck
  const tops = d => d.getRoot().getDefaultScene()?.listChildren() ?? d.getRoot().listScenes()[0].listChildren(), pieces = d => tops(d).flatMap(n => n.listChildren()), decks = [...new Set(pieces(doc).map(deckOf))].sort();
  if (!/^(shells_|corridors_(tower|equator|reactor)\.)/.test(file) || decks.filter(Boolean).length < 2) { await save(doc, file.replace('.glb', ''), hull); continue; }
  const parts = [];
  for (const deck of decks) {
    const one = cloneDocument(doc); one.setLogger(new Logger(Logger.Verbosity.ERROR)); const away = n => { n.listChildren().forEach(away); n.dispose(); };
    for (const n of pieces(one)) if (deckOf(n) !== deck) away(n);
    await one.transform(prune({ keepLeaves: true, keepAttributes: true, keepExtras: true })); if (!one.getRoot().listMeshes().length) continue;
    const name = file.replace('.glb', '') + (deck && `.${deck}`), { min, max } = getBounds(one.getRoot().listScenes()[0]); parts.push({ deck, file: name, min, max }); await save(one, name, false);
  }
  await writeFile(join(out, file.replace('.glb', '.parts.json')), JSON.stringify(parts));
}

/** One gzipped .glb, with its pictures left outside so that all models share them */
async function save(doc, name, hull) {
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  const { json, resources } = await io.writeJSON(doc, { basename: 'model' });
  const bin = resources['model.bin'];
  if (json.buffers[0].uri !== 'model.bin') throw new Error(`${name}: unexpected buffer order`);
  delete json.buffers[0].uri; const data = steps(json, bin);
  if (hull) for (const [uri, bytes] of Object.entries(resources)) if (uri.endsWith('.webp')) await sharp(bytes).webp(WEBP(uri)).toFile(join(out, uri));
  const pad = (b, fill) => Buffer.concat([b, Buffer.alloc((4 - b.length % 4) % 4, fill)]);
  const chunk = (type, b) => { const h = Buffer.alloc(8); h.writeUInt32LE(b.length, 0); h.writeUInt32LE(type, 4); return Buffer.concat([h, b]); };
  const body = Buffer.concat([chunk(0x4e4f534a, pad(Buffer.from(JSON.stringify(json)), 32)), chunk(0x004e4942, pad(data, 0))]);
  const head = Buffer.alloc(12); head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(12 + body.length, 8);
  const packed = gzipSync(Buffer.concat([head, body]), { level: 9 });
  await writeFile(join(out, `${name}.glb.gz`), packed); console.log(`${name} ${(packed.length / 1e6).toFixed(2)} MB`);
}
