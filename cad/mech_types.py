"""Room types that basis.py does not know yet get plain values, with a printed warning, so a new plan never stops the M and C sheets. Decks on hold are left out of the set."""
import sys, basis as B
class Types(dict):
    def __missing__(s, k):
        t = next((t for w, t in ((('crop', 'garden', 'grow'), 'Winter garden'), (('chiller', 'plant', 'water', 'pump', 'machine'), 'Plant room'), (('hall', 'muster', 'assembly'), 'Corner lounge'), (('store', 'depot'), 'Stores')) if any(v in k.lower() for v in w) and dict.__contains__(s, t)), 'Workshop' if dict.__contains__(s, 'Workshop') else next(iter(s))); print(f'WARNING room type "{k}" is not in basis.TYPES: values of "{t}" used', file=sys.stderr); s[k] = dict(dict.__getitem__(s, t)); return s[k]
if not isinstance(B.TYPES, Types): B.TYPES = Types(B.TYPES)
def drawn(z, c=None):
    """a part of a deck gets plans when it has rooms, or the lift lobby of deck 29; corridors without rooms are drawn on M-234"""
    from sheet import DK; return z == -24 or any(c is None or c.contains(r.fp.centroid) for r in DK[z].rooms)
def no_plan():
    """what has no plan sheet, for the notes"""
    from sheet import DK, deck_sheets; e = [DK[z].no for z in sorted(DK, reverse=True) if not drawn(z)]; p = [f'the {nm} on deck {DK[z].no}' for _, z, nm, c in deck_sheets('M', 100) if DK[z].no not in e and not drawn(z, c)]; return 'Decks '+', '.join(map(str, e))+(' and '+', '.join(p) if p else '')
HOLD = ()   # deck numbers whose sheets are not drawn while their plan is being changed; () = all
