"""Mine 1, what stands still (node mn1e): the striped base, the two machine houses, the A-frames with the bearings, the post the pump runs on."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_bergbau import *
X0, X1, Y, ZB = -4.93, 5.27, 4.33, 1.39; U0, U1, UY = -5.44, 5.78, 4.77; AX, AZ = .17, 13.67      # base: top, foot; the arm's axle


def build(k):
    k.group("basis", mirror=True); k.stripe = ((1, 1, 1), 1.25)
    # ---- the base: four sloping striped sides between a foot and a rim
    o = [P3(X0, -Y, ZB), P3(X1, -Y, ZB), P3(X1, Y, ZB), P3(X0, Y, ZB)]; u = [P3(U0, -UY, 0), P3(U1, -UY, 0), P3(U1, UY, 0), P3(U0, UY, 0)]
    for i, n in enumerate(((0, -1, .3), (1, 0, .3), (0, 1, .3), (-1, 0, .3))):
        j = (i + 1) % 4; k.fine = .35; face(k, [u[i], u[j], o[j], o[i]], n); k.fine = 1.; F, q, H = wall(u[i], u[j], o[j], o[i], n); L = (u[j] - u[i]).length; m = 4 if L > 10 else 2
        k.plate(F, cut(q, 1, .0, .30), .16, "gun", h0=-.03, wh=.04); q = cut(q, 1, .33, H - .20); cuts = [None, *[L * (-.5 + t / m) for t in range(1, m)], None]
        for a, b in zip(cuts, cuts[1:]):
            p = cut(q, 0, None if a is None else a + .09, None if b is None else b - .09); k.plate(F, p, .13, "stripe", h0=-.03, wh=.04)
            for x, y in shrink(p, .24): bolt(k, F, x, y, .07, .13)
        edge_beam(k, o[i], o[j], .14, "gun", out=UP)
    k.fine = .35; face(k, o, UP); k.fine = 1.; T = ebene(0, 0, ZB)
    # ---- the deck: great plates, in the middle the machinery under gratings
    armour(k, T, [(2.95, -2.1), (X1 - .1, -2.1), (X1 - .1, 2.1), (2.95, 2.1)], h=.12, bolts=.075); armour(k, T, [(X0 + .1, -2.1), (-2.95, -2.1), (-2.95, 2.1), (X0 + .1, 2.1)], h=.12, bolts=.075)
    for s in (1, -1):
        for a, b in ((X0 + .1, -1.4), (-1.4, 1.9), (1.9, X1 - .1)): armour(k, T, [(a, s * 2.1), (b, s * 2.1), (b, s * (Y - .1)), (a, s * (Y - .1))], h=.12, bolts=.075)
    vents(k, T, 1.45, 2.75, -1.75, 1.75, n=9, h=.22); vents(k, T, -2.75, -1.10, -1.75, 1.75, n=9, h=.22)
    # ---- the gland the pump slides through, two pipes from it into the deck, the steel post inside
    R = lambda r, z: [P3(.15 + math.cos(math.tau * i / 16) * r, math.sin(math.tau * i / 16) * r, z) for i in range(16)]
    k.loft([R(1.30, ZB - .02), R(1.30, ZB + .20), R(1.10, ZB + .30), R(1.10, ZB + .48), R(1.02, ZB + .56), R(.79, ZB + .56), R(.79, ZB + .05)], "gun", cap0=False, cap1=False, wh=.03); k.loft([R(.85, ZB + .02), R(.85, ZB + .08)], "hole", cap0=False, wh=.01)
    for i in range(8): a = math.tau * (i + .5) / 8; bolt(k, ebene(.15, 0, ZB), math.cos(a) * 1.2, math.sin(a) * 1.2, .06, .20)
    k.tube((.15, 0, ZB), (.15, 0, 9.68), .33, "steel", n=12, cap0=False, wh=.05)
    for s in (1, -1):
        for x in (-.28, .28): pipe(k, [P3(.15 + x, s * .95, ZB + .30), P3(.15 + x, s * 1.62, ZB + .74), P3(.15 + x, s * 2.55, ZB + .74), P3(.15 + x, s * 2.55, ZB + .05)], .16, "gun", n=8, bend=.42, seg=2, rings=((1, .5), (2, .72)), cap=(False, False))
        y0, y1 = sorted((s * 2.19, s * 2.91)); k.rect(T, -.55, .85, y0, y1, .24, "gun", h0=.05, cut=.12, wh=.04)
    # ---- the machine houses at the front corners
    kiste(k, 4.23, 6.87, 3.45, 6.09, (2.42, 2.93), 4.03, gitter=("rechts",), licht="vorn")
    pipe(k, [P3(4.9, 3.6, 3.35), P3(4.9, 2.95, 3.35), P3(4.9, 2.95, ZB + .05)], .17, "gun", n=8, bend=.4, seg=2, rings=((1, .30), (1, .8)), cap=(False, False)); k.rect(T, 4.58, 5.12, 2.66, 3.24, .22, "gun", h0=.05, cut=.1, wh=.04)
    # ---- the A-frames: two legs a side, a cross tie, the bearing on top
    yi = lambda z: 1.98 + (1.50 - 1.98) * (z - 11.75) / 3.6; ya = lambda z: 2.56 + (1.86 - 2.56) * (z - 11.75) / 3.6; prof = [(-.98, 11.75), (1.32, 11.75), (1.02, 13.25), (.62, 15.36), (-.28, 15.36), (-.68, 13.25)]
    for s in (1, -1):
        for f, h in ((3.52, .60), (-3.22, -.26)): bein(k, (f, s * 3.76, ZB + .12), (h, s * 2.18, 12.5), (.37, .36), (.36, .30))
        t = (6.7 - 1.5) / 11.0; y = 3.76 - 1.58 * t; stab(k, (-3.22 + 2.96 * t, s * y, 6.7), (3.52 - 2.92 * t, s * y, 6.7), UP, (0, 1, 0), (.26, .22), (.26, .22), "gun", cap0=False, cap1=False)
        k.loft([[P3(x, s * yi(z), z) for x, z in prof], [P3(x, s * ya(z), z) for x, z in prof]], "gun", wh=.07); v = V((0, -s * .19, 1)).normalized()
        nabe(k, Frame((AX, s * (ya(AZ) + .02), AZ), (1, 0, 0), v, (0, s, .19)), .62, .26); lamp_strip(k, Frame((AX, s * ya(12.35), 12.35), (1, 0, 0), v, (0, s, .19)), -.34, .34, -.13, .13, h=.12, w=.09)
    k.tube((AX, -1.75, AZ), (AX, 1.75, AZ), .34, "steel", n=12, cap0=False, cap1=False, wh=.02)


haupt("mine-1-base-hand", "bau-mine-1/basis", build, dreh=DREH)
