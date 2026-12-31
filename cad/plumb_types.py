"""Room types for the plumbing and fire scripts: every type comes from basis.TYPES. A type that is not there yet takes the values of the nearest known type, with a warning.
HOLD: decks whose plan is being changed. Their sheets are not drawn again; the pages of the last full set stay in the file."""
import json, os, sys
import basis as B
LIKE = ((('first aid',), 'Quarantine room'), (('suit store',), 'Stores'), (('battery', 'switch', 'transformer', 'electric'), 'Electrical room'), (('server', 'computer', 'telecom'), 'Computer room'), (('crop', 'grow', 'hydroponic'), 'Hydroponics'), (('garden',), 'Winter garden'), (('warehouse', 'store', 'depot', 'storage'), 'Deep store'),
        (('wash', 'toilet', 'shower'), 'Washroom'), (('water', 'chiller', 'plant', 'pump', 'machine'), 'Plant room'), (('muster', 'hall', 'assembly', 'lounge'), 'Lounge'), (('cabin',), 'Crew cabin'), (('office', 'control'), 'Office'))      # first match wins
UNKNOWN = {}
class Types(dict):
    def __missing__(s, k):
        t = next((t for w, t in LIKE if any(v in k.lower() for v in w) and t in s), 'Workshop'); UNKNOWN[k] = t
        print(f'WARNING room type "{k}" is not in basis.TYPES: values of "{t}" used', file=sys.stderr); s[k] = dict(s[t]); return s[k]
if not isinstance(B.TYPES, Types): B.TYPES = Types(B.TYPES)
for k_, v_ in (('First aid', 'Quarantine room'), ('Suit store', 'Stores')):          # until set A puts them into basis.TYPES
    if dict.get(B.TYPES, k_) is None: B.TYPES[k_] = dict(B.TYPES[v_], fixtures=dict(B.TYPES[v_]['fixtures']))
B.TYPES['Winter garden']['fixtures'].setdefault('FD', 1)          # beds are watered with a hose: the floor needs a drain
HOLD = ()      # deck numbers; () = draw everything
def held(no, extra=()): n = no.split('-')[1][:3]; return no in extra or (n[0] == '1' and int(n) % 50 in HOLD)
def run(K, d, name, jobs, extra=(), procs=2):
    """sheet.run, but in a full run the held sheets keep their page of the last set"""
    import pymupdf
    fn = f'{K.OUT}/{d}'; keep = {j[0] for j in jobs if HOLD and held(j[0], extra)}; full = not sys.argv[1:]
    if not full or not keep: return K.run(d, name, jobs, procs=procs)
    old = pymupdf.open(stream=open(fn+'.pdf', 'rb').read(), filetype='pdf'); T = {s['no']: s for s in json.load(open(fn+'.json'))['sheets']}; lost = keep-set(T); assert not lost, f'no old page of {sorted(lost)}'
    K.run(d, name, [j for j in jobs if j[0] not in keep], procs=procs); new = pymupdf.open(stream=open(fn+'.pdf', 'rb').read(), filetype='pdf'); J = json.load(open(fn+'.json')); L = sorted([(s['no'], new, s) for s in J['sheets']]+[(n, old, T[n]) for n in keep], key=lambda v: v[0]); o = pymupdf.open(); toc = []
    for i, (n, src, s) in enumerate(L): o.insert_pdf(src, from_page=s['page']-1, to_page=s['page']-1); toc.append([1, f"{n} {s['title']}", i+1])
    J['sheets'] = [dict(s, page=i+1) for i, (n, src, s) in enumerate(L)]; o.set_toc(toc); o.save(fn+'.pdf', garbage=3, deflate=True); json.dump(J, open(fn+'.json', 'w'), separators=(',', ':')); print('sheets of decks', *HOLD, 'not drawn again:', *sorted(keep))
