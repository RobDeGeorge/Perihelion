"""Interior models come out of Blender with their pictures inside, so ten rooms would load ten copies. This writes them again with
the pictures as shared files in <to>/textures, which Bevy loads once.   usage: python share_textures.py <from> <to>"""
import sys, os, glob, json, struct, hashlib
SRC, DST = sys.argv[1:3]; os.makedirs(f'{DST}/textures', exist_ok=True); pad = lambda b, c=b'\0': b+c*(-len(b) % 4); names = {}; role = {}; before = after = 0
for f in sorted(glob.glob(f'{SRC}/room_*.glb')+glob.glob(f'{SRC}/corridors_*.glb')+glob.glob(f'{SRC}/interior_*.glb')+glob.glob(f'{SRC}/shells_*.glb')):
    d = open(f, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20+n]); b = d[28+n:]; before += len(d); gone = set()
    for i in j.get('images', []):
        if 'bufferView' not in i: continue
        v = j['bufferViews'][i['bufferView']]; o = v.get('byteOffset', 0); p = b[o:o+v['byteLength']]; h = hashlib.sha1(p).hexdigest()[:6]; name = names.setdefault(h, f"{i['name']}_{h}.png"); open(f'{DST}/textures/{name}', 'wb').write(p); gone.add(i.pop('bufferView')); i['uri'] = 'textures/'+name; i.pop('mimeType', None)
    for m in j.get('materials', []):                                # a picture must always be read the same way: as colour or as data
        q = m.get('pbrMetallicRoughness', {})
        for k, srgb in ((q.get('baseColorTexture'), 1), (m.get('emissiveTexture'), 1), (q.get('metallicRoughnessTexture'), 0), (m.get('normalTexture'), 0), (m.get('occlusionTexture'), 0)):
            if k: u = j['images'][j['textures'][k['index']]['source']]['uri']; assert role.setdefault(u, srgb) == srgb, (f, u)
    new, at, out = [], {}, b''; parts = []; pos = 0
    for k, v in enumerate(j.get('bufferViews', [])):
        if k in gone: continue
        o = v.get('byteOffset', 0); p = pad(b[o:o+v['byteLength']]); at[k] = len(new); new.append({**v, 'byteOffset': pos}); parts.append(p); pos += len(p)
    for a in j.get('accessors', []):
        if 'bufferView' in a: a['bufferView'] = at[a['bufferView']]
        assert 'sparse' not in a
    j['bufferViews'] = new; out = b''.join(parts); j['buffers'] = [{'byteLength': len(out)}]; t = pad(json.dumps(j, separators=(',', ':')).encode(), b' '); g = struct.pack('<III', 0x46546C67, 2, 28+len(t)+len(out))+struct.pack('<II', len(t), 0x4E4F534A)+t+struct.pack('<II', len(out), 0x004E4942)+out; open(f'{DST}/{os.path.basename(f)}', 'wb').write(g); after += len(g)
keep = {u.split('/')[1] for u in role} | set(names.values()); print('pictures', len(keep), f'{sum(os.path.getsize(f"{DST}/textures/{k}") for k in keep)/1e6:.0f} MB; models {before/1e6:.0f} MB, now {after/1e6:.0f} MB', 'not used any more', sorted(set(os.listdir(f'{DST}/textures'))-keep))
