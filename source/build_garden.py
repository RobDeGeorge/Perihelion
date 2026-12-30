"""The garden: a valley 94 x 60 x 28 m across the ship on deck 23. Park and pond to starboard, food to port, the main corridor under the ridge between them. Same origin and axes as the shell.
Writes interior_garden.glb, interior_garden_collider.glb and hall_garden.json.   usage: python build_garden.py <texdir> <outdir> 0 [render_dir [views [quick]]]   (needs garden_textures.py run first)"""
from hall_kit import *
import json, halls, cabin
H = halls.GARDEN; X, YA, YB, C, WX, TY, MX = H['hx'], H['y0'], H['y1'], H['z1'], H['way_x'], H['tunnel_y'], H['mouth']; R.seed(12); RIDGE = 3.6
CREAM = (.58, .52, .41); ORANGE = (.82, .30, .05); WOOD = (.40, .23, .11); PLANK = (.50, .33, .18); STONE = (.42, .40, .36); BRICK = (.45, .17, .10); NAVY = (.05, .09, .16)
GRASS, SOIL, BARK, SKYW, SKYR = 42, 43, 44, 45, 46; SCALE.update({GRASS: 4., SOIL: 3., BARK: 2.})
MATS[GRASS] = mk('Grass', 'grass'); MATS[SOIL] = mk('Soil', 'soil'); MATS[BARK] = mk('Bark', 'bark'); MATS[SKYW] = mk('SkyWall', None, (0, 0, 0), 1, 0, None, 1.15, emtex='skywall_emissive'); MATS[SKYR] = mk('SkyRoof', None, (0, 0, 0), 1, 0, None, 1.15, emtex='skyroof_emissive')
def leafmat():
    m = bpy.data.materials.new('Leaves'); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N, L = nt.nodes.new, nt.links.new
    t = N('ShaderNodeTexImage'); t.image = img('leaves_cut', False); a = N('ShaderNodeVertexColor'); a.layer_name = 'Color'; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(t.outputs[0], mx.inputs[6]); L(a.outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
    r = N('ShaderNodeMath'); r.operation = 'ROUND'; L(t.outputs[1], r.inputs[0]); L(r.outputs[0], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .85; return m
LEAFM = leafmat()
sh, gr, pk, cr, lf = [Sec('Garden_'+n) for n in ('Shell', 'Ground', 'Park', 'Crops', 'Ridge')]; ITEMS = []; SOCK = []; GT = {}
def sm(a, b, x): t = max(0., min(1., (x-a)/(b-a))); return t*t*(3-2*t)

# ------------------------------------------------------------------ LEAVES: cut-out cards, lit as if the whole crown were one soft ball
class Cards:                # every card has a front and a back with the same light on both, so a leaf seen from behind does not go black
    def __init__(s): s.v = []; s.uv = []; s.c = []; s.n = []
    def add(s, p, n, up, w, h, cell, c, soft=None, foot=False):
        """one card, centred on p (foot: standing on p); soft = direction it is lit from"""
        p, n, up = V(p), V(n).normalized(), V(up); r = up.cross(n)
        if r.length < 1e-3: r = n.orthogonal()
        r.normalize(); u = n.cross(r); p = p+u*h/2 if foot else p; a, b = (cell % 4)/4+.002, 1-(cell//4+1)/2+.003
        s.v += [p-r*w/2-u*h/2, p+r*w/2-u*h/2, p+r*w/2+u*h/2, p-r*w/2+u*h/2]; s.uv += [a, b, a+.246, b, a+.246, b+.494, a, b+.494]; s.c.append(c); s.n.append(V(soft).normalized() if soft is not None else n)
    def mesh(s, name):
        # the back has corners of its own, or the exporter drops it as a double
        me = bpy.data.meshes.new(name); m = len(s.v); me.from_pydata([v[:] for v in s.v]*2, [], [f for i in range(0, m, 4) for f in ((i, i+1, i+2), (i, i+2, i+3), (m+i+2, m+i+1, m+i), (m+i+3, m+i+2, m+i))]); me.materials.append(LEAFM); uv = me.uv_layers.new(name='UVMap'); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
        k = [i*4+j for i in range(len(s.c)) for j in (0, 1, 2, 0, 2, 3, 2, 1, 0, 3, 2, 0)]; uv.data.foreach_set('uv', [q for i in k for q in s.uv[2*i:2*i+2]]); ca.data.foreach_set('color', [q for i in k for q in (*s.c[i//4], 1.)]); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.normals_split_custom_set([s.n[i//4][:] for i in k]); return me
LEAF, LIME, DEEP, PINE, OLIVE = (.36, .58, .13), (.55, .75, .18), (.17, .36, .09), (.13, .30, .13), (.42, .50, .20)
def rdir(): z = R.uniform(-1, 1); a = R.uniform(0, 6.2832); q = math.sqrt(1-z*z); return V((q*math.cos(a), q*math.sin(a), z))
def tint(c, k): return (c[0]*k*R.uniform(.9, 1.12), c[1]*k, c[2]*k*R.uniform(.85, 1.1))
def cluster(k, o, r, n, w, cell, c, mid, size, flat=.75):
    """a ball of cards round o; mid, size: the crown it belongs to"""
    o = V(o)
    for _ in range(n):
        d = rdir(); p = o+V((d.x*r, d.y*r, d.z*r*flat))*R.uniform(.45, 1); out = p-V(mid); q = min(1, out.length/size); nn = (d+rdir()*.7).normalized(); nn = nn if nn.dot(out) > 0 else -nn
        ww = w*R.uniform(.8, 1.2); k.add(p, nn, rdir(), ww, ww, cell, tint(c, (.42+.58*q)*(.80+.25*max(-1, min(1, out.z/size)))), out.normalized()+UP*.35)
def limb(s, pts, r0, r1, c, n=8, mat=BARK):
    P = [V(p) for p in pts]; m = len(P)-1; fr = None; vs = []
    for i, p in enumerate(P):
        d = (P[min(i+1, m)]-P[max(i-1, 0)]).normalized(); u = (fr-d*fr.dot(d)).normalized() if fr else d.orthogonal().normalized(); fr = u; w = d.cross(u); r = lerp(r0, r1, (i/m)**.8); vs += [p+(u*math.cos(6.2832*j/n)+w*math.sin(6.2832*j/n))*r for j in range(n)]
    s.shared(vs, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m) for j in range(n)], mat, c)
def arc(a, b, sag, n=4): a, b = V(a), V(b); return [a.lerp(b, i/n)+UP*sag*4*(i/n)*(1-i/n) for i in range(n+1)]
def tree(name, h, crown, z0, n1, n2, cw, cell, c, bark=(.62, .52, .42), r=.35, per=20, lean=.3, hang=0.):
    """broadleaf tree: h high, crown radius, lowest branch at z0; n1 limbs, n2 twigs on each"""
    s = proto('Tree_'+name); k = Cards(); bend = [V((R.uniform(-lean, lean)*t, R.uniform(-lean, lean)*t, h*.82*t)) for t in (0, .2, .4, .6, .8, 1.)]; bend[0] = V((0, 0, -.5)); limb(s, bend, r, r*.28, bark, 10)
    for a in range(5): t = a*1.2566+.3; limb(s, [V((math.cos(t)*r*2.3, math.sin(t)*r*2.3, -.35)), V((math.cos(t)*r*1.1, math.sin(t)*r*1.1, .10)), V((math.cos(t)*r*.45, math.sin(t)*r*.45, h*.09))], r*.30, r*.35, bark, 6)
    mid = V((0, 0, (z0+h)/2)); size = max(crown, (h-z0)/2)*1.05
    for i in range(n1):
        t = (i+.5)/n1; z = lerp(z0, h*.8, t); q = min(4, int(z/(h*.82)*5)); o = bend[q].lerp(bend[q+1], max(0, min(1, z/(h*.82)*5-q))); a = i*2.4+R.uniform(-.3, .3); L = crown*math.sqrt(max(.12, 1-(1.35*(t-.35))**2))*R.uniform(.72, .92); e = o+V((math.cos(a)*L, math.sin(a)*L, (h-z)*.32*(1-hang)+R.uniform(-.3, .5))); limb(s, arc(o, e, .05*L), r*lerp(.42, .22, t), r*.07, bark, 6)
        for j in range(n2):
            f = lerp(.45, 1., (j+.6)/n2); b = o.lerp(e, f)+UP*.05*L*4*f*(1-f); d = rdir(); d.z = abs(d.z)*.7-hang; g = b+d*crown*.26; j % 2 == 0 and limb(s, [b, g], r*.09, r*.03, bark, 4); cluster(k, g, crown*.27, per, cw, cell, c, mid, size)
    cluster(k, bend[-1]+UP*h*.08, crown*.34, per*3, cw, cell, c, mid, size); GT[name] = (s, k); return s, k
tree('Oak', 13.5, 6.2, 4.2, 13, 5, 1.15, 0, LEAF, r=.55, per=17)
tree('Maple', 10.5, 4.0, 3.2, 11, 4, .95, 0, (.80, .42, .10), r=.30, per=16)
tree('Lime', 11.5, 3.8, 3.2, 12, 4, .95, 0, LIME, r=.30, per=16)
tree('Birch', 11., 2.5, 3.4, 12, 3, .75, 0, (.52, .66, .20), (1.25, 1.22, 1.15), .16, 15)
tree('Cherry', 5.6, 3.0, 2.3, 10, 4, .75, 1, (1.05, 1., 1.), (.42, .28, .24), .20, 16)
s, k = tree('Apple', 3.6, 1.75, 1.35, 8, 3, .55, 0, (.32, .52, .12), r=.11, per=15); [ell for ell in ()]
for i in range(26): d = rdir(); lathe(s, V((0, 0, 2.55))+V((d.x*1.55, d.y*1.55, d.z*.95)), [(.055*math.sin(math.pi*q/5), -.055*math.cos(math.pi*q/5)) for q in range(6)], 7, PAINT, (.62, .04, .03) if i % 5 else (.70, .55, .08))
s, k = tree('Willow', 9., 4.2, 4.6, 12, 3, .9, 0, (.50, .64, .20), r=.42, per=9, lean=.5)
for i in range(150): a = R.uniform(0, 6.2832); q = 4.3*math.sqrt(R.uniform(.25, 1.1)); L = R.uniform(2.6, 5.2); p = V((q*math.cos(a), q*math.sin(a), 7.8-.16*q*q*.9-L/2)); k.add(p, (math.cos(a+R.uniform(-.8, .8)), math.sin(a), 0), UP, .85, L, 3, tint((.50, .66, .20), R.uniform(.65, 1.)), V((math.cos(a), math.sin(a), .5)))
def pine(name, h, r):
    s = proto('Tree_'+name); k = Cards(); limb(s, [(0, 0, -.4), (0, 0, h*.5), (.06, 0, h*.97)], .2, .03, (.50, .38, .30), 8); m = 23
    for i in range(m):
        t = i/(m-1); z = lerp(.9, h*.95, t**.92); L = r*(1-t)**.85+.25
        for j in range(max(4, round(10*(1-t)+3))): a = j*6.2832/max(4, round(10*(1-t)+3))+i*.7; d = V((math.cos(a), math.sin(a), 0)); out = (d-UP*.35).normalized(); up = (UP+d*.35).normalized(); [k.add(V((0, 0, z))+out*L*.52+UP*.1, (up+d.cross(UP)*q).normalized(), out, L*.92, L*1.08, 2, tint(PINE if name == 'Pine' else (.16, .32, .24), R.uniform(.65, 1.05)*(.7+.4*t)), d+UP*.55) for q in (-.8, 0, .8)]
    k.add((0, 0, h*.97), (1, 0, 0), UP, .5, .9, 2, PINE, UP); k.add((0, 0, h*.97), (0, 1, 0), UP, .5, .9, 2, PINE, UP); GT[name] = (s, k)
pine('Pine', 12.5, 2.7); pine('Fir', 8., 2.0)
def bush(name, r, n, cell, c, flat=.8): s = proto('Tree_'+name); k = Cards(); cluster(k, (0, 0, r*.55), r, n, r*.85, cell, c, (0, 0, r*.2), r*1.2, flat); GT[name] = (s, k)
bush('Bush', .85, 46, 0, DEEP); bush('BushLight', .7, 40, 0, LIME); bush('Rose', .6, 36, 1, (1., .72, .78)); bush('Fern', .5, 16, 6, (.30, .52, .14), .3)
PLACED = []
def plant_(name, x, y, sc=1., z=None, trunk=0., rot=None, shade_=0.):
    PLACED.append((name, M.Translation((x, y, gz(x, y) if z is None else z)) @ M.Rotation(R.uniform(0, 6.28) if rot is None else rot, 4, 'Z') @ M.Scale(sc, 4)))
    if trunk: off_path(x, y) < trunk+.15 and print('TREE IN THE PATH', name, x, y); box(col, (x, y, gz(x, y)+1.5), (trunk*2, trunk*2, 4))

# ------------------------------------------------------------------ GROUND
POND = (30., 239., 9., 7.); HILL = (39.5, 257., 4.6, 7.); NOTCH = 1.62
def raw(x, y):
    a = abs(x); h = RIDGE*(1-sm(9.2, 18.5, a))
    und = .22*(1+math.sin(x*.31+1)*math.cos(y*.27))+.12*math.sin(x*.7+y*.45); keep = sm(3, 8, math.hypot(a-WX, y-YA))*sm(1.7, 5, abs(y-TY) if a > MX else 9)
    if x > 0:
        h += und*keep*sm(13, 20, a); h += HILL[2]*math.exp(-((x-HILL[0])**2+(y-HILL[1])**2)/(2*HILL[3]**2)); e = math.hypot((x-POND[0])/POND[2], (y-POND[1])/POND[3])+.05*math.sin(5*math.atan2(y-POND[1], x-POND[0]))
        h = lerp(h, .12, sm(1.35, 1.08, e))-1.35*sm(1.04, .72, e)
    if a > MX-.01 and abs(y-TY) < NOTCH+.01: h = 0.
    return h
RISERS = [(-4.8, 214.75, -1.3, 219.9), (-4.8, 255.05, -1.3, 260.2)]                       # closed shafts for pipes and cables, no doors
TOWERS = [(1.2, 214.4, 5.2, 220.3), (1.2, 254.7, 5.2, 260.6)]+RISERS                      # stairs B and C and the risers: nothing of the garden may cross them
def steps(a, b, d, must):
    q = sorted({a, b, *must}); out = []
    for u, v in zip(q, q[1:]): n = max(1, round((v-u)/d)); out += [lerp(u, v, i/n) for i in range(n)]
    return out+[b]
XS = steps(-X, X, 1.05, [s*v for s in (1, -1) for v in (MX-.04, MX)]+[1.3, 5.1, -4.7, -1.4]); YS = steps(YA, YB, 1.05, [TY-NOTCH-.04, TY-NOTCH, TY+NOTCH, TY+NOTCH+.04]+[v for t in TOWERS for v in (t[1]+.1, t[3]-.1)]); HT = [[raw(x, y) for y in YS] for x in XS]
import bisect
def gz(x, y):
    i = max(0, min(len(XS)-2, bisect.bisect_right(XS, x)-1)); j = max(0, min(len(YS)-2, bisect.bisect_right(YS, y)-1)); u = (x-XS[i])/(XS[i+1]-XS[i]); v = (y-YS[j])/(YS[j+1]-YS[j]); a, b, c, d = HT[i][j], HT[i+1][j], HT[i+1][j+1], HT[i][j+1]
    return a+(b-a)*u+(c-b)*v if u >= v else a+(c-d)*u+(d-a)*v
nx, ny = len(XS), len(YS); vs = [V((x, y, HT[i][j])) for i, x in enumerate(XS) for j, y in enumerate(YS)]; fs = []
for i in range(nx-1):
    for j in range(ny-1):
        xm, ym = (XS[i]+XS[i+1])/2, (YS[j]+YS[j+1])/2
        if MX-.05 < abs(xm) < MX and abs(ym-TY) < NOTCH or any(a+.1 < xm < c-.1 and b+.1 < ym < d-.1 for a, b, c, d in TOWERS): continue                          # the tunnel mouths
        a, b, c, d = i*ny+j, (i+1)*ny+j, (i+1)*ny+j+1, i*ny+j+1; fs += [(a, b, c), (a, c, d)]
for f in fs: gr.uvs[len(gr.f)+fs.index(f) if False else len(gr.uvs)] = [q for i in f for q in (vs[i].x/4, vs[i].y/4+(vs[i].z*.25))]
gr.shared(vs, fs, GRASS, OFF); col.shared(vs, fs, HULL, OFF)
def strip(s, pts, w, mat, c, lift=.045, d=.7, uv=None):
    """a ribbon laid over the ground along a smooth line through pts"""
    P = [V((*p, 0)) for p in pts]; Q = []
    for i in range(len(P)-1):
        p0, p1, p2, p3 = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]; n = max(1, round((p2-p1).length/d)); Q += [.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3) for t in [k/n for k in range(n)]]
    Q.append(P[-1]); vv = []; m = 4
    for i, q in enumerate(Q):
        t = (Q[min(i+1, len(Q)-1)]-Q[max(i-1, 0)]).normalized(); n = V((-t.y, t.x, 0)); vv += [V((e.x, e.y, gz(max(-X, min(X, e.x)), max(YA, min(YB, e.y)))+lift-(.05 if k in (0, m) else 0))) for k in range(m+1) for e in [q+n*w*(.5-k/m)]]
    s.shared(vv, [(i*(m+1)+k, i*(m+1)+k+1, (i+1)*(m+1)+k+1, (i+1)*(m+1)+k) for i in range(len(Q)-1) for k in range(m)], mat, c); return Q
SAND = (.95, .82, .62); PATHS = [([(WX, YA+.02), (WX, 211), (27, 218), (20.5, 225), (19, 232)], 2.2), ([(MX+.06, TY), (13, TY), (19, TY), (18.6, 239), (19, 246), (24, 251.5), (31, 254.6), (35.5, 256), (38.2, 256.6)], 1.9), ([(WX, 210), (37, 216.5) if False else (34, 213.5), (41.5, 222), (44, 231), (43.5, 241), (42.5, 248), (40.6, 253.6)], 1.7),
    ([(18.8, 241), (13.5, 240.2), (8, 239.5), (-2.4, 239), (-8, 239.5), (-13.5, 240.2), (-18, 238), (-18.6, TY)], 1.7), ([(-2.6, YA+1.5), (-3.3, 210), (-6.2, 213.8), (-6.3, 217.3), (-6.2, 220.9), (-3.3, 225.5), (-2.8, 239), (-3.3, 249.4), (-6.2, 254), (-6.3, 257.6), (-6.2, 260.9), (-5.2, YB-1.6)], 2.0), ([(-WX, YA+.02), (-WX, 218), (-WX, TY), (-WX, 247), (-WX, YB-2)], 2.4), ([(-MX-.06, TY), (-14, TY), (-20, TY), (-WX, TY), (-45.5, TY)], 2.0)]
LINES = [strip(gr, p, w, SOIL, SAND, .045+.004*i) for i, (p, w) in enumerate(PATHS)]
def off_path(x, y): return min((V((x, y, 0))-q).length-w/2 for L, (p, w) in zip(LINES, PATHS) for q in L)
# stones along the paths, rocks round the pond
def rock(s, x, y, r, c=STONE, z=None, sq=.7): p = V((x, y, (gz(x, y) if z is None else z)+r*.15)); a = R.uniform(0, 6); vv = [p+V((r*math.cos(a+k*1.0472)*R.uniform(.75, 1.1)*q, r*math.sin(a+k*1.0472)*R.uniform(.75, 1.1)*q, zz*r*sq)) for q, zz in ((.8, -.7), (1., .1), (.6, .75)) for k in range(6)]; s.shared(vv, [(i*6+k, i*6+(k+1) % 6, i*6+6+(k+1) % 6, i*6+6+k) for i in (0, 1) for k in range(6)]+[(12, 13, 14, 15, 16, 17)], SOIL, shade(c, R.uniform(.85, 1.25)), False)
for L, (p, w) in zip(LINES, PATHS):
    for a, b in zip(L, L[1:]):
        t = (b-a).normalized(); n = V((-t.y, t.x, 0))
        for sg in (1, -1):
            q = a+n*sg*(w/2+.06); q.x = max(-X+.3, min(X-.3, q.x)); R.random() < .55 and off_path(q.x, q.y) > -.05 and rock(gr, q.x, q.y, R.uniform(.10, .19))
for i in range(64):
    a = 6.2832*i/64+R.uniform(-.04, .04); x, y = POND[0]+POND[2]*1.03*math.cos(a), POND[1]+POND[3]*1.03*math.sin(a)
    if not (abs(y-239) < 1.6 and x < 24): rock(gr, x, y, R.uniform(.22, .6))
W0 = -.06; quad(gr, POND[0]-10, POND[1]-8, POND[0]+10, POND[1]+8, W0, WATER, OFF)         # water: the banks hide its corners
# stream and waterfall out of the hill
SL = [(35.2, 252.9), (34.9, 251), (34.2, 249), (33.6, 247), (33.2, 245.2)]; strip(gr, SL, 1.5, SOIL, (.36, .33, .30), .03); strip(gr, SL, 1.1, WATER, OFF, .12); strip(gr, SL, .35, FIELD, OFF, .15)
for i in range(38): t = R.uniform(0, 1); k = min(3, int(t*4)); a, b = V((*SL[k], 0)), V((*SL[k+1], 0)); q = a.lerp(b, t*4-k)+V((R.choice((-1, 1))*R.uniform(.65, 1.2), 0, 0)); rock(gr, q.x, q.y, R.uniform(.22, .55))
z = gz(35.3, 253.3); solid(gr, (34.6, 253.0, z-1), (36.0, 253.9, z+1.05), SOIL, STONE, .1); [rock(gr, x, y, r) for x, y, r in ((34.3, 253.3, .75), (36.4, 253.4, .8), (33.7, 252.8, .5), (37, 252.8, .5), (35.3, 254.2, .7))]; cyl(gr, (35.3, 252.6, z+.55), (35.3, 253.2, z+.55), .34, None, 16, MECH, STEEL, False); cyl(gr, (35.3, 252.62, z+.55), (35.3, 252.7, z+.55), .30, None, 16, PAINT, NAVY); label(gr, 'NATURAL SPRING', .13, (35.3, 252.985, z+.93), (1, 0, 0), WHT)
gr.face([(35.0, 252.6, z+.36), (35.6, 252.6, z+.36), (35.55, 252.2, z-.05), (35.05, 252.2, z-.05)][::-1], WATER, OFF); gr.face([(35.0, 252.6, z+.36), (35.6, 252.6, z+.36), (35.55, 252.2, z-.05), (35.05, 252.2, z-.05)], WATER, OFF)

# ------------------------------------------------------------------ WALLS OF SKY
def wall(o, t, n, L, m, holes=(), dead={}):
    o, t, n = V(o), V(t), V(n); at = lambda u, d, z: o+t*u+n*d+UP*z; inw = t.cross(UP).dot(n) > 0; right = (-n).cross(UP)
    def q(u0, u1, d0, z0, d1, z1, mat, c, uv=None):
        a0, a1, b0, b1 = max(u0, d0), min(u1, L-d0), max(u0, d1), min(u1, L-d1)
        if a1-a0 < .05: return
        if b1 < b0: b0 = b1 = (a0+a1)/2
        p = [at(a0, d0, z0), at(a1, d0, z0), at(b1, d1, z1), at(b0, d1, z1)]; g = uv and [e for u, v in ((a0, uv[0]), (a1, uv[0]), (b1, uv[1]), (b0, uv[1])) for e in (u/153, v)]
        if not inw: p = p[::-1]; g = g and [e for i in (6, 4, 2, 0) for e in g[i:i+2]]
        if g: sh.uvs[len(sh.f)] = g
        sh.face(p, mat, c)
    e = [0, *[x+k*s for x, k in holes for s in (-1, 1)], L]                                  # low wall, planter on top
    for i in range(0, len(e), 2):
        for j in range(n_ := max(1, round((e[i+1]-e[i])/4))): u0, u1 = lerp(e[i], e[i+1], j/n_), lerp(e[i], e[i+1], (j+1)/n_); q(u0, u1, 0, -.5, 0, 2.6, HULL, shade(CREAM, R.uniform(.85, 1.05)))
        col.face([at(e[i], 0, -.5), at(e[i+1], 0, -.5), at(e[i+1], 0, 2.6), at(e[i], 0, 2.6)][::1 if inw else -1])
    q(0, L, 0, 2.6, 0, 4.5, HULL, shade(CREAM, .9)); col.face([at(0, 0, 2.6), at(L, 0, 2.6), at(L, 0, 14), at(0, 0, 14)][::1 if inw else -1])
    box(sh, at(L/2, .28, 4.55), V([abs(v) for v in t*L+n*.56])+UP*.55, HULL, STEEL, .04); box(sh, at(L/2, .57, 4.55), V([abs(v) for v in t*L+n*.03])+UP*.12, PAINT, ORANGE)
    prof = [(0.02, 4.8), (.02, 10.9), (.02, 17), (.02, 23)]+[(5-5*math.cos(a), 23+5*math.sin(a)) for a in (.3927, .7854, 1.1781, 1.5708)]; s_ = [0]
    for (d0, z0), (d1, z1) in zip(prof, prof[1:]): s_.append(s_[-1]+math.hypot(d1-d0, z1-z0))
    w = L/m
    for r, ((d0, z0), (d1, z1)) in enumerate(zip(prof, prof[1:])):
        q(0, L, d0-.05, z0-.04, d1-.05, z1, PAINT, (.10, .13, .17))
        for i in range(m):
            g = .035; bad = dead.get((i, r))
            if bad:
                q(i*w+g, (i+1)*w-g, d0, z0+g, d1, z1-g, PAINT, (.012, .015, .03)); c = at((i+.5)*w, .04, (z0+z1)/2)
                for k, (tx, sz, mt, cc) in enumerate(bad): text(sh, tx, sz, c+UP*(1.1-1.0*k), right, UP, mt, cc, 1)
            else: q(i*w+g, (i+1)*w-g, d0, z0+g, d1, z1-g, SKYW, OFF, (s_[r]/s_[-1], s_[r+1]/s_[-1]))
spine = (X, 1.62); hole = [(X-WX, .96), spine, (X+WX, .96)]                                  # the main corridor passes through both end walls, under the ridge
wall((-X, YA, 0), (1, 0, 0), (0, 1, 0), 2*X, 20, hole, {(5, 1): [('SKY NOT FOUND', .46, WHITE, OFF), ('PLEASE LOOK SOMEWHERE ELSE', .22, STRIP, OFF)]}); wall((-X, YB, 0), (1, 0, 0), (0, -1, 0), 2*X, 20, [spine], {(3, 0): [('UPDATING CLOUDS', .40, WHITE, OFF), ('41%  DO NOT TURN OFF THE SKY', .20, STRIP, OFF)]})
wall((-X, YA, 0), (0, 1, 0), (1, 0, 0), YB-YA, 13); wall((X, YA, 0), (0, 1, 0), (-1, 0, 0), YB-YA, 13, (), {(9, 2): [('NO SIGNAL', .6, WHITE, OFF)]})
rx, ry0, ry1 = X-5, YA+5, YB-5; 
def around(x0, y0, x1, y1):
    """a rectangle, less the stair towers"""
    out = [(x0, y0, x1, y1)]
    for a, b, c, d in TOWERS:
        a, b, c, d = a+.06, b+.06, c-.06, d-.06; new = []
        for p, q, r, s in out:
            if r <= a or p >= c or s <= b or q >= d: new.append((p, q, r, s)); continue
            new += [e for e in ((p, q, r, min(b, s)), (p, max(d, q), r, s), (p, max(q, b), a, min(s, d)), (c, max(q, b), r, min(s, d))) if e[2]-e[0] > .01 and e[3]-e[1] > .01]
        out = new
    return out
for a, b, c, d in around(-rx-.1, ry0-.1, rx+.1, ry1+.1): sh.face([(a, b, C+.05), (a, d, C+.05), (c, d, C+.05), (c, b, C+.05)], PAINT, (.10, .13, .17))
for i in range(18):
    for j in range(10):
        x0, x1, y0, y1 = lerp(-rx, rx, i/18)+.035, lerp(-rx, rx, (i+1)/18)-.035, lerp(ry0, ry1, j/10)+.035, lerp(ry0, ry1, (j+1)/10)-.035; u = lambda x: (x+rx)/(2*rx); v = lambda y: (y-ry0)/(ry1-ry0); p = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        if (i, j) == (12, 7): sh.face([(*q, C) for q in p], PAINT, (.012, .015, .03)); box(sh, (x0+.5, y0+.5, C-.02), (.12, .12, .04), RED); continue
        for a, b, c, d in around(x0, y0, x1, y1): p = [(a, b), (a, d), (c, d), (c, b)]; sh.uvs[len(sh.f)] = [e for q in p for e in (u(q[0]), v(q[1]))]; sh.face([(*q, C) for q in p], SKYR, OFF)
SUN = 13.                                                                                 # the sun is a lamp on rails, and shows the time
for y in (229.4, 234.6): box(sh, (0, y, C-.45), (2*rx, .35, .5), HULL, STEEL); [box(sh, (x, y, C-.12), (.3, .3, .3), HULL, GREY) for x in range(-36, 37, 9)]
box(sh, (SUN, 232, C-1.0), (3.6, 6.6, .8), HULL, GREY, .15); cyl(sh, (SUN, 232, C-2.6), (SUN, 232, C-1.3), 3.1, 2.2, 32, HULL, OCH); cyl(sh, (SUN, 232, C-2.72), (SUN, 232, C-2.6), 2.85, None, 32, BAY, OFF)
for i, x in enumerate(range(-36, 37, 9)): box(sh, (x, 229.18, C-.95), (1.6, .06, .55), PAINT, NAVY); text(sh, f'{6+i*1.5:04.1f}'.replace('.5', ':30').replace('.0', ':00'), .36, (x, 229.14, C-.95), (1, 0, 0), UP, PAINT, WHT, 1)
for x in (-34, -21, 21, 34):                                                              # rain
    cyl(sh, (x, YA+4, C-1.6), (x, YB-4, C-1.6), .09, None, 8, PAINT, STEEL, False); [cyl(sh, (x, y, C-1.9), (x, y, C-1.6), .10, .04, 8, PAINT, (.72, .30, .12)) for y in range(212, 262, 4)]; [cyl(sh, (x, y, C-1.6), (x, y, C), .03, None, 5, PAINT, STEEL, False) for y in range(210, 262, 10)]
for sx in (-1, 1):                                                                        # doors from the lift lobby corridor
    x = sx*WX; quad(sh, x-.96, YA-.05, x+.96, YA+.12, .05, FLOOR, STEEL); col.face([(x-.96, YA-.06, 0), (x+.96, YA-.06, 0), (x+.96, YA+.2, 0), (x-.96, YA+.2, 0)])
    for a, b, z0, z1 in ((-1.35, -.96, 0, 2.95), (.96, 1.35, 0, 2.95), (-.96, .96, 2.6, 2.95)): box(sh, (x+(a+b)/2, YA+.16, (z0+z1)/2), (b-a, .36, z1-z0), PAINT, WOOD, .03)
    box(sh, (x, YA+.2, 3.42), (4.6, .16, .72), PAINT, (.05, .16, .07), .04); label(sh, 'LIFTS' if sx > 0 else 'LIFTS   WIPE YOUR BOOTS', .30, (x, YA+.30, 3.42), (-1, 0, 0), WHT)
    # tunnel mouths in the bank
    for a, b, z0, z1 in ((-NOTCH-.3, -.96, -.3, 2.6), (.96, NOTCH+.3, -.3, 2.6), (-NOTCH-.3, NOTCH+.3, 2.6, RIDGE+.42)): solid(gr, (sx*(MX-.06), TY+a, z0), (sx*(MX+.42), TY+b, z1), SOIL, STONE, .05)
    quad(gr, min(sx*(MX-.1), sx*(MX+.5)), TY-.96, max(sx*(MX-.1), sx*(MX+.5)), TY+.96, .012, FLOOR, STEEL); quad(col, min(sx*(MX-.2), sx*(MX+.1)), TY-.96, max(sx*(MX-.2), sx*(MX+.1)), TY+.96, 0., HULL, OFF)
    box(gr, (sx*(MX+.44), TY, 3.12), (.06, 3.2, .62), PAINT, (.05, .16, .07)); label(gr, 'MAIN CORRIDOR', .28, (sx*(MX+.48), TY, 3.12), (0, sx, 0), WHT); box(gr, (sx*(MX+.5), TY, 2.74), (.10, 1.0, .08), BAY)
    for sy in (-1, 1):                                                                    # retaining walls, stepping down
        for i in range(6):
            x0, x1 = MX+.42+i*1.25, MX+.42+(i+1)*1.25; top = max(.35, raw(x0, TY+9)+.30)
            solid(gr, (sx*x0, TY+sy*(NOTCH-.04), -.3), (sx*x1, TY+sy*(NOTCH+.32), top), SOIL, shade(STONE, R.uniform(.9, 1.1)), .04)

# ------------------------------------------------------------------ RIDGE: the two stair towers, blossom, benches
IVY = Cards()
def ivy(a, b, up, n, z0, z1, dens, c=(.26, .46, .12), sz=1.2):
    """creeper on an upright wall from a to b, thick at the bottom"""
    a, b, n = V(a), V(b), V(n); L = (b-a).length
    for _ in range(int(L*(z1-z0)*dens)):
        t = R.random()**1.5; u = R.random(); z = lerp(z0, z1, t); reach = .55+.45*math.sin(u*L*.9+a.x)*math.cos(u*L*.37)
        if t > reach: continue
        w = sz*R.uniform(.7, 1.2); IVY.add(a.lerp(b, u)+UP*z+n*R.uniform(.05, .22), n+rdir()*.35, UP, w, w, 3, tint(c, R.uniform(.55, 1.05)), n+UP*.4)
for nme, y0, y1 in (('B', 214.4, 220.3), ('C', 254.7, 260.6)):
    x0, x1 = 1.2, 5.2; w = .22                                   # four walls round the shaft, open inside
    for lo, hi in (((x0, y0), (x1, y0+w)), ((x0, y1-w), (x1, y1)), ((x0, y0+w), (x0+w, y1-w)), ((x1-w, y0+w), (x1, y1-w))): solid(lf, (*lo, 2.98), (*hi, C+.04), HULL, shade(CREAM, .95))
    for a, b, n in (((x0, y0), (x1, y0), (0, -1, 0)), ((x1, y0), (x1, y1), (1, 0, 0)), ((x1, y1), (x0, y1), (0, 1, 0)), ((x0, y1), (x0, y0), (-1, 0, 0))):
        A, B, n_ = V((*a, 0)), V((*b, 0)), V(n); L = (B-A).length; t = (B-A)/L
        for i in range(int(L/.9)+1): p = A+t*(.2+(L-.4)*i/int(L/.9))+n_*.07; box(lf, p+UP*14.5, V((.07, .07, 21.5)), PAINT, WOOD)
        for zz in range(5, 26, 2): box(lf, (A+B)/2+n_*.10+UP*zz, V([abs(v) for v in t*L])+V((.05, .05, .07)), PAINT, WOOD)
        nme == 'B' and n == (0, -1, 0) or ivy(A, B, UP, n, RIDGE, 24, 2.3 if nme == 'C' else 1.7)
    ys, k = (y1, 1) if nme == 'B' else (y0, -1); xm = (x0+x1)/2                                # the sign faces the middle of the ridge
    box(lf, (xm, ys+k*.34, 7.4), (3.2, .10, 3.6), PAINT, (.05, .16, .07), .04); text(lf, nme, 3.0, (xm, ys+k*.40, 7.5), (-k, 0, 0), UP, PAINT, WHT, 3); text(lf, 'STAIRS', .42, (xm, ys+k*.40, 6.0), (-k, 0, 0), UP, PAINT, WHT, 2)
for no, (x0, y0, x1, y1) in enumerate(RISERS, 1):                                          # the risers: plain walls, banded, with their contents painted outside
    w = .22
    for lo, hi in (((x0, y0), (x1, y0+w)), ((x0, y1-w), (x1, y1)), ((x0, y0+w), (x0+w, y1-w)), ((x1-w, y0+w), (x1, y1-w))): solid(lf, (*lo, 2.98), (*hi, C+.04), HULL, shade(STONE, 1.1))
    for zz in (9.5, 15.5, 21.5): box(lf, ((x0+x1)/2, (y0+y1)/2, zz), (x1-x0+.10, y1-y0+.10, .22), HULL, GREY)
    for i, c in enumerate((TEAL, ORANGE, (.72, .30, .12), YEL, (.08, .24, .42))):              # pipe colours, floor to sky
        y = (y0+y1)/2-1.5+.75*i; cyl(lf, (x0-.13, y, RIDGE-.3), (x0-.13, y, C), .09, None, 10, PAINT, c, False)
        for zz in (6.2, 12.5, 18.5, 24.5): box(lf, (x0-.07, y, zz), (.16, .28, .07), PAINT, STEEL)
    for a, b, n in (((x0, y0), (x1, y0), (0, -1, 0)), ((x1, y0), (x1, y1), (1, 0, 0)), ((x1, y1), (x0, y1), (0, 1, 0))):
        A, B, n_ = V((*a, 0)), V((*b, 0)), V(n); L = (B-A).length; t = (B-A)/L
        for i in range(5): box(lf, A+t*(.2+(L-.4)*i/4)+n_*.07+UP*14.5, V((.07, .07, 21.5)), PAINT, WOOD)
        ivy(A, B, UP, n, RIDGE, 24, 1.9)
    box(lf, (x0-.30, (y0+y1)/2, 6.1), (.08, 3.4, 1.5), PAINT, (.05, .16, .07), .04); [text(lf, t, sz, (x0-.35, (y0+y1)/2, z), (0, -1, 0), UP, PAINT, WHT, 2) for t, sz, z in ((f'RISER {no}', .5, 6.42), (('NO STAIRS IN HERE. WE CHECKED.', 'HUMMING IS NORMAL. JOIN IN.')[no-1], .15, 5.85))]
for i in range(95): p = V((R.uniform(1.4, 5.0), 214.24, R.uniform(4.0, 22))); lathe(lf, p, [(.0, -.09), (.10, -.05), (.12, 0), (.07, .08), (0, .09)], 6, PAINT, ((.75, .08, .06), YEL, (.08, .30, .62), (.10, .45, .16), ORANGE)[i % 5], False)                # climbing wall
box(lf, (3.2, 214.2, 24.3), (2.6, .1, .7), PAINT, NAVY); label(lf, 'WELL DONE. NOW GET DOWN.', .15, (3.2, 214.13, 24.3), (1, 0, 0), WHT); cyl(lf, (3.2, 213.9, 23.6), (3.2, 213.9, 4.2), .015, None, 4, PAINT, ORANGE, False); solid(lf, (1.2, 211.8, 3.3), (5.2, 214.3, 3.86), CLOTH, (.08, .24, .42), .05)
for i, y in enumerate((209, 224.5, 230.5 if False else 227.5, 233.6, 244.5, 250, 263)):
    for x in ((-6.6,) if y in (227.5, 250) else (-8.7, 6.9) if y == 263 else (-6.6, 6.9)): plant_('Cherry', x, y, R.uniform(.9, 1.2), trunk=.22)
def bench(s, x, y, a, c=PLANK, z=None):
    z = gz(x, y)-.02 if z is None else z; m = M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'); s.mat(m); col.mat(m)
    for i in range(4): box(s, (0, -.18+.13*i, .46), (1.8, .11, .04), PAINT, c)
    for i in range(3): box(s, (0, .30+.03*i, .60+.14*i), (1.8, .03, .11), PAINT, c)
    for k in (-.7, .7): box(s, (k, 0, .22), (.06, .44, .44), PAINT, BLK); box(s, (k, .30, .68), (.06, .04, .60), PAINT, BLK)
    s.mat(M()); box(col, (0, .05, .35), (1.8, .6, .7)); col.mat(M())
for y in (217, 257.6): bench(lf, -7.75, y, -1.5708)                                       # look out over the farm
for y, a in ((246, -1.5708), (229, -1.5708)): bench(lf, -4.4 if a < 0 else 4, y, 1.5708)
def lamp(s, x, y): z = gz(x, y); cyl(s, (x, y, z-.1), (x, y, z+2.7), .05, .04, 8, PAINT, BLK); cyl(s, (x, y, z), (x, y, z+.3), .11, .06, 8, PAINT, BLK); cyl(s, (x, y, z+2.7), (x, y, z+3.0), .09, .15, 8, BAY, OFF); cyl(s, (x, y, z+3.0), (x, y, z+3.14), .22, .03, 8, PAINT, BLK); box(col, (x, y, z+1.2), (.16, .16, 2.6))
for x, y in ((27.4, 214), (17.2, 226), (16.6, 244), (27.5, 255), (42.9, 226), (41.3, 243.5), (-28.3, 215), (-28.3, 243), (-31.7, 229.5), (-31.7, 257), (-3.4, 221.8), (-3.4, 253.2)): lamp(lf, x, y)

# ------------------------------------------------------------------ PARK
for n, x, y, k, t in (('Oak', 35.4, 219.7, 1.05, .6), ('Oak', 14.3, 249.5, .85, .5), ('Lime', 43.6, 209.5, 1., .3), ('Maple', 22.6, 256.6, 1.1, .35), ('Maple', 45.8, 237.8, .85, .3), ('Lime', 13.4, 209, 1., .35), ('Maple', 17.0, 219.6, .8, .3), ('Willow', 40.2, 231.6, 1., .42), ('Birch', 44.8, 217.5, 1., .2), ('Birch', 45.0, 222.4, .9, .2), ('Birch', 24.8, 207.6, 1.05, .2), ('Birch', 19.6, 262, 1., .2), ('Birch', 41.4, 212, .9, .2)): plant_(n, x, y, k, trunk=t)
for x, y, k in ((45.2, 262.6, 1.), (41, 263, .9), (31.5, 262.6, 1.05), (27.6, 260.6, .85), (45.3, 252, .9), (14.6, 262.4, 1.1), (35.6, 263, 1.1), (24, 263, .95), (45.6, 246, .8), (-45.2, 207.2, .8), (-13.6, 262.8, 1.), (-13.4, 207.4, .95), (10.4, 218.6, .8), (-10.6, 219.5, .7)): plant_(R.choice(('Pine', 'Fir')), x, y, k, trunk=.2)
# bandstand
bx, by = 20.6, 212.6; z = gz(bx, by)+.12; lathe(pk, (bx, by, z-.5), [(3.3, 0), (3.3, .75)], 8, SOIL, STONE, False, True); lathe(pk, (bx, by, z+.25), [(3.3, 0), (0, 0.004)], 8, PAINT, PLANK, False, True)
for k in range(8):
    a = k*.7854; d = V((math.cos(a), math.sin(a), 0)); e = V((math.cos(a+.7854), math.sin(a+.7854), 0)); p = V((bx, by, z+.25)); cyl(pk, p+d*3.05, p+d*3.05+UP*2.9, .07, None, 8, PAINT, WHT); box(col, p+d*3.05+UP*1.4, (.16, .16, 2.8))
    if k not in (1, 2): [cyl(pk, p+d*3.05+UP*h_, p+e*3.05+UP*h_, .03, None, 6, PAINT, WHT, False) for h_ in (.9, .15)]; [cyl(pk, q+UP*.15, q+UP*.9, .016, None, 4, PAINT, WHT, False) for j in range(1, 9) for q in [p+(d*3.05).lerp(e*3.05, j/9)]]; col.face([p+d*3.05, p+e*3.05, p+e*3.05+UP, p+d*3.05+UP]); col.face([p+d*3.05+UP, p+e*3.05+UP, p+e*3.05, p+d*3.05])
    T_ = p+UP*4.6; pk.face([p+d*3.5+UP*2.85, p+e*3.5+UP*2.85, T_], PAINT, ((.10, .32, .20), CREAM)[k % 2]); pk.face([T_, p+e*3.5+UP*2.85, p+d*3.5+UP*2.85], PAINT, WOOD); cyl(pk, p+d*3.05+UP*2.8, p+e*3.05+UP*2.8, .06, None, 6, PAINT, WHT, False)
cyl(pk, (bx, by, z+4.8), (bx, by, z+5.3), .03, .01, 6, PAINT, STEEL); solid(pk, (bx-1.6, by-.9, z-.3), (bx+1.6, by-.9, z-.3)) if False else None
for i in range(3): solid(pk, (bx+.0-1.0, by+2.95+.32*i, z-.4), (bx+1.0, by+3.3+.32*i, z+.17-.09*i), SOIL, STONE, .02)
for x, y in ((-1.2, -.4), (.1, .3), (1.3, -.5)): cabin_z = z+.255; cyl(pk, (bx+x, by+y, cabin_z), (bx+x, by+y, cabin_z+1.15), .015, None, 5, PAINT, STEEL); box(pk, (bx+x, by+y-.02, cabin_z+1.2), (.46, .03, .34), PAINT, BLK); box(pk, (bx+x, by+y-.045, cabin_z+1.21), (.34, .01, .26), PAINT, WHT)
# picnic on the grass
px, py = 25.6, 224.8; z = gz(px, py); m = M.Translation((px, py, z+.10)) @ M.Rotation(.4, 4, 'Z'); pk.mat(m)
for i in range(10):
    for j in range(8): quad(pk, -1.25+.25*i, -1+.25*j, -1+.25*i, -.75+.25*j, .02, CLOTH, (.70, .06, .05) if (i+j) % 2 else (.80, .78, .74))
box(pk, (.5, .3, .17), (.56, .38, .28), CLOTH, (.52, .32, .13), .03); cyl(pk, (.26, .3, .28), (.74, .3, .28), .02, None, 6, PAINT, WOOD); [cyl(pk, (x, y, .02), (x, y, .045), .13, None, 14, PAINT, WHT) for x, y in ((-.5, -.3), (.1, -.5), (-.4, .5))]; cabin.mug(pk, -.75, .1, .02, ORANGE); cabin.mug(pk, .35, -.75, .02, TEAL); cyl(pk, (-.1, .1, .02), (-.1, .1, .28), .045, .035, 10, GLASS, OFF); pk.mat(M())
# swing and tree house in the big oak
ox, oy = 35.4, 219.7; z = gz(ox, oy); limb(pk, [(ox, oy, z+5.0), (ox-2.6, oy+2.2, z+5.5), (ox-4.8, oy+3.4, z+5.7)], .24, .12, (.62, .52, .42))
for k in (-.28, .28): cyl(pk, (ox-3.8+k*.4, oy+2.86-k*.8, z+5.5), (ox-3.8+k*.4, oy+2.86-k*.8, z+.62), .014, None, 4, PAINT, (.62, .52, .34), False)
pk.mat(M.Translation((ox-3.8, oy+2.86, z+.6)) @ M.Rotation(-1.1, 4, 'Z')); box(pk, (0, 0, 0), (.72, .24, .04), PAINT, PLANK); pk.mat(M())
tz = z+4.6; box(pk, (ox+.9, oy-.9, tz), (3.4, 3.2, .14), PAINT, PLANK)
for a, b, c, d in ((-.8, -.8, -2.5, .7), (2.6, 2.6, -2.5, .7)): box(pk, (ox+a, oy-.9, tz+1.0), (.08, 3.2, 1.9), PAINT, WOOD)
box(pk, (ox+.9, oy-2.46, tz+1.0), (3.4, .08, 1.9), PAINT, WOOD); [box(pk, (ox+.9+k, oy+.66, tz+1.0), (1.1, .08, 1.9), PAINT, WOOD) for k in (-1.15, 1.15)]; box(pk, (ox+.9, oy+.70, tz+1.62), (1.0, .06, .5), PAINT, ORANGE); [box(pk, (ox+.9, oy-2.51, tz+.18+.21*i), (3.42, .02, .02), PAINT, (.22, .12, .06)) for i in range(9)]; [box(pk, (ox+a, oy-.9, tz+.18+.21*i), (.02, 3.2, .02), PAINT, (.22, .12, .06)) for a in (-.85, 2.65) for i in range(9)]
box(pk, (ox-.86, oy-.9, tz+1.15), (.04, .95, .8), PAINT, WHT); box(pk, (ox-.89, oy-.9, tz+1.15), (.02, .8, .65), BAY); [box(pk, (ox-.91, oy-.9, tz+1.15), (.02, *q), PAINT, WHT) for q in ((.05, .65), (.8, .05))]; box(pk, (ox-.95, oy-.9, tz+.66), (.2, 1.0, .16), PAINT, ORANGE); box(pk, (ox+.4, oy-2.55, tz+1.15), (.8, .04, .7), BAY)
label(pk, 'CADETS ONLY', .13, (ox+.9, oy+.74, tz+1.62), (-1, 0, 0), WHT)
for sg in (-1, 1): p = [V((ox-1.0, oy-.9+sg*1.8, tz+1.85)), V((ox+2.8, oy-.9+sg*1.8, tz+1.85)), V((ox+2.8, oy-.9, tz+2.9)), V((ox-1.0, oy-.9, tz+2.9))]; pk.face(p if sg < 0 else p[::-1], PAINT, (.10, .32, .20)); pk.face(p[::-1] if sg < 0 else p, PAINT, WOOD)
for k in (-.22, .22): cyl(pk, (ox+.9+k, oy+.82, tz), (ox+.9+k, oy+1.2, z), .018, None, 5, PAINT, (.62, .52, .34), False)
for i in range(13): t = i/13; cyl(pk, (ox+.66, oy+.82+.38*t, tz-(tz-z)*t), (ox+1.14, oy+.82+.38*t, tz-(tz-z)*t), .022, None, 5, PAINT, PLANK)
# jetty and boat
for i in range(17): box(pk, (20.7+.32*i, 239, .27), (.29, 1.7, .06), PAINT, shade(PLANK, R.uniform(.8, 1.15)))
solid(pk, (20.5, 238.2, .1), (26.0, 238.35, .24), PAINT, WOOD, 0, False); solid(pk, (20.5, 239.65, .1), (26.0, 239.8, .24), PAINT, WOOD, 0, False); box(col, (23.3, 239, .15), (5.6, 1.7, .3)); [cyl(pk, (x, y, -1.4), (x, y, .75), .08, None, 8, PAINT, WOOD) for x in (22, 24, 25.9) for y in (238.1, 239.9)]
def boat(s, m):
    s.mat(m); n = 9; ring_ = lambda k, z, q: [V((1.55*math.cos(a)*q, .68*math.sin(a)*q*(1 if math.cos(a) < 0 else (1-math.cos(a)**4*.55)), z)) for i in range(20) for a in [2*math.pi*i/20]]; a, b, c = ring_(0, -.18, .72), ring_(0, .34, 1.), ring_(0, .34, .93); d = ring_(0, -.06, .70); j = lambda p, q, col_: s.shared(p+q, [(i, (i+1) % 20, 20+(i+1) % 20, 20+i) for i in range(20)], PAINT, col_)
    j(a, b, (.10, .28, .42)); j(b, c, WHT); j(c, d, PLANK); s.face(d, PAINT, PLANK); s.face(a[::-1], PAINT, NAVY); [box(s, (x, 0, .16), (.26, 1.1 if x < .5 else .9, .04), PAINT, WOOD) for x in (-.7, .3)]
    for sg in (-1, 1): cyl(s, (-.2, sg*.3, .22), (1.2, sg*.36, .30), .02, None, 6, PAINT, WOOD); box(s, (1.25, sg*.36, .30), (.42, .14, .02), PAINT, ORANGE)
    text(s, 'HMS SOGGY', .13, (-.2, -.655, .12), (1, 0, 0), (0, -.25, .97), PAINT, WHT, 1); s.mat(M())
boat(pk, M.Translation((25.3, 236.6, .10)) @ M.Rotation(.25, 4, 'Z')); cyl(pk, (25.9, 238.1, .6), (26.3, 237.1, .40), .012, None, 4, PAINT, (.62, .52, .34), False)
def ell(s, o, r, c, n=10, mat=PAINT):
    o = V(o); vv = [o+V((r[0]*math.sin(t)*math.cos(a), r[1]*math.sin(t)*math.sin(a), -r[2]*math.cos(t))) for i in range(7) for t in [math.pi*max(.02, min(.98, i/6))] for j in range(n) for a in [2*math.pi*j/n]]; s.shared(vv, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(6) for j in range(n)], mat, c)
def bird(s, x, y, z, a, c, head, beak=ORANGE, k=1., hen=False):
    s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z') @ M.Scale(k, 4)); up = .16 if hen else 0; ell(s, (0, 0, .07+up), (.20, .12, .12), c); ell(s, (-.19, 0, .14+up), (.09, .05, .07), shade(c, .85)); cyl(s, (.12, 0, .12+up), (.18, 0, .26+up), .045, .04, 8, PAINT, head); ell(s, (.20, 0, .30+up), (.075, .055, .058), head); cyl(s, (.26, 0, .29+up), (.34, 0, .275+up), .024, .012, 6, PAINT, beak)
    for sg in (-1, 1): ell(s, (-.02, sg*.10, .10+up), (.14, .03, .07), shade(c, .8)); box(s, (.235, sg*.045, .315+up), (.014, .014, .014), PAINT, BLK)
    if hen: box(s, (.20, 0, .375+up), (.08, .014, .05), PAINT, (.70, .04, .03)); [cyl(s, (0, sg*.05, 0), (0, sg*.05, .12), .010, None, 4, PAINT, YEL, False) for sg in (-1, 1)]
    s.mat(M())
ducks = proto('Ducks'); 
for i, (r, a) in enumerate(((3.2, 0.), (3.35, .20), (3.0, .34), (3.3, .47), (3.1, .60), (2.6, 3.0), (2.9, 3.25))): bird(ducks, r*math.cos(-a), r*math.sin(-a), 0, -a+1.5708, ((.52, .46, .38), YEL)[1 <= i <= 4], ((.04, .26, .12) if i == 0 else YEL if i < 5 else (.50, .36, .22)), k=1. if i in (0, 5, 6) else .5)
ITEMS.append(('Spin_Y_1_Ducks', ducks, M.Translation((32.2, 240.2, W0-.02))))
for i in range(26): a = R.uniform(0, 6.28); q = R.uniform(.55, .86); x, y = POND[0]+9*q*math.cos(a), POND[1]+7*q*math.sin(a); math.hypot(x-32.2, y-240.2) > 4.4 and x > 26.8 and (cyl(pk, (x, y, W0), (x, y, W0+.02), R.uniform(.2, .38), None, 11, PAINT, (.14, .34, .10)), i % 3 == 0 and lathe(pk, (x, y, W0+.02), [(.02, 0), (.13, .07), (.10, .12), (0, .06)], 7, PAINT, (.86, .52, .62)))
# lookout on the hill
hx, hy = 40.4, 258.3; z = gz(hx, hy); solid(pk, (hx-2.2, hy-1.6, z-1.6), (hx+2.2, hy+1.8, z+.10), PAINT, PLANK); [rail(pk, a, b, c=WOOD) for a, b in (((hx-2.1, hy+1.7, z+.1), (hx+2.1, hy+1.7, z+.1)), ((hx+2.1, hy-1.5, z+.1), (hx+2.1, hy+1.7, z+.1)))]
bench(pk, hx+.4, hy+1.1, 0, z=z+.1); cyl(pk, (hx-1.5, hy-1.0, z+.1), (hx-1.5, hy-1.0, z+1.25), .05, None, 8, PAINT, STEEL); cyl(pk, (hx-1.2, hy-.7, z+1.25), (hx-2.0, hy-1.5, z+1.45), .07, .11, 12, PAINT, (.62, .42, .10)); cyl(pk, (hx+1.9, hy+1.5, z), (hx+1.9, hy+1.5, z+5), .04, .025, 8, PAINT, WHT); [box(pk, (hx+1.3, hy+1.5, z+4.7-.3*i), (1.15, .02, .3), CLOTH, ((.05, .16, .07), WHT, ORANGE)[i]) for i in range(3)]
# hammock, barbecue, gnome, stone, signs
a, b = V((44.8, 217.5, gz(44.8, 217.5)+1.5)), V((45.0, 222.4, gz(45, 222.4)+1.5)); vv = [a.lerp(b, .14+.72*i/12)-UP*(.75*4*(i/12)*(1-i/12))+V((w*.42*math.sin(math.pi*(.12+.76*i/12)), 0, abs(w)*.12)) for i in range(13) for w in (-1, 0, 1)]; ff = [(i*3+j, i*3+j+1, i*3+j+4, i*3+j+3) for i in range(12) for j in (0, 1)]; pk.shared(vv, ff, CLOTH, ORANGE); pk.shared(vv, [f[::-1] for f in ff], CLOTH, shade(ORANGE, .7)); cyl(pk, a, vv[1], .012, None, 4, PAINT, WHT, False); cyl(pk, vv[-2], b, .012, None, 4, PAINT, WHT, False)
gx, gy = 23.0, 229.8; z = gz(gx, gy); cyl(pk, (gx, gy, z+.62), (gx, gy, z+.98), .24, .34, 16, PAINT, BLK); [cyl(pk, (gx+.2*math.cos(k*2.09), gy+.2*math.sin(k*2.09), z+.7), (gx+.36*math.cos(k*2.09), gy+.36*math.sin(k*2.09), z), .018, None, 5, PAINT, STEEL) for k in range(3)]; cyl(pk, (gx, gy, z+.975), (gx, gy, z+.985), .31, None, 16, EMBER, OFF); [cyl(pk, (gx-.3, gy-.25+.1*i, z+1.0), (gx+.3, gy-.25+.1*i, z+1.0), .006, None, 4, PAINT, STEEL, False) for i in range(6)]; [cyl(pk, (gx-.18+.12*i, gy-.1, z+1.03), (gx-.18+.12*i, gy+.06, z+1.03), .022, None, 7, PAINT, (.42, .14, .06)) for i in range(4)]; box(col, (gx, gy, z+.5), (.7, .7, 1))
def gnome(s, x, y, a=0.): z = gz(x, y); s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z')); cyl(s, (0, 0, 0), (0, 0, .30), .13, .09, 12, PAINT, (.08, .24, .52)); ell(s, (0, 0, .37), (.085, .085, .09), (.72, .48, .36)); lathe(s, (0, 0, .43), [(.10, 0), (.05, .14), (0, .28)], 12, PAINT, (.70, .05, .04)); lathe(s, (0, -.05, .22), [(0, 0), (.06, .07), (.08, .14), (.0, .15)], 9, PAINT, WHT); ell(s, (0, 0, .42), (.17, .17, .19), OFF, 12, GLASS); cyl(s, (0, 0, .24), (0, 0, .27), .15, None, 14, PAINT, STEEL); s.mat(M())
gnome(pk, 21.3, 243.8, .6); gnome(cr, -31.9, 233.6, 2.2); gnome(lf, 4.9, 222.8, 1.)
sx_, sy_ = 33.3, 226.8; z = gz(sx_, sy_); solid(pk, (sx_-1.0, sy_-.22, z-.2), (sx_+1.0, sy_+.22, z+1.7), SOIL, (.30, .30, .32), .14); [label(pk, t, .17, (sx_, sy_-.225, z+1.25-.3*i), (1, 0, 0), WHT) for i, t in enumerate(('FOR THOSE WHO', 'WENT OUTSIDE', 'AND KEPT GOING'))]; [plant_('Rose', sx_+k, sy_-.6, .7) for k in (-.9, .9)]
def sign(s, x, y, a, lines, c=(.05, .16, .07), w=1.5): z = gz(x, y); s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z')); [box(s, (k*w*.4, .04, .55), (.07, .05, 1.2), PAINT, WOOD) for k in (-1, 1)]; box(s, (0, 0, 1.1), (w, .05, .22*len(lines)+.12), PAINT, c, .015); [text(s, t, .15, (0, -.03, 1.1+.11*(len(lines)-1)-.22*i), (1, 0, 0), UP, PAINT, WHT, 1) for i, t in enumerate(lines)]; s.mat(M())
sign(pk, 27.6, 209.2, -.25, ('PLEASE WALK', 'ON THE GRASS')); sign(pk, 19.9, 236.6, -1.5708, ('NO FISHING', 'THE FISH HAVE RANK'), NAVY, 1.9); sign(cr, -32.6, 208.0, .2, ('FARM DECK', 'EAT NOTHING THAT', 'IS STILL BLINKING'), w=1.9); sign(pk, 33.2, 208.6, .3, ('TODAY: SUNNY', 'TOMORROW: SUNNY', 'TUESDAY: RAIN 0600'), NAVY, 1.9)
x, y, z = 41.4, 211.4, 8.6; p = [V((x, y, z)), V((x+.5, y+.1, z+.7)), V((x, y+.2, z+1.1)), V((x-.5, y+.1, z+.7))]; pk.face(p, CLOTH, (.75, .08, .06)); pk.face(p[::-1], CLOTH, YEL)                    # somebody's kite

# ------------------------------------------------------------------ FARM
def bed(x, y, w, d, kind):
    z = gz(x, y); solid(cr, (x-w/2, y-d/2, z-.2), (x+w/2, y+d/2, z+.42), PAINT, shade(PLANK, R.uniform(.8, 1.1)), .02); quad(cr, x-w/2+.07, y-d/2+.07, x+w/2-.07, y+d/2-.07, z+.425, SOIL, (.30, .20, .13)); return z+.42
VEG = Cards(); KINDS = ('cabbage', 'carrot', 'tomato', 'lettuce', 'sunflower', 'pumpkin', 'bean', 'beet', 'cabbage', 'flower')
for i in range(5):
    for j, x in enumerate((-42.6, -36.0)):
        y = 210.8+4.2*i; kind = KINDS[i*2+j]; w, d = 5.4, 2.5; z = bed(x, y, w, d, kind); box(cr, (x+w/2-.5, y+d/2+.03, z-.18), (.7, .03, .2), PAINT, WHT); label(cr, {'cabbage': 'CABBAGE', 'carrot': 'CARROT', 'tomato': 'TOMATO', 'lettuce': 'LETTUCE', 'sunflower': 'TALL ONES', 'pumpkin': 'PUMPKIN', 'bean': 'BEANS', 'beet': 'BEETS', 'flower': 'FOR MORALE'}[kind], .10, (x+w/2-.5, y+d/2+.05, z-.18), (-1, 0, 0), BLK)
        st = .55 if kind not in ('tomato', 'bean', 'pumpkin', 'sunflower') else .68 if kind != 'pumpkin' else .85
        for a in range(int((w-.4)/st)):
            for b in range(int((d-.3)/st)):
                p = V((x-w/2+.45+a*st, y-d/2+.4+b*st, z)); r = R.uniform(.85, 1.15)
                if kind in ('cabbage', 'lettuce', 'beet'): c = {'cabbage': (.42, .62, .36), 'lettuce': (.55, .80, .22), 'beet': (.45, .30, .16)}[kind]; [VEG.add(p+UP*.0, (math.cos(t), math.sin(t), .5), UP, .5*r, .34*r, 6, tint(c, 1), UP, True) for t in (0, 1.57, 3.14, 4.71)]; kind == 'cabbage' and ell(cr, p+UP*.12, (.13, .13, .12), (.42, .60, .30), 8)
                elif kind == 'carrot': [VEG.add(p, (math.cos(t), math.sin(t), 0), UP, .45, .42*r, 4, tint((.42, .66, .16), 1), UP, True) for t in (0, 1.57)]; cyl(cr, p, p+UP*.05, .035, None, 7, PAINT, ORANGE)
                elif kind in ('tomato', 'bean'):
                    cyl(cr, p, p+UP*1.75, .012, None, 5, PAINT, PLANK, False); [VEG.add(p+UP*(.3+.32*q), (math.cos(q*2.1), math.sin(q*2.1), .2), UP, .55, .5, 3 if kind == 'bean' else 0, tint((.32, .56, .14), 1), UP+rdir()*.5) for q in range(5)]; [ell(cr, p+V((.16*math.cos(q*1.7), .16*math.sin(q*1.7), .35+.22*q)), (.05, .05, .05), (.75, .06, .03) if q % 3 else (.72, .42, .05), 7) for q in range(6 if kind == 'tomato' else 0)]
                elif kind == 'sunflower': h_ = 2.0*r; cyl(cr, p, p+UP*h_, .02, None, 5, PAINT, (.20, .40, .10), False); [VEG.add(p+UP*h_*q, (math.cos(q*9), math.sin(q*9), .8), UP, .5, .4, 6, tint(LEAF, 1), UP) for q in (.3, .5, .7)]; cyl(cr, p+V((0, -.04, h_-.01)), p+V((0, .02, h_)), .13, None, 12, PAINT, (.16, .09, .04)); cyl(cr, p+V((0, .0, h_)), p+V((0, .03, h_)), .24, .22, 12, PAINT, (.90, .62, .04))
                elif kind == 'pumpkin': (a+b) % 2 == 0 and ell(cr, p+UP*.17, (.26*r, .26*r, .19*r), (.85, .34, .03), 12); [VEG.add(p, (math.cos(t), math.sin(t), 1), UP, .7, .5, 6, tint(LEAF, .9), UP, True) for t in (.4, 2.5, 4.6)]
                else: [VEG.add(p, (math.cos(t), math.sin(t), 0), UP, .62, .62*r, 7, (1, 1, 1), UP, True) for t in (0, 1.57)]
# greenhouse
gx0, gx1, gy0, gy1 = -26.6, -19.6, 209, 226; gc = (gx0+gx1)/2; z = .02; prof = [(gx0, 0), (gx0, 1.6), (gx0+.7, 2.7), (gx0+2, 3.4), (gc, 3.7), (gx1-2, 3.4), (gx1-.7, 2.7), (gx1, 1.6), (gx1, 0)]; b0 = max(gz(gx1, y) for y in (gy0, 217, gy1)); base = gz(gc, 217)
solid(cr, (gx1-.1, gy0, -.2), (gx1+.35, gy1, b0+.35), SOIL, STONE); quad(cr, gx0, gy0, gx1, gy1, base+.05, SOIL, (.62, .54, .44)) if base < .4 else None
for j in range(8):
    y = lerp(gy0, gy1, j/7)
    for a, b in zip(prof, prof[1:]): cyl(cr, (a[0], y, a[1]), (b[0], y, b[1]), .045, None, 6, PAINT, WHT, False)
for a, b in zip(prof, prof[1:]):
    cyl(cr, (b[0], gy0, b[1]), (b[0], gy1, b[1]), .03, None, 5, PAINT, WHT, False); q = [(a[0], gy0, a[1]), (a[0], gy1, a[1]), (b[0], gy1, b[1]), (b[0], gy0, b[1])]; cr.face(q, GLASS); cr.face(q[::-1], GLASS)
for y, s_ in ((gy0, 1), (gy1, -1)):
    for x0, x1 in ((gx0, gc-.8), (gc+.8, gx1)): q = [(x0, y, 0), (x1, y, 0), (x1, y, 1.6 if x1 in (gx0, gx1) else 3.5), (x0, y, 1.6 if x0 == gx0 else 3.5)]; cr.face(q, GLASS); cr.face(q[::-1], GLASS); col.face([(x0, y, -.2), (x1, y, -.2), (x1, y, 3), (x0, y, 3)]); col.face([(x0, y, 3), (x1, y, 3), (x1, y, -.2), (x0, y, -.2)])
    for x in (gc-.8, gc+.8): cyl(cr, (x, y, 0), (x, y, 3.55), .04, None, 6, PAINT, WHT)
    box(cr, (gc, y, 2.75), (1.6, .08, .5), PAINT, (.05, .16, .07)); label(cr, 'TROPICS', .28, (gc, y-s_*.05, 2.75), (s_, 0, 0), WHT)
for x in (gx0, gx1): col.face([(x, gy0, -.2), (x, gy1, -.2), (x, gy1, 3), (x, gy0, 3)]); col.face([(x, gy0, 3), (x, gy1, 3), (x, gy1, -.2), (x, gy0, -.2)])
for x in (gx0+1.0, gx1-1.0):
    solid(cr, (x-.55, gy0+1, 0), (x+.55, gy1-1, .6), PAINT, WHT, .02); quad(cr, x-.48, gy0+1.07, x+.48, gy1-1.07, .605, SOIL, (.30, .20, .13)); box(cr, (x, (gy0+gy1)/2, 2.55), (.12, 14, .08), GROW)
    for i in range(20):
        p = V((x, gy0+1.5+.74*i, .6)); r = R.uniform(.8, 1.2)
        if i % 5 == 2: limb(cr, [p, p+V((.05, 0, .7)), p+V((0, .05, 1.2))], .09, .05, (.55, .50, .38), 7); [VEG.add(p+UP*1.15+V((math.cos(t), math.sin(t), .25))*.42, V((-math.cos(t)*.5, -math.sin(t)*.5, 1)), V((math.cos(t), math.sin(t), .2)), .55, 1.1, 6, tint((.34, .60, .16), 1), UP) for t in [k*.8976 for k in range(7)]]; [ell(cr, p+V((.13*math.cos(k), .13*math.sin(k), .95)), (.035, .035, .10), YEL, 6) for k in range(6)]
        else: [VEG.add(p, (math.cos(t), math.sin(t), .3), UP, .8*r, .85*r, (6, 0, 7)[i % 3], tint((.30, .56, .16) if i % 3 < 2 else (1, 1, 1), 1), UP, True) for t in (0, 1.05, 2.1)]
bed_ = None
# wheat with a scarecrow
WHEAT = Cards(); wx0, wx1, wy0, wy1 = -45.6, -33.4, 236, 262.4; strip(cr, [((wx0+wx1)/2, wy0-.4), ((wx0+wx1)/2, (wy0+wy1)/2), ((wx0+wx1)/2, wy1+.4)], wx1-wx0+.6, SOIL, (.42, .30, .18), .03, 2.)
sc = (-39.4, 247.)
for i in range(int((wy1-wy0)/.52)):
    for j in range(int((wx1-wx0)/.78)):
        x, y = wx0+.4+j*.78+R.uniform(-.12, .12), wy0+.2+i*.52+R.uniform(-.1, .1)
        if math.hypot(x-sc[0], y-sc[1]) < 1.3 or (abs(y-sc[1]) < .7 and x > sc[0]): continue
        WHEAT.add((x, y, gz(x, y)), (R.uniform(-.5, .5), 1, 0), UP, .95, R.uniform(1.0, 1.22), 5, tint((1, .95, .85), R.uniform(.8, 1.05)), UP+V((0, .3, 0)), True)
z = gz(*sc); cyl(cr, (*sc, z), (*sc, z+1.9), .04, None, 6, PAINT, WOOD); cyl(cr, (sc[0]-.85, sc[1], z+1.45), (sc[0]+.85, sc[1], z+1.45), .035, None, 6, PAINT, WOOD); box(cr, (*sc, z+1.2), (.55, .28, .75), CLOTH, ORANGE, .06); [box(cr, (sc[0]+k*.55, sc[1], z+1.42), (.55, .20, .22), CLOTH, ORANGE, .05) for k in (-1, 1)]; ell(cr, (*sc, z+1.88), (.24, .24, .26), WHT, 14); ell(cr, (sc[0]+.09, sc[1], z+1.88), (.19, .18, .18), (.75, .45, .06), 12, FOIL); box(cr, (sc[0]+.17, sc[1], z+1.25), (.10, .34, .30), PAINT, STEEL, .02); label(cr, 'DEREK', .09, (sc[0]+.225, sc[1], z+1.26), (0, 1, 0), BLK); box(col, (*sc, z+.9), (.4, .4, 1.8))
bird(cr, sc[0], sc[1]-.68, z+1.53, 1.2, (.05, .05, .06), (.06, .06, .07), (.25, .25, .25), .8)
# orchard, bees, hens
for i in range(4):
    for x in (-26.2, -21.6): plant_('Apple', x, 238.4+4.1*i, R.uniform(.9, 1.15), trunk=.12)
solid(cr, (-28.0, 243.6, gz(-28, 244)-.1), (-27.2, 244.5, gz(-28, 244)+.4), PAINT, PLANK, .02); [ell(cr, (-27.6+.12*math.cos(k*2.4)*math.sqrt(k/5), 244.05+.13*math.sin(k*2.4)*math.sqrt(k/5), gz(-28, 244)+.42), (.055, .055, .055), (.62, .04, .03), 7) for k in range(16)]
for i in range(3): x, y = -17.2, 243.6+1.5*i; z = gz(x, y); [solid(cr, (x-.27, y-.27, z+.25+.28*k), (x+.27, y+.27, z+.51+.28*k), PAINT, (WHT, YEL, (.55, .72, .80))[i], .015) for k in range(3)]; box(cr, (x, y, z+1.12), (.64, .64, .06), PAINT, STEEL); box(cr, (x-.275, y, z+.30), (.02, .3, .03), PAINT, BLK); [cyl(cr, (x+a*.2, y+b*.2, z-.2), (x+a*.2, y+b*.2, z+.26), .03, None, 5, PAINT, WOOD) for a in (-1, 1) for b in (-1, 1)]
sign(cr, -18.6, 242.2, -1.5708, ('BEES', '40,000 CREW'), YEL and (.55, .32, .03), 1.3)
bees = proto('Bees'); [box(bees, (1.1*math.cos(k*1.7)*(.5+.1*(k % 5)), 1.1*math.sin(k*1.7)*(.5+.1*(k % 4)), .3*math.sin(k*2.3)), (.035, .02, .02), PAINT, (YEL, BLK)[k % 2]) for k in range(22)]; ITEMS.append(('Spin_Y_23_Bees', bees, M.Translation((-17.4, 245.1, gz(-17.4, 245.1)+1.6))))
kx0, kx1, ky0, ky1 = -27.6, -19.4, 255.4, 262.6; z = gz(-24, 259)
for (ax_, ay), (bx_, by_) in zip(((kx0, ky0), (kx1, ky0), (kx1, ky1), (kx0, ky1)), ((kx1, ky0), (kx1, ky1), (kx0, ky1), (kx0, ky0))):
    n = max(1, round(math.hypot(bx_-ax_, by_-ay)/1.6)); P = [V((lerp(ax_, bx_, i/n), lerp(ay, by_, i/n), 0)) for i in range(n+1)]; P = [V((p.x, p.y, gz(p.x, p.y))) for p in P]; [cyl(cr, p-UP*.1, p+UP*1.2, .04, None, 6, PAINT, WOOD) for p in P]
    for a, b in zip(P, P[1:]): [cyl(cr, a+UP*h_, b+UP*h_, .008 if h_ < 1.1 else .025, None, 4, PAINT, STEEL if h_ < 1.1 else WOOD, False) for h_ in (.2, .4, .6, .8, 1.15)]; [cyl(cr, a.lerp(b, k/6), a.lerp(b, k/6)+UP*1.15, .006, None, 3, PAINT, STEEL, False) for k in range(1, 6)]; col.face([a, b, b+UP*1.3, a+UP*1.3]); col.face([a+UP*1.3, b+UP*1.3, b, a])
hy0 = 260.2; [box(cr, (-25.4+a*1.1, hy0+b*.7, z+.3), (.08, .08, .7), PAINT, WOOD) for a in (-1, 1) for b in (-1, 1)]; box(cr, (-25.4, hy0, z+1.2), (2.6, 1.7, 1.2), PAINT, (.60, .10, .06)); box(cr, (-25.0, hy0-.86, z+1.05), (.42, .04, .6), PAINT, BLK); box(cr, (-24.45, hy0-.87, z+1.2), (.4, .04, .4), PAINT, WHT); text(cr, 'EGG DEPARTMENT', .125, (-25.96, hy0-.862, z+1.44), (1, 0, 0), UP, PAINT, WHT, 1)
for sg in (-1, 1): p = [V((-26.9, hy0+sg*1.1, z+1.65)), V((-23.9, hy0+sg*1.1, z+1.65)), V((-23.9, hy0, z+2.45)), V((-26.9, hy0, z+2.45))]; cr.face(p if sg < 0 else p[::-1], PAINT, (.16, .17, .18)); cr.face(p[::-1] if sg < 0 else p, PAINT, WOOD)
[cr.face([(x, hy0-.85, z+1.8), (x, hy0+.85, z+1.8), (x, hy0, z+2.4)][::1 if x > -25 else -1], PAINT, (.60, .10, .06)) for x in (-26.7, -24.1)]
q = [V((-25.2, hy0-.85, z+.78)), V((-24.8, hy0-.85, z+.78)), V((-24.8, hy0-2.2, z+.05)), V((-25.2, hy0-2.2, z+.05))]; cr.face(q[::-1], PAINT, PLANK); cr.face(q, PAINT, PLANK)
for i in range(9): x, y = R.uniform(kx0+.8, kx1-.8), R.uniform(ky0+.7, ky1-3.4); bird(cr, x, y, gz(x, y), R.uniform(0, 6.28), ((.62, .32, .14), WHT, (.20, .14, .10))[i % 3], ((.62, .32, .14), WHT, (.20, .14, .10))[i % 3], YEL, 1.05, True)
# shed, tractor, compost
x, y = -20.6, 229.; z = gz(-22, y); 
def tractor(x, y, a):
    z = gz(x, y); m = M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'); cr.mat(m); col.mat(m); box(cr, (.55, 0, .85), (1.5, .62, .6), PAINT, (.10, .40, .12), .06); box(cr, (-.55, 0, .72), (.9, .9, .3), PAINT, (.10, .40, .12), .04); box(cr, (-.62, 0, 1.0), (.42, .46, .10), CLOTH, BLK, .03); box(cr, (-.84, 0, 1.25), (.08, .46, .42), CLOTH, BLK, .02); cyl(cr, (.0, 0, 1.1), (-.18, 0, 1.38), .02, None, 6, PAINT, BLK); lathe(cr, (-.2, 0, 1.38), [(.17, 0), (.19, .02), (.17, .04)], 14, PAINT, BLK); cyl(cr, (.95, .2, 1.1), (.95, .2, 1.75), .035, None, 8, PAINT, BLK); [box(cr, (1.31, k*.18, .98), (.03, .13, .13), BAY) for k in (-1, 1)]
    for px_, r, w in ((-.62, .62, .34), (1.0, .38, .22)):
        for sg in (-1, 1): c_ = sg*(.62 if r > .5 else .48); cyl(cr, (px_, c_-w/2, r), (px_, c_+w/2, r), r, None, 20, PAINT, BLK); cyl(cr, (px_, c_-w/2-.01, r), (px_, c_+w/2+.01, r), r*.55, None, 14, PAINT, YEL); [box(cr, (px_+math.cos(k*.5236)*r, c_, r+math.sin(k*.5236)*r), (.07, w, .07), PAINT, BLK) for k in range(12)]
    text(cr, 'MOO', .22, (.55, -.313, .86), (1, 0, 0), UP, PAINT, WHT, 1); text(cr, 'MOO', .22, (.55, .313, .86), (-1, 0, 0), UP, PAINT, WHT, 1); cr.mat(M()); box(col, (.2, 0, .7), (2.8, 1.5, 1.4)); col.mat(M())
tractor(-33.6, 229.4, .3)
for i in range(3): x = -45.6+1.35*i; z = 0; [box(cr, (x+k, 262.9 if False else 233.9, .45), (.06, 1.1, .9), PAINT, PLANK) for k in (0, 1.25)]; box(cr, (x+.62, 234.45, .45), (1.25, .06, .9), PAINT, PLANK); box(cr, (x+.62, 233.9, .28+.12*i), (1.2, 1.0, .5+.2*i), SOIL, (.24, .17, .10), .12)
box(col, (-43.6, 234.0, .5), (4.2, 1.2, 1.))
# irrigation heads that turn
spr = proto('Sprinkler'); cyl(spr, (0, 0, 0), (0, 0, .08), .05, None, 8, PAINT, YEL); [cyl(spr, (0, 0, .05), (.26*math.cos(a), .26*math.sin(a), .09), .016, None, 5, PAINT, STEEL) for a in (0, 3.14159)]
for i, (x, y) in enumerate(((-39.3, 212.9), (-39.3, 221.3), (-39.3, 229.8), (-23.9, 242.4), (-23.9, 250.6))): z = gz(x, y); cyl(cr, (x, y, z), (x, y, z+.75), .02, None, 6, PAINT, STEEL); cyl(cr, (x, y, z), (x, y, z+.04), .12, None, 8, PAINT, BLK); ITEMS.append((f'Spin_Y_{34+i}_Sprinkler{i+1}', spr, M.Translation((x, y, z+.75))))

# ------------------------------------------------------------------ SMALL PLANTS
ivy_ = [((-X, YA), (X, YA), (0, 1, 0)), ((X, YB), (-X, YB), (0, -1, 0)), ((-X, YB), (-X, YA), (1, 0, 0)), ((X, YA), (X, YB), (-1, 0, 0))]
for a, b, n in ivy_:
    A, B, n_ = V((*a, 0)), V((*b, 0)), V(n); L = (B-A).length
    for i in range(int(L*4.6*1.15)):
        p = A.lerp(B, R.random()); z = R.uniform(.2, 4.7)**1.0; g = gz(max(-X, min(X, p.x)), max(YA, min(YB, p.y)))
        if n[1] == 1 and abs(abs(p.x)-WX) < 3.0 and z < 4.6 or z < g-.3: continue
        w = R.uniform(1.0, 1.6); IVY.add(p+n_*R.uniform(.08, .35)+UP*z, n_+rdir()*.35, UP, w, w, 3 if i % 4 else 0, tint((.24, .44, .12) if i % 7 else OLIVE, R.uniform(.5, 1.)), n_+UP*.5)
    for i in range(int(L/1.0)): p = A.lerp(B, (i+R.random())/L); IVY.add(p+n_*.45+UP*(4.9), n_+UP*.3, UP, 1.2, 1.0, (4, 0, 7)[i % 3], tint((.42, .66, .18), .95) if i % 3 != 2 else (1, 1, 1), UP); i % 2 or IVY.add(p+n_*.62+UP*3.95, n_, UP, 1.0, 1.7, 3, tint((.36, .58, .16), .9), n_+UP*.4)
BLOCK = [(-45.6, -32.8, 208.8, 229.4), (-27.2, -18.8, 208, 227), (-46.3, -32.7, 235, 263), (kx0, kx1, ky0, ky1), (-46.5, -40.8, 233, 235), (5.2, 9.7, 255.6, 262), (-33.8, -27.4, 233.8, 238.2)]      # the last two are the refuges
def free(x, y, m=.2): e = math.hypot((x-POND[0])/POND[2], (y-POND[1])/POND[3]); return e > 1.10 and off_path(x, y) > m and not any(a-.2 < x < b+.2 and c-.2 < y < d+.2 for a, b, c, d in BLOCK) and not (1 < x < 5.5 and (211 < y < 220.6 or 254.4 < y < 261)) and not any(a-.4 < x < c+.4 and b-.4 < y < d+.4 for a, b, c, d in RISERS) and not (abs(x) < 17.5 and abs(y-TY) < 2.4 and abs(x) > 8.5) and math.hypot(x-bx, y-by) > 3.9 and math.hypot(x-px, y-py) > 1.9 and not (33 < x < 37 and 244 < y < 254.2) and not (hx-2.4 < x < hx+2.4 and hy-1.8 < y < hy+2)
TUFT = {}; quad_ = lambda x, y: TUFT.setdefault((0 if x < -9 else 1 if x < 9 else 2, int(y > 236)), Cards())
def tuft(x, y, h, w, cell, c, n=2, z=None): a = R.uniform(0, 3.14); z = gz(x, y)-.04 if z is None else z; [quad_(x, y).add((x, y, z), (math.cos(a+3.1416*k/n), math.sin(a+3.1416*k/n), 0), UP, w, h, cell, c, UP+rdir()*.15, True) for k in range(n)]
cnt = 0
while cnt < 5200:
    x, y = R.uniform(-X+.4, X-.4), R.uniform(YA+.4, YB-.4)
    if free(x, y): cnt += 1; f = math.sin(x*.42+1.3)*math.sin(y*.37)+.5*math.sin(x*1.1+y*.8); wild = f > .75; tuft(x, y, R.uniform(.5, .8) if wild else R.uniform(.12, .32), R.uniform(.5, .8), 4, tint((.34, .52, .14) if not wild else (.46, .56, .20), R.uniform(.8, 1.1)))
cnt = 0
while cnt < 1050:
    x, y = R.uniform(-19, X-.6), R.uniform(YA+.6, YB-.6)
    if free(x, y) and math.sin(x*.5+.4)*math.sin(y*.45+1.)+.4*math.sin(x*1.3-y) > .35: cnt += 1; tuft(x, y, R.uniform(.45, .75), R.uniform(.6, .9), 7, (1, 1, 1))
for i in range(80): a = R.uniform(0, 6.28); q = R.uniform(.93, 1.05); x, y = POND[0]+9*q*math.cos(a), POND[1]+7*q*math.sin(a); (x < 27 and abs(y-239) < 2.8) or tuft(x, y, R.uniform(.9, 1.7), .8, 4, tint((.36, .50, .16), 1), 2, W0-.3)
for i in range(150):
    x, y = R.uniform(-17, X-1), R.uniform(YA+1, YB-1); edge = min(X-abs(x), y-YA, YB-y)
    if free(x, y, .8) and (edge < 4.5 or abs(x) < 17 and R.random() < .5): plant_(R.choice(('Bush', 'Bush', 'BushLight', 'Rose', 'Fern')), x, y, R.uniform(.7, 1.5))
for i in range(40): x = R.uniform(-17, -31); 
for i in range(26): plant_('Bush' if i % 3 else 'Rose', -MX-1+(-1)**i*0-.5*0, 0, 0.001) if False else None
fly = proto('Butterflies')
for k in range(9): a, r = k*2.2, 1.0+.35*(k % 4); p = V((r*math.cos(a), r*math.sin(a), .25*math.sin(k*1.9))); c_ = ((.95, .55, .08), (.30, .45, .90), WHT)[k % 3]; [(fly.face(f, CLOTH, c_), fly.face(f[::-1], CLOTH, c_)) for sg in (-1, 1) for f in [[p, p+V((.05, sg*.09, .05)), p+V((-.06, sg*.08, .06))]]]
for i, (x, y) in enumerate(((14, 224), (33, 229.5), (11, 256), (-13, 226))): ITEMS.append((f'Spin_Y_{7+2*i}_Butterflies{i+1}', fly, M.Translation((x, y, gz(x, y)+1.2))))
SOCK += [(f'Light_Sun_{i+1}', p) for i, p in enumerate(((SUN, 232, C-4.), (31, 217, 19), (31, 251, 20), (-14, 232, 20), (-34, 218, 18), (-34, 250, 18)))]

import escape; escape.fit('garden', [sh, gr, pk, cr, lf], SOCK)      # doors to the stairs, and the refuges

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for s in (sh, gr, pk, cr, lf): s.fine = (30, 8) if s is lf else (0, 0)
root = add('Garden', None); obs = [add(s.name, mesh(s), root) for s in (sh, gr, pk, cr, lf)]; cache = {}
me = obs[1].data; gm = [i for i, m in enumerate(me.materials) if m.name == 'Grass'][0]; ca = me.color_attributes['Color']; TR = [(m.translation, {'Oak': 6, 'Willow': 4.4, 'Cherry': 3, 'Maple': 4, 'Lime': 4, 'Birch': 2.4, 'Pine': 2.4, 'Fir': 2, 'Apple': 1.6}.get(n, .6)*m.to_scale().x) for n, m in PLACED]; memo = {}
def gcol(co):
    k = (round(co.x, 2), round(co.y, 2))
    if k not in memo:
        x, y = k; d = 1.
        for t, r in TR: q = math.hypot(t.x-x, t.y-y)/r; d = min(d, .56+.44*sm(.35, 1.15, q))
        w = .5+.5*math.sin(x*.21+2)*math.sin(y*.19); p = sm(.0, .9, off_path(x, y)); e = math.hypot((x-POND[0])/POND[2], (y-POND[1])/POND[3]); mud = sm(1.08, .95, e); c = V((lerp(.78, 1.12, w), lerp(.92, 1.06, w), .85)); c = c.lerp(V((1.15, .95, .75)), .5*(1-p)); c = c.lerp(V((.55, .42, .40)), mud); memo[k] = tuple(c*d)
    return memo[k]
for p in me.polygons:
    if p.material_index == gm:
        for li in p.loop_indices: ca.data[li].color = (*gcol(me.vertices[me.loops[li].vertex_index].co), 1)
for n, s, m in ITEMS: cache.get(s.name) or cache.__setitem__(s.name, mesh(s)); add(n, cache[s.name], root, m)
PM = {n: (mesh(s) if s.f else None, k.mesh('Leaves_'+n)) for n, (s, k) in GT.items()}; cnt = {}; leaves = []
for n, m in PLACED:
    cnt[n] = i = cnt.get(n, 0)+1; t, l = PM[n]
    if t: b = add(f'{n}_{i:02d}', t, root, m); leaves.append(add(f'Leaves_{n}_{i:02d}', l, b))
    else: leaves.append(add(f'Leaves_{n}_{i:02d}', l, root, m))
for n, k in [('Ivy', IVY), ('Vegetables', VEG), ('Wheat', WHEAT)]+[(f'Grass_{a}{b}', c) for (a, b), c in TUFT.items()]: leaves.append(add('Leaves_'+n, k.mesh('Leaves_'+n), root))
for n, p in SOCK: add('Socket_'+n, None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6
if not QUICK: bake_ao(obs, [o for o in bpy.data.objects if o.data and o not in obs], 6, 40, .40)
vis = list(bpy.data.objects); tri = lambda q: sum(len(o.data.polygons) for o in q if o.data); print('tris', tri(vis), 'leaves', tri(leaves), 'nodes', len(vis), {o.name: len(o.data.polygons) for o in obs}, cnt)
export(f'{OUT}/interior_garden.glb', vis, export_tangents=True)
croot = add('GardenCollision', None); cs = [croot, add('GardenGround', mesh(col, True), croot)]; export(f'{OUT}/interior_garden_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
json.dump(dict(name='garden', file='interior_garden.glb', collider='interior_garden_collider.glb', min=[-X, -1.5, -YB], max=[X, C, -YA], lights=[]), open(f'{OUT}/hall_garden.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.10, .11, .12, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 15000; l.color = (1, .95, .85); l.shadow_soft_size = 1.; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .4
    e = lambda x, y, h=1.65: (x, y, gz(x, y)+h)
    VW = {'signs': (e(-1.5, 238), (1, 222, 6), 16), 'signc': (e(-1.5, 238), (0, 254, 6), 16), 'riser': (e(-7.2, 209), (-4.5, 220, 7), 16), 'riser2': (e(-5.6, 248.5), (-5.5, 258, 6.5), 16), 'enter': (e(30, 206), (28, 240, 3), 17), 'pond': (e(18.8, 244), (34, 236, 1.5), 17), 'hill': (e(39.5, 256.5), (10, 225, 1), 16), 'ridge': (e(-2.6, 208), (0, 250, 5.5), 16), 'farm': (e(-30, 206.4), (-32, 240, 1.5), 16), 'over': ((-9, 224, 13), (-38, 246, 0), 17), 'tunnel': (e(20, 232.6), (8, 231.8, 2.4), 18), 'high': ((44, 208, 22), (0, 245, 0), 14), 'oak': (e(30.5, 222.5), (38, 216, 4.5), 17), 'hens': (e(-24, 253.3), (-24.6, 261, .9), 20), 'beds': (e(-32.4, 219), (-42, 216, .8), 17), 'glass': (e(-23.1, 207.6), (-23.1, 226, 1.6), 18)}
    VW.update(escape.VIEWS) if len(sys.argv) > 5 else None
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; cam.matrix_local = M.Translation(V(p)) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/gd_{k}.png'; bpy.ops.render.render(write_still=True)
