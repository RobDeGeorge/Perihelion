"""Orders on the wall that hold for the whole ship: the lead loops (bridge and reactor control), the pods in a turn, the balance of the cargo. Words from cad/schedules/A_model_changes.csv, A141 to A162."""
from interior_kit import *
UP = V((0, 0, 1)); SIGNRED = (.55, .05, .03); SIGNBLUE = (.05, .09, .16)
def notice(s, o, right, w, h, lines, bg, lead):
    """board with the middle of its back at o; lines: (words, size[, colour]) from the top, None leaves a line empty"""
    o, right = V(o), V(right); n = right.cross(UP); obox(s, o+n*.004, right, UP, n, w/2+.015, h/2+.015, .012, PAINT, STEEL); obox(s, o+n*.010, right, UP, n, w/2, h/2, .012, PAINT, bg); z = h/2-lead*.62
    for q in lines:
        if q: text(s, q[0], min(q[1], .92*w/len(q[0])*1.45), o+n*.0235+UP*z, right, UP, PAINT, q[2] if len(q) > 2 else WHT, 2)
        z -= lead
def lead_loops(s, o, right):      # the second part, in yellow, is the limit of the relief valves (set M)
    notice(s, o, right, .60, .40, [('LEAD LOOPS WITHOUT A RESTART', .030, YEL), ('DUMP THE LEAD BY DAY 10,', .030), ('SOONER IF A PIPE GETS COLD.', .030), ('THEN TURN THE SHIP,', .030), ('BEFORE DAY 12.', .030), ('RELIEF VALVES PROTECT THE', .026, YEL), ('SHIELD TANK FOR A DAY OR TWO', .026, YEL), ('WITHOUT GRAVITY, NOT LONGER', .026, YEL)], SIGNRED, .0475)
def balance(s, o, right): notice(s, o, right, .60, .40, [('PORT AND', .05), ('STARBOARD', .05), ('THE SAME.', .05), ('DIFFERENCE AT', .05, YEL), ('MOST 250,000 t m', .05, YEL)], SIGNBLUE, .076)
def turning(s, o, right, to, left):
    """beside the door of a pod room whose pods do not leave free in a turn: red lamp with its own battery and gyro, below it the way to the nearest other room"""
    o, right = V(o), V(right); n = right.cross(UP); notice(s, o, right, .60, .30, [('DO NOT USE', .05, YEL), ('WHILE THE SHIP', .05), ('IS TURNING', .05), ('THIS WAY', .05)], SIGNRED, .070)
    obox(s, o+UP*.215, right, UP, n, .30, .035, .05, PAINT, GUN); obox(s, o+UP*.215+n*.05, right, UP, n, .24, .02, .012, RED, OFF); notice(s, o-UP*.235, right, .60, .12, [('PODS '+to, .05)], (.03, .30, .14), .092)
    k = -1 if left else 1; q = o-UP*.235+n*.0235+right*k*.255; f = [q+right*k*.03, q-right*k*.02+UP*.035, q-right*k*.02-UP*.035]; s.face(f if (f[1]-f[0]).cross(f[2]-f[0]).dot(n) > 0 else f[::-1], PAINT, WHT)
