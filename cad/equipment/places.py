"""Places of generators and fuel cell modules as the electrical set packs them (elec_sheets.packed) -> places.json. Takes about 40 s; run it again when rooms or ratings change."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
import elec_sheets as S, elec_model as EM
MV = EM.model()['MV']; o = dict(gen_kw=float(MV.gen_kw), gen_kva=float(MV.gen_kva), gen_a=float(MV.gen_amps), xd=MV.xd, epu=float(MV.epu), loss=float(MV.loss), rooms={})
for u, r in {**{f'SSTG-{k}': v for k, v in EM.GEN.items()}, **{f'EPU-{k}': v for k, v in EM.EPU.items()}}.items():
    done, left = S.packed(r); R = S.room(r); assert not left, left; o['rooms'][u] = dict(room=r, z=float(R.deck.z), fp=[[round(float(c), 4) for c in p[:2]] for p in R.fp.exterior.coords[:-1]], door=[[float(c) for c in d['p'][:2]] for d in R.deck.doors if d.get('room') == r], items={q['tag']: dict(kind=q['kind'], w=q['w'], d=q['d'], h=q['h'], c=[round(float(c), 4) for c in q['body'].centroid.coords[0]], n=[round(float(c), 6) for c in q['n'][:2]]) for q in done})
json.dump(o, open(f'{HERE}/places.json', 'w'), indent=1); print({k: (v['room'], v['z'], v['door'], len(v['items'])) for k, v in o['rooms'].items()}, {k: v for k, v in o.items() if k != 'rooms'})
