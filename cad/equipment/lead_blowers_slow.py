"""Emergency blowers of the lead loops at 70 % speed for one hour, with a bad board inside: how far the steel warms. Same slice of wall as lead_shell_cooling.py; at the place where the gas leaves the steel gives its heat over film and wall as in lead_insulation.hot().
First order; an engineer has to check it.   usage: python lead_blowers_slow.py"""
import numpy as np, lead_insulation as LI, lead_shell_cooling as SC
SC.KW = .034; DT = 20.
def state(i, kb, m, cool):
    """gas at the end of its way and conductance steel to gas, for each wall; `cool` K taken off the lead"""
    d = LI.bay(i, kb, .034, 640., m)[3]; o = []; SC.KW = .034
    for n, r, c, T, *L in LI.LEN:
        w = SC.W(r, c, SC.KF if n[:3] == 'gas' else None); T = max(T-cool, 700.); s, q, _ = LI.hot(w, T, 640., d, kb); o.append((n, w, T, 640.+d, q/(s-640.-d), s))
    return o
def hour(kb, i, m, cool, start, slow=.7, hours=1.):
    """warming of the steel of each wall after `hours` at slow speed, and in the end if it stayed so"""
    o = []
    for (n, w, T, g1, U1, s1), (_, _, _, g2, U2, s2) in zip(state(i, kb, m, cool), state(i, kb, m*slow, cool)):
        V, G, Gi, Go, t = SC.matrix(w, kb); N = len(V); js = np.where(t == 2)[0][-1]; A = np.zeros((N, N))
        for k in range(N-1): A[k, k] += G[k]; A[k, k+1] -= G[k]; A[k+1, k+1] += G[k]; A[k+1, k] -= G[k]
        A[0, 0] += Gi; A[-1, -1] += Go
        def sys(U, g): B = A.copy(); B[js, js] += U; b = np.zeros(N); b[0] = Gi*T; b[-1] = Go*300.; b[js] += U*g; return B, b
        x = np.linalg.solve(*sys(U1, g1)); B, b = sys(U2, g2); M = np.linalg.inv(np.diag(V/DT)+B); x0 = x[js]
        for _ in range(int(hours*3600/DT)): x = M@(V/DT*x+b)
        o.append((n, x0, x[js]-x0, np.linalg.solve(B, b)[js]-x0))
    return o
if __name__ == '__main__':
    for kb in (.20, .275, .35):
        for i, b in enumerate(('fore', 'aft')):
            for two in (1, 2):
                for cool, what in ((0., 'lead as in service'), (200., 'lead 200 K colder')):
                    print(f'board {kb}, {b}, {two} blower(s) of {LI.MB[i]:.0f} kg/s, {what}: '+'; '.join(f'{n} {a:.0f} +{d:.0f} (end +{e:.0f})' for n, a, d, e in hour(kb, i, two*LI.MB[i], cool, None)))
