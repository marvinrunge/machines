"""The vortex cannon of the Ballista 3: a turning ring, an arm from its front to the emitter, two horns reaching back round the black ball
(a sprite of the game's), the six flakes about it. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-ballista")
from bk import *
C = 1.405


def beam(a, b, side, w0, w1, h0, h1, f=(0, 1), ext=0.):
    """rings of a beam with cut corners from a to b; side: its width direction; f: from, to along it"""
    a, b, s = V(a), V(b), V(side).normalized(); d = (b - a).normalized(); s = (s - d * s.dot(d)).normalized(); u = d.cross(s)
    return [[a.lerp(b, t) + s * (x * (w0 + (w1 - w0) * t + ext)) + u * (y * (h0 + (h1 - h0) * t + ext)) for x, y in ((-1, -.55), (-.55, -1), (.55, -1), (1, -.55), (1, .55), (.55, 1), (-.55, 1), (-1, .55))] for t in f]


def outer(r, w):
    """the sides of a beam that look towards w, in the order they are joined"""
    c = sum(r, V()) / 8; o = [i for i in range(8) if ((r[i] + r[(i + 1) % 8]) / 2 - c).normalized().dot(V(w).normalized()) > .3]
    return o if o[-1] - o[0] == len(o) - 1 else [i for i in o if i > 3] + [i for i in o if i <= 3]


def build(k):
    k.group("gun", mirror=True); n = 24; P = lambda r, z: [V((C + math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, z)) for i in range(n)]
    k.loft([P(1.0, .24), P(1.0, .36), P(.93, .42), P(.80, .42), P(.76, .48), P(.60, .48), P(.56, .44)], "black", cap0=False, wh=.012)
    F = B.Frame((C, 0, .42), (1, 0, 0), (0, 1, 0), (0, 0, 1)); G = lambda t, r: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
    def seg(r0, r1, t0, t1, h, mat, m=4, **kw): k.plate(F, [G(t0 + (t1 - t0) * i / m, r1) for i in range(m + 1)] + [G(t0 + (t1 - t0) * i / m, r0) for i in range(m, -1, -1)], h, mat, **kw)
    for t in (30, 105, 195, 270): seg(.815, .985, t, t + 60, .030, "red", h0=-.08, wh=.010)
    seg(.815, .985, 168, 192, .035, "yellow", m=2, h0=-.08, wh=.010)
    k.bolts(F, [G(t, .90) for t in (97.5, 262.5)], r=.026, h=.03); k.bolts(F, [G(15 + 30 * i, .68) for i in range(12)], r=.030, h=.085)
    T.grille(k, B.Frame((C, 0, .44), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 0, 0, .50, bars=5, h=.05, n=16)
    tip = V((3.62, 0, 2.03))
    # the arm in front: a shoe on the ring, a dark beam, a red shell on its outside
    k.hull([(x, s * y, z) for s in (1, -1) for x, y, z in ((2.12, .24, .36), (2.50, .20, .30), (2.52, .19, .52), (2.20, .22, .62), (2.38, .16, .74))], "steel", wh=.02)
    L = ((2.30, 0, .50), tip, (0, 1, 0), .135, .085, .11, .075); k.loft(beam(*L), "black", cap0=False, cap1=False, wh=.014); k.mid = V((2.4, 0, 1.6))
    r = beam(*L, f=(.20, .72)); wrap(k, r[0], r[1], outer(r[0], (1, 0, -1)), .024, "red", inset=.004, wh=.010); r = beam(*L, f=(.755, .81)); wrap(k, r[0], r[1], range(8), .026, "yellow", inset=0, wh=.007)
    # the horns: from the emitter back to the flanks of the ball, their ends capped in red
    for s in (1, -1):
        L = (V((1.98, s * 1.13, 1.70)), tip + V((0, s * .04, .02)), (0, 0, 1), .19, .085, .075, .07); k.loft(beam(*L), "black", wh=.014)
        k.loft(beam(*L, f=(-.02, .10), ext=.018), "red", cap1=False, wh=.010); k.loft(beam(*L, f=(.125, .165), ext=.020), "yellow", cap0=False, cap1=False, wh=.007)
        r = beam(*L, f=(.30, .72)); wrap(k, r[0], r[1], outer(r[0], (.45, s * .89, 0)), .024, "red", inset=.004, wh=.010)
    # the emitter: a steel drum with a glowing mouth towards the ball, a dark spike in front
    X = lambda q, x: ringx(q, x, 0, 2.03, 16); k.loft([X(.13, 3.30), X(.19, 3.34), X(.19, 3.44), X(.235, 3.47), X(.235, 3.70), X(.17, 3.76), X(.10, 3.86), X(.012, 4.06)], "steel", wh=.012)
    k.loft([X(.19, 3.50), X(.252, 3.50), X(.252, 3.67), X(.19, 3.67)], "yellow", cap0=False, cap1=False, wh=.008); k.loft([X(.115, 3.31), X(.115, 3.275)], "lamp", cap0=False, wh=.012)
    # the flakes the ball holds
    c = V((1.405, 0, 1.286))
    for q in (((1.730, .538, 2.581), (1.261, .769, 2.485), (1.261, .307, 2.677)), ((1.730, 1.297, 1.822), (1.261, 1.393, 1.590), (1.261, 1.202, 2.053)), ((1.730, 1.297, .748), (1.261, 1.201, .517), (1.261, 1.393, .979))):
        for s in (1, -1): p = [V((x, s * y, z)) for x, y, z in q]; g = sum(p, V()) / 3; d = (g - c).normalized() * .022; k.loft([[v - d for v in p], [v.lerp(g, .16) + d for v in p]], "gun", wh=.008)


run("aggressor-3-ballista-vortex-hand", "vortex", build)
