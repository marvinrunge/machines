"""Mine 3, the frame the beam swings in (node mn3e): one side of riveted dark plate (the other is its mirror image across the beam), the cap over it, and the pump's fixed red barrel."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_bergbau import *
XM = -1.78; L_ = [(-5.85, 4.10), (-4.06, 4.10), (-2.40, 13.60), (-2.02, 15.60), (-3.95, 15.60)]; R_ = [(4.20, 4.10), (5.83, 4.10), (4.44, 15.60), (2.41, 15.60), (3.73, 7.44)]; S_ = [(4.20, 4.60), (3.73, 7.44), (-2.02, 15.60), (-2.57, 12.83)]; T_ = [(-3.95, 15.5), (4.44, 15.5), (3.72, 21.64), (-2.95, 21.64)]


def build(k):
    k.group("seite"); XI, XA = .06, .62
    k.fine = .4
    for q in (L_, R_, S_, T_): d = shrink(q, .05); e = 0 if q is not S_ else .05; k.loft([[P3(XI + e, y, z) for y, z in d], [P3(XA - e, y, z) for y, z in d]], "black", wh=.03, cap0=True)
    A, I = Frame((XA, 0, 0), (0, 1, 0), UP, (1, 0, 0)), Frame((XI, 0, 0), (0, 1, 0), UP, (-1, 0, 0))
    for F, h, bo in ((A, .11, .085), (I, .05, 0)):
        k.fine = 1. if F is A else .45
        for q, zs in ((L_, (4.10, 8.2, 11.9, 15.45)), (R_, (4.10, 7.9, 11.9, 15.45))):
            for a, b in zip(zs, zs[1:]): armour(k, F, cut(q, 1, a, b), h=h, mat="gun", bolts=bo, bolt_in=.30, gap=.045)
        for a, b in ((4.75, 9.0), (9.0, 13.4)): armour(k, F, cut(S_, 1, a, b), h=h - .02, mat="gun", bolts=bo * .9, bolt_in=.30, gap=.06)
    k.fine = 1.; w = lambda z, e: (-3.95 + (z - 15.5) / 6.14 * 1.0) if e < 0 else 4.44 - (z - 15.5) / 6.14 * .72
    armour(k, A, [(w(15.5, -1), 15.5), (w(15.5, 1), 15.5), (w(16.5, 1), 16.5), (w(16.5, -1), 16.5)], h=.11, mat="gun", bolts=.085); armour(k, A, [(w(16.5, -1), 16.5), (-1.72, 16.5), (-1.72, 21.5), (w(21.5, -1), 21.5)], h=.11, mat="gun", bolts=.085); armour(k, A, [(2.0, 16.5), (w(16.5, 1), 16.5), (w(21.5, 1), 21.5), (2.0, 21.5)], h=.11, mat="gun", bolts=.085)
    armour(k, A, [(-1.72, 16.5), (2.0, 16.5), (2.0, 20.35), (-1.72, 20.35)], h=.10, mat="red", bolts=.075, gap=.10); armour(k, A, [(-1.72, 20.35), (2.0, 20.35), (2.0, 21.5), (-1.72, 21.5)], h=.11, mat="gun"); lamp_strip(k, A, -.55, .83, 20.78, 21.08, h=.17)
    k.fine = .55; armour(k, I, T_, h=.05, mat="gun"); k.fine = 1.; k.tube((XI + .1, .46, 18.8), (-.45, .46, 18.8), .62, "steel", n=14, cap0=False, cap1=False, wh=.04); k.tube((XI + .02, .46, 18.8), (XI - .10, .46, 18.8), 1.0, "gun", n=16, cap0=False, wh=.04)
    for q in (L_, R_):      # shoes on the blocks
        a, b = q[0][0], q[1][0]; k.loft([[P3(x, y, z) for x, y in ((.02 - d, a - .14 - d), (.68 + d * .5, a - .14 - d), (.68 + d * .5, b + .14 + d), (.02 - d, b + .14 + d))] for z, d in ((4.08, .10), (4.38, .10), (4.62, .0))], "gun", cap0=False, wh=.05)
        for y in (a + .15, b - .15): bolt(k, Frame((.73, y, 4.24), (0, 1, 0), UP, (1, 0, 0)), 0, 0, .07, 0)
    # ---- the cap over both sides, open towards the beam below; the beam comes as near as .1 to it
    k.group("kappe"); k.fine = .85; y0, y1, xa, xb = -2.97, 3.74, -4.29, .74; r = lambda d, z: [P3(xa + d, y0 + d, z), P3(xb - d, y0 + d, z), P3(xb - d, y1 - d, z), P3(xa + d, y1 - d, z)]
    k.loft([r(.0, 21.62), r(-.04, 21.70), r(-.04, 22.10), r(.18, 22.30)], "gun", wh=.06); T = ebene(0, 0, 22.28)
    for a, b in ((y0 + .25, .38), (.38, y1 - .25)): armour(k, T, [(xa + .25, a), (xb - .25, a), (xb - .25, b), (xa + .25, b)], h=.12, mat="gun", bolts=.085)
    # ---- the pump's barrel on its flange
    k.group("zylinder"); c = (-1.80, -9.46); C = lambda q, z: [P3(c[0] + math.cos(math.tau * i / 20) * q, c[1] + math.sin(math.tau * i / 20) * q, z) for i in range(20)]
    k.loft([C(1.72, 4.05), C(1.72, 4.40), C(1.45, 4.55), C(1.15, 4.62)], "gun", cap0=False, cap1=False, wh=.04); k.loft([C(1.12, 4.5), C(1.12, 9.9)], "red", cap0=False, cap1=False, wh=.03)
    for z in (5.55, 7.65): k.loft([C(1.10, z - .20), C(1.20, z - .15), C(1.20, z + .15), C(1.10, z + .20)], "gun", cap0=False, cap1=False, wh=.03)
    k.loft([C(1.10, 9.55), C(1.30, 9.68), C(1.30, 10.32), C(1.18, 10.47), C(.84, 10.47), C(.84, 9.6)], "gun", cap0=False, cap1=False, wh=.04); k.loft([C(.86, 9.60), C(.86, 9.66)], "hole", cap0=False, wh=.01)
    for i in range(10): a = math.tau * i / 10; bolt(k, ebene(c[0], c[1], 4.40), math.cos(a) * 1.58, math.sin(a) * 1.58, .075, 0)
    pipe(k, [P3(c[0] + 1.0, c[1] + .2, 8.8), P3(c[0] + 1.95, c[1] + .2, 8.8), P3(c[0] + 1.95, c[1] + .2, 4.05)], .20, "gun", n=8, bend=.55, seg=3, rings=((1, .30), (1, .75)), cap=(False, False))


haupt("mine-3-frame-hand", "bau-mine-3/bock", build, kopien={"seite2": ("seite", np.diag([-1, 1, 1]), (2 * XM, 0, 0))})
