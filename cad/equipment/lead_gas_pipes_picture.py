"""Picture of the gas pipes of the fore lead hall with the two blower sets, from the same solids as the STEP file (the lead loop itself is left out).   usage: python lead_gas_pipes_picture.py   writes pictures/lead_gas_pipes.png"""
import lead_gas_pipes as GP, lead_gas as G, engine_picture as EP; from kit import *
if __name__ == '__main__':
    L, O, T, V = GP.build('fore'); grp = lambda n, sel, col, mat='steel P91': Part(n, compound([O[k]['parts'][p] for k in O for p in O[k]['parts'] if sel(k, p)]), mat, None, col)
    A = [grp('supply', lambda k, p: p in ('pipe', 'flange', 'reducing flange') and k[1] == 'supply', (.30, .50, .85)), grp('return', lambda k, p: p in ('pipe', 'flange', 'reducing flange') and k[1] == 'ret', (.85, .40, .25)), grp('joints', lambda k, p: p == 'joints', (.95, .80, .20), 'steel 304L'), grp('valves', lambda k, p: p.startswith('valve'), (.25, .65, .35)), Part('ties', compound(T), 'steel S355', None, (.5, .5, .55))]
    A += [Part(n, s, 'steel S355', None, (.62, .62, .62)) for n, s in G.ship_parts() if n.startswith('fore') and 'bottle' not in n and 'line' not in n]
    a = EP.cached(A, .01, .3); EP.shot('lead_gas_pipes', lambda r: EP.put(r, a, EP.at(0, 0, 0)), (95., -395., 30.), (52., -333., -8.), 34)
