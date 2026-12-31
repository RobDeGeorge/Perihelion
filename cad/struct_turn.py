"""Slow flat turn of the ship when the field plates have failed: gives weight away from the centre of mass without any power.   run: python struct_turn.py"""
import math, struct_ship as S
def turn(deg, i=1, yn=-420., arm=840., ve=4000.):
    """deg/s; i: 0 light, 1 heavy; answer: centre of mass, m/s2 at y -384, -304, -281 and at the bow, t of propellant to start, kN at each end if it takes 24 h"""
    w = S.W[i]; n = 2*S.MN[i]; M = w.sum()+n; c = (w@S.Y+n*yn)/M; I = w@(S.Y-c)**2+n*(yn-c)**2; o = math.radians(deg); J = I*o/(arm/2); return c, o*o*(c+384), o*o*(c+304), o*o*(c+281), o*o*(500-c), J/ve/1e3, J/86400/2/1e3
if __name__ == '__main__':
    for d in (.3, .4, .6): print(d, [round(float(v), 4) for v in turn(d)])
