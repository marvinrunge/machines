"""APC 5, the hull after drawing B, by hand with baukasten.py. blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, teile as T
from mathutils import Vector
NAME = "apc-5-hull"; OUT = "C:/Projekte/machines/renders/hd-parts/apc5/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((1, 1, 1), .46); k.group("hull", mirror=True)
    up = [(-4.32, 3.40, .06), (6.84, 3.38, .0), (-3.03, 2.36, 2.18)]; P = up + [(x, -y, z) for x, y, z in up]
    k.solid(P, [(0, 1, 2), (3, 4, 5), (0, 2, 5, 3), (2, 1, 4, 5), (0, 1, 4, 3)], "black", wl=.03, wh=.04, hide=(4,))
    dn = [(-4.32, 3.36, .0), (6.70, 3.34, -.04), (4.29, 2.80, -1.24), (-3.05, 2.80, -1.24)]; P = dn + [(x, -y, z) for x, y, z in dn]
    k.solid(P, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "red", wl=.03, wh=.04, hide=(2,))
    # the black edge bar round the belt line
    bar = lambda d, z: [(-4.42 - d, -3.42 - d, z), (6.90 + d, -3.40 - d, z - .05), (6.90 + d, 3.40 + d, z - .05), (-4.42 - d, 3.42 + d, z)]
    k.loft([bar(-.12, -.13), bar(.05, -.08), bar(.05, .07), bar(-.10, .14)], "black", cap0=False, cap1=False, wh=.03)
    m = -2.18 / 9.87; e = 1.02 / 9.87; t = B.Frame((-3.03, 0, 2.18), (0, 1, 0), (1, 0, m), (0, 0, 1)); w = lambda b: 2.36 + e * b
    # lane: flat at the rear for the small engine and the eye box, red blocks before them, two yellow rails
    k.rect(t, -.86, .86, .12, 4.20, .06, "gun", h0=-.02, cut=.05, wh=.025)
    for r, (b0, b1) in enumerate(((4.36, 4.98), (5.06, 5.68), (5.76, 6.38), (6.46, 7.05))):
        for s in (1, -1): k.rect(t, *sorted((s * .05, s * .84)), b0, b1, .15 - r * .015, "red", h0=-.02, taper=.05, wh=.03)
    for i in (-1, 0, 1): k.rect(t, i * .22 - .06, i * .22 + .06, 7.20, 8.75, .10, "red", h0=-.02, wh=.025)
    for s in (1, -1):
        k.rect(t, *sorted((s * .42, s * .84)), 7.20, 8.10, .12, "red", h0=-.02, taper=.03, wh=.025); T.lamp(k, t, *sorted((s * .47, s * .80)), 8.28, 8.66, h=.13, w=.06)
        k.loft([[t(s * a, b, h) for a, h in ((.94, -.02), (.94, .17), (1.14, .17), (1.14, -.02))] for b in (.05, 9.30)], "yellow", wl=.02, wh=.025)
        # three groups of bolted plates and a round intake between them
        k.plate(t, [(s * 1.22, .10), (s * (w(.1) - .10), .10), (s * (w(2.9) - .10), 2.90), (s * 1.95, 2.90), (s * 1.75, 3.25), (s * 1.22, 3.25)], .09, "red", h0=-.02, wh=.03)
        k.plate(t, [(s * 1.55, .55), (s * 2.20, .55), (s * 2.35, 2.25), (s * 1.55, 2.25)], .16, "red", h0=.03, taper=.05, wh=.03)
        T.grille(k, t, s * 2.10, 3.92, .60, bars=6, h=.14, sx=1.12)
        k.plate(t, [(s * 1.22, 4.55), (s * 1.62, 4.75), (s * 2.55, 5.15), (s * 2.66, 6.55), (s * 2.05, 9.20), (s * 1.22, 9.20)], .10, "red", h0=-.02, wh=.03); k.rect(t, *sorted((s * 1.22, s * 1.62)), 5.45, 5.75, .16, "red", h0=.05, wh=.025); k.rect(t, *sorted((s * 1.22, s * 1.62)), 5.90, 6.20, .16, "red", h0=.05, wh=.025)
        for i in range(4):
            b = 6.75 + i * .42; a0 = 2.72 - (b - 6.55) * .235; k.plate(t, [(s * a0, b), (s * (w(b) - .10), b), (s * (w(b) - .10), b + .27), (s * (a0 - .06), b + .27)], .10 + .02, "red", h0=-.02, taper=.03, wh=.03)
        k.plate(t, [(s * 2.28, 8.50), (s * 3.10, 8.50), (s * 3.20, 9.20), (s * 2.16, 9.20)], .10, "red", h0=-.02, wh=.03)
        k.bolts(t, [(s * 1.40, .30), (s * 2.18, .30), (s * 2.42, 2.65), (s * 1.40, 3.0), (s * 1.70, .75), (s * 1.70, 2.05), (s * 1.40, 4.90), (s * 2.40, 5.30), (s * 2.45, 6.45), (s * 1.40, 8.95), (s * 1.98, 8.95)], r=.05, h=.13)
        # upper flank, b up the slope
        o = Vector((-4.32, s * 3.40, .06)); u = (Vector((6.84, s * 3.38, 0)) - o).normalized(); f = o + u * 1.29; v = (Vector((-3.03, s * 2.36, 2.18)) - f).normalized(); F = B.Frame(o, u, v, (0, s, .5)); top = lambda a: 2.36 * (1 - (a - 1.29) / 9.87)
        k.plate(F, [(.42, .18), (2.55, .18), (2.55, top(2.55) - .10), (1.40, 2.20), (1.22, 2.0)], .08, "red", h0=-.02, wh=.03); k.plate(F, [(2.45, .28), (4.05, .28), (4.05, top(4.05) - .10), (2.45, top(2.45) - .16)], .14, "red", h0=-.02, wh=.03)
        k.plate(F, [(4.35, .18), (6.10, .18), (7.05, .55), (7.05, top(7.05) - .12), (4.35, top(4.35) - .12)], .08, "red", h0=-.02, wh=.03)
        for i in range(4): a = 7.35 + i * .42; k.plate(F, [(a, .18), (a + .25, .18), (a + .25, top(a + .25) - .10), (a, top(a) - .10)], .09, "red", h0=-.02, wh=.025)
        k.plate(F, [(9.05, .16), (10.35, .16), (9.05, top(9.05) - .10)], .08, "red", h0=-.02, wh=.025); k.bolts(F, [(.85, .4), (2.62, .48), (3.88, .48), (2.62, 1.75), (3.88, 1.42), (4.55, .4), (5.9, .4), (4.55, 1.35)], r=.05, h=.17)
        # lower flank: slats and riveted plates
        g = .56 / 1.24; W = B.Frame((0, s * 3.36, 0), (1, 0, 0), (0, s * .4124, .911), (0, s, -.3))
        T.slats(k, W, -2.55, 1.85, -.86, -.26, 4, h=.09); k.plate(W, [(-3.75, -.24), (-2.70, -.24), (-2.70, -.92), (-3.15, -.92)], .05, "red", h0=-.02, wh=.02); k.plate(W, [(2.0, -.24), (5.65, -.24), (4.45, -.92), (2.0, -.92)], .05, "red", h0=-.02, wh=.02)
        k.rect(W, -2.95, 4.25, -1.26, -.98, .04, "red", h0=-.02, low=False, wh=.02); k.bolts(W, [(-2.75 + i * .52, -1.12) for i in range(14)], r=.04, h=.07)
        for x0 in (-3.02, -.58, 1.92): T.hazard(k, (x0, s * 2.80, -1.21), (x0 + 2.32, s * 2.80, -1.21), (x0 + 2.18, s * 3.18, -1.74), (x0 + .14, s * 3.18, -1.74), th=.05)
        T.hazard(k, (-3.09, s * 2.34, 2.12), (-3.75, s * 2.86, 1.12), (-4.47, s * 3.30, 2.22), (-4.14, s * 3.05, 2.73), th=.05)
        T.hazard(k, (-3.78, s * 2.88, 1.10), (-4.40, s * 3.38, .10), (-4.83, s * 4.15, 1.16), (-4.51, s * 3.90, 1.67), th=.05)
        T.hazard(k, (-4.38, s * 3.38, -.05), (-3.10, s * 2.82, -1.17), (-3.80, s * 3.56, -1.50), (-4.43, s * 3.83, -.94), th=.05)
        T.hazard(k, (-3.06, s * .06, 2.18), (-3.06, s * 2.30, 2.18), (-3.58, s * 2.16, 2.53), (-3.58, s * .20, 2.53), th=.05)
    # rear: black ribs with yellow lips, two lamps
    h = 2.49; R = B.Frame((-4.32, 0, .06), (0, 1, 0), (1.29 / h, 0, 2.12 / h), (-1, 0, .5)); q = lambda b: 3.40 - 1.04 * b / h
    for i in range(6):
        b = .20 + i * .375; c = q(b + .3) - .12; k.loft([[R(x, b, .0), R(x, b, .17), R(x, b + .10, .17), R(x, b + .33, .04), R(x, b + .33, 0)] for x in (-c, c)], "black", wh=.02); k.loft([[R(x, b - .015, .10), R(x, b - .015, .185), R(x, b + .055, .185), R(x, b + .055, .10)] for x in (-c + .02, c - .02)], "yellow" if i % 2 else "lamp", wh=.012)
    for s in (1, -1): T.lamp(k, R, *sorted((s * 1.55, s * 2.45)), .52, 1.00, h=.26, frame="gun", w=.09)
    # under the rear edge: three nozzles; under the nose: a grille and two slanted lamps
    U = B.Frame((-4.32, 0, 0), (0, 1, 0), (.7156, 0, -.6985), (-1, 0, -1)); X = B.Frame((6.70, 0, -.04), (0, 1, 0), (-.895, 0, -.446), (1, 0, -1)); L = 2.69
    for y in (-1.75, 0, 1.75): p = lambda r, d: [U(y + r * B.math.cos(B.math.pi * i / 8), .95 + r * B.math.sin(B.math.pi * i / 8), d) for i in range(16)]; k.loft([p(.62, -.02), p(.56, .30), p(.47, .30), p(.42, .05)], "gun", cap0=False, cap1=False, wh=.02); k.loft([p(.46, 0), p(.46, .06)], "hole", cap0=False, wh=.004)
    k.plate(X, [(-1.62, 1.10), (-1.25, .52), (1.25, .52), (1.62, 1.10), (1.62, 2.10), (1.25, 2.52), (-1.25, 2.52), (-1.62, 2.10)], .05, "hole", h0=-.02, wh=.01)
    for i in range(6): a = -1.15 + i * .46; b0 = .60 if abs(a) < 1.0 else .74; k.rect(X, a - .13, a + .13, b0, 3.02 - b0, .14, "gun", h0=0, taper=.03, wh=.03)
    for s in (1, -1):
        k.plate(X, [(s * 1.75, .30), (s * 3.12, .30), (s * 2.72, 2.40), (s * 1.78, 2.40)], .04, "red", h0=-.02, wh=.02, low=False)
        k.plate(X, [(s * 2.48, .42), (s * 2.98, .42), (s * 2.40, 1.90), (s * 2.18, 1.90)], .10, "gun", h0=0, wh=.02); k.plate(X, [(s * 2.56, .52), (s * 2.86, .52), (s * 2.38, 1.76), (s * 2.27, 1.76)], .13, "lamp", h0=.03, wh=.02, low=False)
    k.run(int(A[0]), ext=.13, dist=.28, ao=.5, edge=.04)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hull", [(0, 0, 0)])], OUT + "sicht.png", [(35, 25), (215, 25), (0, 0), (90, 0)], size=900)
