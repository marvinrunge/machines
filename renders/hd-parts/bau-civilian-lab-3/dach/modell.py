"""Civilian Lab 3, what lies on top (node lac3e): the shield of lab 1 with ventilator, hoses and yellow bars, built flat once and laid on all four arms (schild), the raised panel on the front arm (tafel). The stepped middle is the piece kern.
The green field under the grating stays the original's part (scrn1), the game scrolls it while the lab works."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-lab-3/dach"; LEN = 12.38


def build(k):
    # ---- x runs down the arm from the middle of the building, z stands on it; 12.38 long, 10.7 wide
    k.group("schild", mirror=True); R = Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), UP); bez = lambda a, c, b, n: [tuple(a[j] * (1 - t) ** 2 + 2 * c[j] * t * (1 - t) + b[j] * t * t for j in (0, 1)) for t in [i / n for i in range(n)]]
    leib(k, [(0, -5.35, 0), (LEN, -5.35, 0), (LEN, 5.35, 0), (0, 5.35, 0)], UP)
    half = [(.12, 4.72)] + bez((2.7, 4.72), (3.2, 3.0), (4.6, 2.75), 5) + bez((4.6, 2.75), (5.4, 2.62), (6.2, 3.15), 4) + bez((6.2, 3.15), (7.4, 3.75), (8.6, 3.0), 5) + bez((8.6, 3.0), (9.9, 2.1), (10.05, 0), 6)      # the shield: broad at the top, a waist, a round belly
    ring = half + [(10.05, 0)] + [(x, -y) for x, y in reversed(half)]; k.plate(R, ring, .26, "red", wh=.05)
    for s in (1, -1):
        a = lambda y0, y1: sorted((s * y0, s * y1)); A = lambda x0, x1, y0, y1, **kw: armour(k, R, [(x0, s * y0), (x1, s * y0), (x1, s * y1), (x0, s * y1)], **kw)
        A(2.9, 10.2, 0 if 0 else 1.6, 4.72, h=.07, mat="black", gap=.0); A(.08, 5.6, 4.72, 5.35, h=.18, gap=.03, bolts=.07); A(5.6, LEN - .05, 4.72, 5.35, h=.18, gap=.03, bolts=.07)
        for x, y in ((4.4, 2.95), (5.6, 3.0), (6.8, 3.55), (8.0, 3.55), (9.2, 2.75)): k.rect(R, x - .12, x + .12, *a(y, 4.55), .17, "yellow", h0=.03, wh=.03)
        for x, y in ((.5, 4.2), (6.9, 2.75), (.5, 1.9), (2.4, 4.2)): bolt(k, R, x, s * y, .085, .26)
    vents(k, R, 10.42, 11.18, -4.35, 4.35, n=15, h=.17, low=False); armour(k, R, [(11.42, -4.72), (LEN - .05, -4.72), (LEN - .05, 4.72), (11.42, 4.72)], h=.18, gap=.03, bolts=.08); armour(k, R, [(10.1, -4.72), (11.42, -4.72), (11.42, 4.72), (10.1, 4.72)], h=.07, mat="black", gap=.0)
    # the calm plate, the intake, the neck, the ventilator
    armour(k, R, [(6.75, -2.05), (9.0, -1.7), (9.0, 1.7), (6.75, 2.05)], h=.40, gap=0, h0=.2, bolts=.09, bolt_in=.32)
    o = lambda d: [(6.62 - d, -1.75 + d), (6.62 - d, 1.75 - d), (6.30, 1.55 - d), (5.55 + d, .75 - d), (5.55 + d, -.75 + d), (6.30, -1.55 + d)]; k.loft([[R(x, y, z) for x, y in o(d)] for z, d in ((.2, 0), (.50, 0), (.64, .13))], "gun", cap0=False, wh=.04); k.rect(R, 5.98, 6.28, -.6, .6, .67, "lamp", h0=.6, wh=.02, low=False)
    k.rect(R, 3.5, 5.6, -.5, .5, .56, "gun", h0=.2, wh=.04); porthole(k, R, 2.35, 0, 1.15, bars=5, h=.32, n=14, on=.26, mat="gun")
    for s in (1, -1): schlauch(k, R, [(5.3, s * .4, .42), (5.2, s * 1.0, .45), (5.0, s * 1.7, .45), (4.3, s * 2.05, .45), (3.7, s * 2.6, .45), (2.9, s * 3.35, .45), (2.0, s * 3.45, .45), (1.45, s * 2.7, .45), (1.75, s * 1.9, .45), (2.1, s * 1.1, .45)], .17, n=6, rings=(1, 3, 6, 8), fein=1)
    # ---- the raised panel: 6.6 by 6.8, metal bezel, one calm red field
    k.group("tafel", mirror=True); a, b = 3.32, 3.40; ringe = lambda d, z: [V((x, y, z)) for x, y in ((-a + d, -b + d), (a - d, -b + d), (a - d, b - d), (-a + d, b - d))]; k.loft([ringe(0, .05), ringe(0, .72), ringe(.12, .84), ringe(.50, .84), ringe(.58, .74)], "extra", cap0=False, cap1=False, wh=.04); k.plate(Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), UP), [(-a + .56, -b + .56), (a - .56, -b + .56), (a - .56, b - .56), (-a + .56, b - .56)], .77, "red", h0=.6, wh=.03)
    [bolt(k, R, x, y, .08, .84) for x in (-a + .31, a - .31) for y in (-b + .31, 0, b - .31)]


main("civilian-lab-3-roof-hand", D, build); w = 180 / math.pi * math.atan2(2.36, 12.18); s = 180 / math.pi * math.atan2(6.32, 13.17); c, q = math.cos(math.radians(w)), math.sin(math.radians(w))
stellen(D, "schild", "v", 0, (6.2, -.13, 9.86), neig=w, scale=(1, 1.25, 1)); stellen(D, "schild", "h", 180, (-6.2, -.13, 9.86), neig=w, scale=(1, 1.25, 1)); [stellen(D, "schild", n, d, (0, y - .13, 9.86), neig=s, scale=(1.18, 1, 1)) for n, d, y in (("r", 90, 7.95), ("l", -90, -7.95))]
stellen(D, "tafel", "v", 0, (6.2 + 6.5 * c + .2 * q, -.13, 9.86 - 6.5 * q + .2 * c), neig=w)
