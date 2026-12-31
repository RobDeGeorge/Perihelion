"""No tag twice: reads the tags of plumbing and fire protection and those in the schedules of all other sets.   usage: python plumb_tags.py"""
import csv, glob, json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
COLS = {'tag', 'Tag', 'tags', 'Panel', 'Board', 'Door', 'address', 'valve set', 'system', 'Feeder'}
SET = lambda f: 'M' if f.startswith(('mech_', 'loads_M')) else f[6] if f.startswith('loads_') else f[0]
SKIP = ('points_', 'open_', 'C_points', 'C_valves', 'C_alarms', 'C_room', 'E_motors', 'E_fire_pumps', 'E_circuits', 'clash', 'steel', 'P_pipes', 'F_zones', 'P_fixtures')
PAT = re.compile(r'^[A-Z]{1,5}-\d\d[A-Z]*\d*(?:-[\w/]+)*$')
def spread(t):
    """'SF-03-1A to D', 'EVS-29-1 to 4' -> every tag"""
    m = re.match(r'^(.*?)(\d+|[A-Z]) to (\d+|[A-Z])$', t.strip())
    if not m: return [t.strip()]
    a, x, y = m.groups(); return [a+(chr(k) if x.isalpha() else str(k)) for k in range(ord(x) if x.isalpha() else int(x), (ord(y) if y.isalpha() else int(y))+1)] if x.isalpha() == y.isalpha() else [t.strip()]
def tags():
    """{tag: {set: [files]}} out of schedules/*.csv"""
    out = collections.defaultdict(lambda: collections.defaultdict(set))
    for p in sorted(glob.glob(f'{HERE}/schedules/*.csv')):
        f = os.path.basename(p)
        if f.startswith(SKIP) or f.startswith('A_rooms') or f == 'F_steel_coat.csv': continue          # the coat list names machines of set P, it gives no tags
        R_ = list(csv.reader(open(p)))
        if not R_ or R_[0][0] not in COLS: continue
        for r in R_[1:]:
            for t in spread(r[0]) if r else ():
                if PAT.match(t): out[t][SET(f)].add(f)
    return out
def zones():
    """deluge zones, monitors, hose stations on the sheets F-2xx: {tag: sheets}"""
    import pymupdf
    f = f'{HERE}/pdf/F'; out = collections.defaultdict(set)
    if os.path.exists(f+'.pdf'):
        D = pymupdf.open(f+'.pdf')
        for s in json.load(open(f+'.json'))['sheets']:
            if s['no'].startswith('F-2'): [out[t].add(s['no']) for t in re.findall(r'\bDZ-\d\d-\d+\b', D[s['page']-1].get_text())]
    return out
def double():
    """tags of plumbing or fire protection that another set, or the other of the two, also uses"""
    return sorted((t, *sorted(S)) for t, S in tags().items() if len(S) > 1 and set(S) & {'P', 'F'} and not (t.startswith('FACP') and set(S) <= {'E', 'F'}) and not (t.startswith('DWT-22-') and set(S) <= {'E', 'P'}))+sorted((t, *sorted(S)) for t, S in zones().items() if len(S) > 1)
if __name__ == '__main__':
    T = tags(); D = double(); print('tags read:', len(T), 'sets:', sorted({k for v in T.values() for k in v})); print('double:', len(D)); [print(*d) for d in D[:60]]
