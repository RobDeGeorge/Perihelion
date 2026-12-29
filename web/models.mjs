// Shrinks one ship model for the web: drops tangents (the browser derives them), snaps positions to a fine grid,
// packs normals, colours and texture coordinates, and compresses with meshopt. Node names and transforms are untouched,
// because the viewer finds doors, fans, settings and blinds by name.
// Worker: node models.mjs <src dir> <out dir> file.glb ...
import { stat, writeFile } from 'node:fs/promises';
import { gzipSync } from 'node:zlib';
import { basename, join } from 'node:path';
import { Logger, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, prune, quantize, reorder, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import sharp from 'sharp';
import { WEBP } from './webp.mjs';

const [src, out, ...files] = process.argv.slice(2);
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });

for (const file of files) {
  const doc = await io.read(join(src, file));
  doc.setLogger(new Logger(Logger.Verbosity.ERROR));
  const hull = file.startsWith('perihelion_');
  const grid = hull ? 1024 : 8192;                 // 1 mm on the hull, 0.12 mm indoors, where decals sit half a millimetre proud
  // pictures become shared .webp files next to the models; build.mjs converts them
  for (const t of doc.getRoot().listTextures()) {
    const uri = t.getURI();
    if (uri) { t.setURI(`textures/${basename(uri).replace(/\.png$/, '.webp')}`); continue; }
    t.setURI(`textures/${hull ? file.replace('.glb', '') : 'x'}_${t.getName() || doc.getRoot().listTextures().indexOf(t)}.webp`.replace(/[^\w./-]/g, '_'));
  }
  for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
    const t = p.getAttribute('TANGENT'); if (t) p.setAttribute('TANGENT', null);
    const a = p.getAttribute('POSITION').getArray(); for (let i = 0; i < a.length; i++) a[i] = Math.round(a[i] * grid) / grid;
    const uv = p.getAttribute('TEXCOORD_0')?.getArray(); if (uv) for (let i = 0; i < uv.length; i++) uv[i] = Math.round(uv[i] * 8192) / 8192;
  }
  await doc.transform(prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }), dedup({ propertyTypes: ['Accessor', 'Mesh'] }), weld(),
    quantize({ pattern: /^(NORMAL|COLOR_0)$/, quantizeNormal: 8, quantizeColor: 8 }), reorder({ encoder: MeshoptEncoder, target: 'size' }));
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  // one gzipped .glb per model, with its pictures left outside so that all models share them
  const { json, resources } = await io.writeJSON(doc, { basename: 'model' });
  const bin = resources['model.bin'];
  if (json.buffers[0].uri !== 'model.bin') throw new Error(`${file}: unexpected buffer order`);
  delete json.buffers[0].uri;
  if (hull) for (const [uri, bytes] of Object.entries(resources)) if (uri.endsWith('.webp')) await sharp(bytes).webp(WEBP(uri)).toFile(join(out, uri));
  const pad = (b, fill) => Buffer.concat([b, Buffer.alloc((4 - b.length % 4) % 4, fill)]);
  const chunk = (type, b) => { const h = Buffer.alloc(8); h.writeUInt32LE(b.length, 0); h.writeUInt32LE(type, 4); return Buffer.concat([h, b]); };
  const body = Buffer.concat([chunk(0x4e4f534a, pad(Buffer.from(JSON.stringify(json)), 32)), chunk(0x004e4942, pad(Buffer.from(bin), 0))]);
  const head = Buffer.alloc(12); head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(12 + body.length, 8);
  const packed = gzipSync(Buffer.concat([head, body]), { level: 9 });
  await writeFile(join(out, `${file}.gz`), packed);
  console.log(`${file} ${((await stat(join(src, file))).size / 1e6).toFixed(1)} -> ${(packed.length / 1e6).toFixed(2)} MB`);
}
