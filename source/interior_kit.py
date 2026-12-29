"""Shared by the interior models: colours, materials, text, mesh building and export."""
from kit import *
FLOOR, SCREEN, PAINT, FIELD, SOLAR, FOIL, SKIN, CLOTH, GROW, WATER, EMBER, FLAME, SCREEN2 = 12, 13, 14, 15, 20, 21, 22, 23, 24, 25, 26, 27, 28
SCALE.update({HULL: 8., MECH: 10., WIN: 64., FLOOR: 8.})
YEL = (.80, .50, .05); WHT = (.85, .86, .84); BLK = (.03, .03, .035); STEEL = (.40, .42, .45); BLUE = (.10, .22, .36); WARM = (.80, .77, .70)
def quad(s, x0, y0, x1, y1, z, mat, c): s.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, c)
import random
def text(s, txt, size, o, right, up, mat=PAINT, c=WHT, res=3):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = size; cu.align_x = cu.align_y = 'CENTER'; cu.resolution_u = res; ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob)
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); o, r, u = V(o), V(right), V(up)
    for p in me.polygons: s.face([o+r*me.vertices[i].co.x+u*me.vertices[i].co.y for i in p.vertices], mat, c)
    bpy.data.objects.remove(ob)
DEPTH_ = .035
def _upright(s, o, right, up):
    """world placement that never mirrors, so writing on mirrored furniture still reads left to right"""
    old = s.M; q = lambda d: (old.to_3x3() @ V(d)).normalized()*(-1 if d is right and s.flip else 1); o, r, u = old @ V(o), q(right), q(up); s.mat(M()); return old, o, r, u, r.cross(u)
def screen(s, name, o, right, up, w, h):
    """bare glowing display, centre o, seen with `right` to the right and `up` up"""
    from screens import CELLS, ROWS, MORE
    old, o, r, u, n = _upright(s, o, right, up); a, b, c = CELLS[name]; two = b >= ROWS; b, h_ = (b-ROWS, MORE) if two else (b, ROWS); e = 6/512; x0, x1, y0, y1 = (a+e)/4, (a+c-e)/4, 1-(b+1-e)/h_, 1-(b+e)/h_
    s.uvs[len(s.f)] = [x0, y0, x1, y0, x1, y1, x0, y1]; s.face([o-r*w/2-u*h/2, o+r*w/2-u*h/2, o+r*w/2+u*h/2, o-r*w/2+u*h/2], SCREEN2 if two else SCREEN); s.mat(old)
LIT = (WHITE, GREEN, RED, BAY)
def keys(s, o, right, up, w, h, nx, ny, lit=.25, plate=True, cols=(GREY, STEEL, WHT)):
    """block of raised keys, some lit"""
    old, o, r, u, n = _upright(s, o, right, up); cw, ch = w/nx, h/ny; k = random.Random(f'{o.x:.2f}{o.y:.2f}{o.z:.2f}')
    if plate: obox(s, o, r, u, n, w/2+.012, h/2+.012, .006, PAINT, BLK)
    for i in range(nx):
        for j in range(ny): m = k.choice(LIT) if k.random() < lit else PAINT; obox(s, o+r*((i+.5)*cw-w/2)+u*((j+.5)*ch-h/2)+n*.004, r, u, n, cw*.40, ch*.38, .010, m, OFF if m != PAINT else cols[(i*7+j*3) % len(cols)], min(cw, ch)*.08)
    s.mat(old)
def display(s, name, o, right, up, w, h, nk=0, rim=.022, case=BLK):
    """display in a housing with a raised rim; nk = keys in a row underneath"""
    old, o, r, u, n = _upright(s, o, right, up); foot = max(.035, h*.11) if nk else 0; c = o-u*foot/2; H_ = h/2+rim+foot/2; obox(s, c, r, u, n, w/2+rim+.006, H_+.006, DEPTH_-.012, PAINT, case)
    for k in (-1, 1): obox(s, c+r*k*(w/2+rim/2), r, u, n, rim/2, H_, DEPTH_, PAINT, case, .003); obox(s, o+u*k*(h/2+rim/2), r, u, n, w/2, rim/2, DEPTH_, PAINT, case, .003)
    screen(s, name, o+n*(DEPTH_-.008), r, u, w, h)
    if nk: keys(s, o-u*(h/2+rim+foot*.45)+n*(DEPTH_-.014), r, u, min(w, nk*.045), foot*.62, nk, 1, .4, False); obox(s, o-u*(h/2+rim+foot*.45)+r*(w/2+rim/2-.004)+n*DEPTH_, r, u, n, .004, .004, .002, GREEN, OFF)
    s.mat(old)
