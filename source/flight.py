"""The outside of the ship, built the way flight hardware is: everything has a job and a size that follows from it. Import before `from kit import *`: it replaces kit's random armour plates and clutter for the hull build only.
Sources of the numbers: radiator banks from cad/mech_plant.py (sheet M-224), panel pitch from the web frames in cad/basis.py, waste heat of the generators from cad/elec_model.py.
check_outside.py measures the result."""
import math, kit
from kit import V, M, HULL, MECH, GLASS, WHITE, OFF, PALE, GREY, DARK, GUN, lerp, shade, frame, box, cyl, obox, LOD
WEBF = 4.8                                   # m, web frames of the hull (basis.WEB): every shield panel ends on one, because that is where its standoffs are bolted
PANEL = 2*WEBF*(2 if LOD else 1)
RAD, METAL = 17, 18                          # materials: radiator coating, bare engine metal (vertex coloured)
WHITE_PAINT = (.86, .87, .87); BLACK = (.06, .06, .065); NICKEL = (.46, .44, .41); BELL = (.30, .27, .25)
CHECK = (0, 0, 0)                            # stands for `black and white checks`, plate() picks
kit.SCALE[HULL] = 24*WEBF                    # the `skin` texture holds 24 x 24 frame bays

# ------------------------------------------------------------------ SKIN
def cuts(p, q):
    """where a run from p to q is divided: on the web frames if it goes along the ship, else into equal parts"""
    d = q-p; L = d.length
    if abs(d.y) > .8*L:
        lo, hi = sorted((p.y, q.y)); t = [(k*PANEL-p.y)/d.y for k in range(math.ceil(lo/PANEL-1e-6), math.floor(hi/PANEL+1e-6)+1)]
        return [0.]+sorted(k for k in t if 1.2/L < k < 1-1.2/L)+[1.]
    n = max(1, round(L/PANEL)); return [i/n for i in range(n+1)]
