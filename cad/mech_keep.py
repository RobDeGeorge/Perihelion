"""Places of outlets and branches as the other sets have built on them: read once from cad/mech_keep.json (made from an issued routes/M.json by freeze()). A new run of another set then does not push ducts about that nobody asked to move"""
import gzip, json, math, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); F = f'{HERE}/mech_keep.json'; _K = {}
AIR = {'s': 'supply air', 'r': 'return air', 'e': 'exhaust air'}
def seen(c):
    """routes of another set as this set was worked out against them: cad/mech_seen.json.gz. A new run of that set then does not move ducts here; the clash check compares with the newest routes. Without the file the newest are taken"""
    if 'seen' not in _S:
        f = f'{HERE}/mech_seen.json.gz'; _S['seen'] = json.load(gzip.open(f, 'rt')) if os.path.exists(f) else {}
    f = f'{HERE}/routes/{c}.json'; return _S['seen'][c] if c in _S['seen'] else json.load(open(f)) if os.path.exists(f) else []
def see(src):
    """src = {set: path of its routes}: writes mech_seen.json.gz"""
    k = ('pts', 'd', 'w', 'h', 'sys', 'tag'); json.dump({c: [{q: r[q] for q in k if q in r} for r in json.load(open(p))] for c, p in src.items()}, gzip.open(f'{HERE}/mech_seen.json.gz', 'wt'), separators=(',', ':'))
_S = {}
def freeze(src):
    """keeps the first point and direction of every level duct piece that leaves a corridor"""
    o = {}
    for r in json.load(open(src)):
        if r['sys'] in AIR.values() and not r['tag'].startswith('TD'):
            a, b = r['pts'][0], r['pts'][-1]
            if len(r['pts']) == 2 and .02 < math.dist(a[:2], b[:2]) < 3.2: o.setdefault(r['sys'][0]+' '+r['tag'], []).append([*a[:2], *b[:2], round(a[2], 3), r['w']])
    json.dump(o, open(F, 'w'), separators=(',', ':')); return len(o)
def load():
    if not _K: _K.update(json.load(open(F)) if os.path.exists(F) else {'-': []})
    return _K
def root(L, q, pt, c, m):
    """True if the supply of the air unit left the corridor at this place and on this side"""
    A = [k for k in load().get('s '+q.u.tag, []) if abs(k[4]-L.z-3.48) < .005]; R_ = [k for k in load().get('r '+q.u.tag, []) if abs(k[4]-L.z-3.48) < .005]
    f = lambda K, s, u: any(math.dist(k[:2], pt(L, s, q.side*u)) < .04 for k in K)
    return bool(A) and f(A, q.s+c+.78*m, .40) and (q.qr < 1 or f(R_, q.s+c-.78*m, .47))
def branch(L, b, q, s, along, pt):
    """s of this branch along the corridor in the issued routes, or None"""
    o = []
    for x0, y0, x1, y1, z, w in load().get(q[0]+' '+f'{b.id}-{q[0].upper()}', []):
        d = np.subtract((x1, y1), (x0, y0)); d = d/np.linalg.norm(d)
        if abs(abs(np.dot(d, b.n))-1) < .02 and abs(w-q[3]) < .03:
            v = along(L, (x0, y0))
            if math.dist(pt(L, v, 0.), (x0, y0)) < .75: o.append(v)
    v = min(o, key=lambda v: abs(v-s), default=None); return v if v is not None and abs(v-s) < 5.05 else None