def bell(s, p, q, r0, r1, n, mat, c, lining=BLK):
    """open cone with an inside"""
    cyl(s, p, q, r0, r1, n, mat, c, False); cyl(s, q, p, r1*.94, r0*.94, n, PAINT, lining, False); k = len(s.f)
    for i in range(k-n, k): s.f[i] = s.f[i][::-1]
    p, q = V(p), V(q); d = (q-p).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); P = lambda t, rr: q+(a*math.cos(t)+b*math.sin(t))*rr
    for i in range(n): t, u = 2*math.pi*i/n, 2*math.pi*(i+1)/n; s.face([P(t, r1*.93), P(t, r1), P(u, r1), P(u, r1*.93)], mat, c); o = p-q; s.face([P(u, r0*.6)+o, P(u, r0)+o, P(t, r0)+o, P(t, r0*.6)+o], mat, c)
def proto(name): s = Sec(name); Sec.all.pop(); return s
def img(f, data):
    i = bpy.data.images.load(f'{TEX}/{f}.png', check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i
def mk(name, tex=None, base=(1, 1, 1), rough=.5, metal=0., em=None, es_=0., vc=False, emtex=None, alpha=1., relief=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new; N = nt.nodes.new
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    def T(f, d): t = N('ShaderNodeTexImage'); t.image = img(f, d); return t.outputs[0]
    def C(): a = N('ShaderNodeVertexColor'); a.layer_name = 'Color'; return a.outputs[0]
    if tex:
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(T(tex+'_base', False), mx.inputs[6]); L(C(), mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
        q = N('ShaderNodeSeparateColor'); L(T(tex+'_orm', True), q.inputs[0]); L(q.outputs[1], b.inputs['Roughness']); L(q.outputs[2], b.inputs['Metallic']); nm = N('ShaderNodeNormalMap'); L(T(tex+'_normal', True), nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    elif vc: L(C(), b.inputs['Base Color'])
    if relief: nm = N('ShaderNodeNormalMap'); L(T(relief+'_normal', True), nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    if emtex: L(T(emtex, False), b.inputs['Emission Color'])
    if em: b.inputs['Emission Color'].default_value = (*em, 1)
    b.inputs['Emission Strength'].default_value = es_
    if alpha < 1: b.inputs['Alpha'].default_value = alpha; m.surface_render_method = 'BLENDED'
    return m
MATS = {HULL: mk('Panel', 'ipanel'), FLOOR: mk('Deck', 'ifloor'), MECH: mk('Machinery', 'mech'), WIN: mk('UpperDecks', 'windows'), PAINT: mk('Paint', rough=.6, metal=.05, vc=True), GLASS: mk('Glass', None, (.35, .5, .55), .06, 0, alpha=.14),
        BAY: mk('LightWarm', None, (0, 0, 0), 1, 0, (1, .86, .66), 6), STRIP: mk('LightCool', None, (0, 0, 0), 1, 0, (.35, .72, 1), 5), RED: mk('LightRed', None, (0, 0, 0), 1, 0, (1, .04, .02), 6), GREEN: mk('LightGreen', None, (0, 0, 0), 1, 0, (.05, 1, .25), 5), WHITE: mk('LightWhite', None, (0, 0, 0), 1, 0, (1, 1, 1), 5),
        CLOTH: mk('Fabric', rough=.95, vc=True), SKIN: mk('ShipPaint', rough=.5, metal=.02, vc=True, relief='ipanel'), SOLAR: mk('SolarCell', rough=.22, metal=.35, vc=True), FOIL: mk('GoldFoil', rough=.34, metal=.9, vc=True),
        SCREEN: mk('Screen', None, (.01, .01, .012), .25, 0, None, 2.2, emtex='screens_emissive'), SCREEN2: mk('Screen2', None, (.01, .01, .012), .25, 0, None, 2.2, emtex='screens2_emissive'), FIELD: mk('ContainmentField', None, (0, 0, 0), 1., 0, (.10, .42, 1), .55, alpha=.10),
        GROW: mk('LightGrow', None, (0, 0, 0), 1, 0, (1, .22, .62), 4.5), WATER: mk('Water', None, (.10, .42, .46), .05, 0, alpha=.45),
        EMBER: mk('LightEmber', None, (0, 0, 0), 1, 0, (1, .20, .03), 4), FLAME: mk('LightFlame', None, (0, 0, 0), 1, 0, (1, .46, .08), 5)}
def hologram(s, o, L):
    """the ship drawn in thin light rods in the air over a plotting table, bow towards +y"""
    top = [(0, 0), (.12, .10), (.22, .15), (.25, .24), (.29, .26), (.32, .165), (.40, .12), (.44, .08), (.70, .08), (.72, .14), (.83, .155), (.90, .11), (1, .10)]; bot = [(0, 0), (.08, .07), (.18, .10), (.22, .18), (.31, .185), (.35, .09), (.44, .07), (.70, .10), (.90, .09), (1, .07)]; wid = [(0, 0), (.12, .10), (.28, .20), (.40, .18), (.44, .10), (.70, .085), (.74, .14), (.86, .17), (.87, .24), (1, .24)]
    def at(q, t):
        for (a, b), (c, d) in zip(q, q[1:]):
            if t <= c: return lerp(b, d, (t-a)/(c-a))
        return q[-1][1]
    P = lambda t, x, z: V(o)+V((x*L*.62, (.5-t)*L, z*L*.62)); rod = lambda p, q, r=.0035: cyl(s, p, q, r, None, 3, STRIP, OFF, False)
    for q, f in ((top, lambda t, v: P(t, 0, v)), (bot, lambda t, v: P(t, 0, -v)), (wid, lambda t, v: P(t, v, 0)), (wid, lambda t, v: P(t, -v, 0))):
        for a, b in zip(q, q[1:]): rod(f(*a), f(*b), .005)
    for t in (.06, .12, .18, .22, .27, .32, .38, .44, .50, .57, .64, .70, .76, .83, .90, 1.):
        r = [(at(wid, t), 0), (at(wid, t)*.62, at(top, t)*.8), (0, at(top, t)), (-at(wid, t)*.62, at(top, t)*.8), (-at(wid, t), 0), (-at(wid, t)*.62, -at(bot, t)*.8), (0, -at(bot, t)), (at(wid, t)*.62, -at(bot, t)*.8)]
        for a, b in zip(r, r[1:]+r[:1]): rod(P(t, *a), P(t, *b))
    for i in range(7): a = 2*math.pi*i/6; x, z = (0, 0) if i == 6 else (.12*math.cos(a), .05*math.sin(a)); cyl(s, P(1, x, z), P(1.018, x, z), .017, .021, 8, RED, OFF)
import bmesh
def mesh(s, plain=False):
    me = bpy.data.meshes.new(s.name); me.from_pydata(s.v, [], s.f); used = sorted(set(s.m)); mp = {m: i for i, m in enumerate(used)}
    if plain: me.materials.append(bpy.data.materials.get('Collider') or mk('Collider', None, (.6, .6, .6))); return me
    for m in used: me.materials.append(MATS[m])
    uv = me.uv_layers.new(name='UVMap'); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); uvs = []; cols = []
    for p in me.polygons:
        m = s.m[p.index]; p.material_index = mp[m]; p.use_smooth = s.s[p.index]; n = p.normal; c = s.c[p.index]; k_ = SCALE.get(m, 4.)
        u = V((1, 0, 0)) if abs(n.z) > .93 else V((0, 0, 1)).cross(n).normalized(); w_ = n.cross(u)
        if p.index in s.uvs: uvs += s.uvs[p.index]
        elif m == SCREEN:                      # each screen quad shows one or more whole displays
            vs = [me.vertices[i].co for i in p.vertices]; us = [v.dot(u) for v in vs]; ws = [v.dot(w_) for v in vs]; U0, U1, W0, W1 = min(us), max(us), min(ws), max(ws); nx = min(4, max(1, round((U1-U0)/max(.5, W1-W0)))); ox, oy = R.randrange(5-nx)/4, R.randrange(4)/4
            uvs += [q for a, b in zip(us, ws) for q in (ox+(a-U0)/(U1-U0)*nx/4, oy+(b-W0)/(W1-W0)/4)]
        else:
            deck = m == WIN and abs(n.z) <= .93; uvs += [q for i in p.vertices for co in [me.vertices[i].co] for q in (co.dot(u)/k_, (co.z if deck else co.dot(w_))/k_)]
        cols += [q for _ in p.vertices for q in (*c, 1.)]
    uv.data.foreach_set('uv', uvs); ca.data.foreach_set('color', cols)
    bm = bmesh.new(); bm.from_mesh(me)       # split long faces so baked shading has somewhere to live
    big, long_ = getattr(s, 'fine', (5, 2.6) if s.name.startswith('Hangar') else (0, 0))
    if big:
        for _ in range(4):
            es = {e for f in bm.faces if f.calc_area() > big for e in f.edges if e.calc_length() > long_}
            if not es: break
            bmesh.ops.subdivide_edges(bm, edges=list(es), cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=bm.faces); drop_slivers(bm); bm.to_mesh(me); bm.free(); return me
def add(name, data, parent=None, mat=None, ex=None):
    o = bpy.data.objects.new(name, data); bpy.context.collection.objects.link(o); o.parent = parent
    if mat is not None: o.matrix_local = mat
    for k_, v in (ex or {}).items(): o[k_] = v
    return o
def bake_ao(objs, hide=(), dist=7, samples=48, low=.30):
    """multiply soft contact shading into the vertex colours of objs"""
    import numpy as np
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.world = sc.world if sc.world and sc.world.name == 'w' else bpy.data.worlds.new('w'); sc.world.light_settings.distance = dist; sc.cycles.samples = samples
    for o in hide: o.hide_render = True
    for o in objs: o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); o.data.color_attributes.active_color = o.data.color_attributes['AO']; o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    for o in objs:
        A = o.data.color_attributes['AO']; C = o.data.color_attributes['Color']; n = len(A.data); a = np.empty(n*4, 'f'); c = np.empty(n*4, 'f'); A.data.foreach_get('color', a); C.data.foreach_get('color', c); a = a.reshape(-1, 4); c = c.reshape(-1, 4)
        c[:, :3] *= low+(1-low)*np.clip(a[:, :1], 0, 1); C.data.foreach_set('color', c.ravel()); o.data.color_attributes.remove(A); o.data.color_attributes.active_color = o.data.color_attributes['Color']; o.select_set(False)
    for o in hide: o.hide_render = False
def tidy(fn):
    """mends what the exporter leaves behind: tangents of zero length (slivers in letters) and vertex colours above 1"""
    import json, struct, numpy as np
    d = bytearray(open(fn, 'rb').read()); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20+n]); base = 28+n; seen = 0
    def arr(i, k):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]
        return np.ndarray((a['count'], k), '<f4', d, base+v.get('byteOffset', 0)+a.get('byteOffset', 0), (v.get('byteStride', 4*k), 4)) if a['componentType'] == 5126 else None
    for m in j.get('meshes', []):
        for p in m['primitives']:
            q = p['attributes']; c = q.get('COLOR_0'); t = q.get('TANGENT')
            if c is not None and (v := arr(c, {'VEC3': 3, 'VEC4': 4}[j['accessors'][c]['type']])) is not None and v.max() > 1: np.clip(v, 0, 1, v); a = j['accessors'][c]; assert 'max' not in a; seen = 1
            if t is not None:
                v = arr(t, 4); i = np.flatnonzero(np.linalg.norm(v[:, :3], axis=1) < .5)
                if len(i): N = arr(q['NORMAL'], 3)[i]; e = np.where(abs(N[:, :1]) < .7, [[1., 0, 0]], [[0, 1., 0]]); u = np.cross(N, e); v[i, :3] = u/np.linalg.norm(u, axis=1, keepdims=True); v[i, 3] = 1; seen = 1
    if seen: open(fn, 'wb').write(d)
def export(fn, sel, **kw):
    bpy.ops.object.select_all(action='DESELECT')
    for o in sel: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=fn, export_format='GLB', export_yup=True, export_animations=False, export_extras=True, use_selection=True, **kw); tidy(fn); print(fn, os.path.getsize(fn)//1024, 'KB')