def plate(s, p, col=OFF, size=17, h=.9, gre=0, base=DARK, mat=HULL, var=0, paint=None):
    """debris shield: thin panels on standoffs over the pressure hull, all alike, with a gap at every frame"""
    f, a, b, n, la, lb = frame(p)
    if n.length < 1e-6: return
    if LOD == 2 or min(la, lb) < 1.5: c = paint(s.M @ f(.5, .5), col) if paint else col; s.face(p, mat, col if c is CHECK else c); return
    n.normalize(); s.face(p, HULL, DARK); P = [V(x) for x in p]; U = cuts((P[0]+P[3])/2, (P[1]+P[2])/2); W = cuts((P[0]+P[1])/2, (P[3]+P[2])/2); hh = min(h, .6); g = .09
    for u0, u1 in zip(U, U[1:]):
        for iv, (v0, v1) in enumerate(zip(W, W[1:])):
            du, dv = min(g/la, (u1-u0)*.2), min(g/lb, (v1-v0)*.2); c = paint(s.M @ f((u0+u1)/2, (v0+v1)/2), col) if paint else col
            if c is CHECK: c = BLACK if (iv+int((s.M @ f((u0+u1)/2, .5)).y//PANEL)) % 2 else WHITE_PAINT
            q = [f(u0+du, v0+dv), f(u1-du, v0+dv), f(u1-du, v1-dv), f(u0+du, v1-dv)]; t = [k+n*hh for k in q]; s.face(t, mat, c)
            for i in range(4): j = (i+1) % 4; s.face([q[i], q[j], t[j], t[i]], mat, shade(c, .7))
def clutter(*a, **k): return
def machinery(s, p, dens=0, hmax=0, col=GUN):
    """service trough: straight runs of pipe and cable tray, clamped at every second web frame, open for repair from outside"""
    s.face(p, HULL, GREY)
    if LOD: return
    f, a, b, n, la, lb = frame(p); n.normalize(); k = max(1, min(4, int(lb/2.4)))
    if min(la, lb) < 1.5: return
    along = la >= lb; g = f if along else (lambda u, v: f(v, u))
    k = max(1, min(4, int(min(la, lb)/2.4)))
    for i in range(k): v = (i+.5)/k; r = (.45, .3)[i % 2]; cyl(s, g(.01, v)+n*(r+.15), g(.99, v)+n*(r+.15), r, None, 8, METAL, WHITE_PAINT if i % 2 else NICKEL, False)
    U = cuts(g(0, .5), g(1, .5))
    for u in U[1:-1]: c = g(u, .5); d = (g(1, .5)-g(0, .5)).normalized(); obox(s, c, d, n.cross(d), n, .2, min(la, lb)*.42, 1.15, HULL, GREY)
kit.plate, kit.clutter, kit.machinery = plate, clutter, machinery
def marks(*rows):
    """two rows of black and white checks round the hull, for cameras and approaching craft to measure distance and roll by, as on Saturn V. rows: y of the aft edge, a multiple of 9.6"""
    return lambda p, c: CHECK if any(y <= p.y < y+4*WEBF for y in rows) else c

# ------------------------------------------------------------------ RADIATORS
BANK_Z = 35.72                               # surface, from mech_sheets.bank_levels: 1.5 m clear of spine and cargo
BANKS = (('F', 134., -1, 18.), ('A', -176., 1, 7.))      # loop, first edge, direction, panel length; 12 panels each, 90 m wide, top and bottom
def spine_radiators(s, frames):
    """hotel heat, 42 degC ammonia: two banks that face opposite ways, so the sun can only ever be on one. White: gives off heat, takes in little sun"""
    for sz in (1, -1):
        for _, y, d, L in BANKS:
            for i in range(12):
                a = y+d*i*(L+.3); y0, y1 = sorted((a, a+d*L)); n = 1 if LOD == 2 else 9; w = 90./n; gap = .5 if n > 1 else 0
                for j in range(n): x = -45+w*(j+.5); box(s, (x, (y0+y1)/2, sz*(BANK_Z-.12)), (w-gap, L-gap, .24), RAD, WHITE_PAINT)
        if LOD == 2: continue
        for x in (-44, -15, 15, 44): box(s, (x, -21, sz*(BANK_Z-.72)), (.7, 310, .9), HULL, GREY)                      # rails the panels slide on
        for sx in (1, -1):
            for k in (0, 1): cyl(s, (sx*(45.7+k*.8), -176, sz*(BANK_Z-.3)), (sx*(45.7+k*.8), 134, sz*(BANK_Z-.3)), .31, None, 8, METAL, (WHITE_PAINT, NICKEL)[k], True)      # flow and return headers
        for yf in frames:                    # carried by the ring frames, in the gaps between the containers
            box(s, (0, yf, sz*34.1), (90, 1.2, 1.1), HULL, GREY)
            for sx in (1, -1): cyl(s, (sx*31, yf, sz*19), (sx*43, yf, sz*33.7), .5, None, 8, HULL, GREY); cyl(s, (sx*15, yf, sz*32.5), (sx*15, yf, sz*34), .6, None, 8, HULL, GREY)
FIN = dict(y0=-428., y1=-284., z0=94., z1=136., n=15)
def reactor_radiators(s):
    """generator heat: 38.5 MW at about 620 K. One flat wall on the centre line, both faces see only space; the old louvres faced, and heated, each other. Black, because hot radiators gain nothing from being white"""
    w = (FIN['y1']-FIN['y0'])/FIN['n']; z0, z1 = FIN['z0'], FIN['z1']
    box(s, (0, (FIN['y0']+FIN['y1'])/2, 88.6), (7, FIN['y1']-FIN['y0']+3, 9.4), HULL, OFF, 1.)      # pump and valve housing; hot and cold headers on top
    for i in range(FIN['n']): y = FIN['y0']+w*(i+.5); box(s, (0, y, (z0+z1)/2), (.4, w-.35, z1-z0), RAD, BLACK)
    if LOD == 2: return
    for x in (-1.2, 1.2): cyl(s, (x, FIN['y0']-1, 94.1), (x, FIN['y1']+1, 94.1), .75, None, 10, METAL, NICKEL)
    for i in range(0, FIN['n']+1, 3):        # masts and stays carry the 0.5 m/s2 of the main engines and the turns
        y = FIN['y0']+w*i; box(s, (0, y, (92+z1)/2), (1., .7, z1-92+.8), HULL, GREY)
        for sx in (1, -1): cyl(s, (sx*16, y, 84), (sx*.4, y, 116), .32, None, 6, HULL, GREY)

# ------------------------------------------------------------------ ENGINES
def bell(s, x, y, z, r, L):
    """outside of a regeneratively cooled nozzle: powerhead, chamber, flared bell with hoops, two gimbal actuators. The iris inside is the variable throat"""
    P = lambda k, t: (x, y-L*t, z); prof = [(.30, .96), (.45, .90), (.62, .89), (.80, .945), (.92, 1.0), (1., 1.05)]
    cyl(s, (x, y+4, z), P(0, .24), r*.78, r*.80, 32, METAL, GUN); cyl(s, P(0, .24), P(0, .30), r*.80, r*.96, 32, METAL, NICKEL, False)
    for (t0, a), (t1, b) in zip(prof, prof[1:]): cyl(s, P(0, t0), P(0, t1), r*a, r*b, 32, METAL, BELL, False)
    if LOD == 2: return
    for t, a in ((.45, .90), (.62, .89), (.80, .945), (.985, 1.045)): cyl(s, P(0, t-.008), P(0, t+.008), r*a*1.025, None, 32, METAL, NICKEL, False)
    for i in range(3):                       # turbopumps round the powerhead
        a = 2*math.pi*(i+.25)/3; c, q = math.cos(a)*r*.86, math.sin(a)*r*.86; cyl(s, (x+c, y+1, z+q), (x+c, y-L*.2, z+q), r*.13, None, 12, METAL, NICKEL)
    for a in (math.pi*.25, math.pi*.75): c, q = math.cos(a), math.sin(a); cyl(s, (x+c*r*1.04, y+3, z+q*r*1.04), (x+c*r*.92, y-L*.45, z+q*r*.92), r*.035, None, 8, METAL, WHITE_PAINT)

# ------------------------------------------------------------------ CONTROL THRUSTERS
JETS = []                                    # (position, direction): check_outside.py follows their plumes
TILT = math.radians(20)
def pod(s, x, y, z, sx, sz):
    """five jets: two away from the deck side, one outboard, one forward, one aft. All lean outwards so that no plume touches the ship. Four pods above and four below, at the ends of the ship, so any pair turns it without pushing it"""
    o = V((x, y, z)); box(s, o, (4.4, 9, 4), HULL, WHITE_PAINT, .6 if LOD < 2 else 0); c, q = math.cos(TILT), math.sin(TILT)
    for off, d in (((.4, 2, 1.6), (q, 0, c)), ((.4, -2, 1.6), (q, 0, c)), ((1.8, 0, 0), (c, 0, q)), ((.9, 3.9, .9), (q, c, q)), ((.9, -3.9, .9), (q, -c, q))):
        at = o+V((off[0]*sx, off[1], off[2]*sz)); d = V((d[0]*sx, d[1], d[2]*sz)).normalized(); cyl(s, at, at+d*2.2, .45, 1.15, 12, METAL, BELL); JETS.append((at+d*2.3, d))

# ------------------------------------------------------------------ MASTS, DOCKING
def mast(s, x, y, z, h, r=.9, col=GREY):
    """plain tapered pole with two yards of whip antennas and a beacon"""
    cyl(s, (x, y, z), (x, y, z+h), r, r*.35, 10, HULL, WHITE_PAINT); box(s, (x, y, z+h+.3), (.9, .9, .9), kit.RED)
    for k in (.6, .85):
        box(s, (x, y, z+h*k), (h*.2, .3, .3), HULL, GREY)
        for e in (-1, 1): cyl(s, (x+e*h*.095, y, z+h*k), (x+e*h*.095, y, z+h*k+h*.11), .09, None, 5, HULL, GREY)
def dock(s, x, y, z, sx):
    """guide petals and a cross-shaped sighting target round the hatch, as on the International Docking System Standard"""
    if LOD == 2: return
    for i in range(3): a = 2*math.pi*i/3+math.pi/2; cyl(s, (x, y+math.cos(a)*4.4, z+math.sin(a)*4.4), (x+sx*1.6, y+math.cos(a)*3.7, z+math.sin(a)*3.7), .5, .25, 8, METAL, NICKEL)
    box(s, (x+sx*.35, y, z+4.9), (.3, 1.6, .25), HULL, BLACK); box(s, (x+sx*.35, y, z+4.9), (.32, .25, 1.6), HULL, BLACK)
