"""APC 2, the hull after drawing B, by hand with baukasten.py. blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B
NAME = "apc-2-hull"; OUT = "C:/Projekte/machines/renders/hd-parts/apc2/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((1, 0, 1), .42); k.group("hull", mirror=True)
    H = [(-7.68, 5.39, -1.02), (7.60, 5.39, -1.02), (7.45, 5.18, -.44), (-.05, 4.02, 2.70), (-5.60, 4.02, 2.70)]; P = H + [(x, -y, z) for x, y, z in H]
    k.solid(P, [(0, 1, 2, 3, 4), (5, 6, 7, 8, 9), (0, 4, 9, 5), (4, 3, 8, 9), (3, 2, 7, 8), (2, 1, 6, 7), (1, 0, 5, 6)], "red", wl=.06, wh=.07)
    m = -3.14 / 7.5; e = 1.16 / 7.5; Bn = B.Frame((-.05, 0, 2.70), (0, 1, 0), (1, 0, m), (0, 0, 1)); Ro = B.Frame((-.05, 0, 2.70), (0, 1, 0), (1, 0, 0), (0, 0, 1))      # b: x behind the crease
    # upper bonnet and roof: a second layer with a yellow edge that comes to a blunt point
    k.plate(Ro, [(-3.62, -5.35), (3.62, -5.35), (3.62, 0), (-3.62, 0)], .09, "red", h0=-.02, wh=.03)
    k.plate(Bn, [(-3.62, .0), (3.62, .0), (4.18, 4.35), (2.35, 5.72), (-2.35, 5.72), (-4.18, 4.35)], .09, "red", h0=-.02, wh=.03)
    for s in (1, -1): k.plate(Bn, [(s * 4.26, 4.32), (s * 4.26, 4.54), (s * 2.42, 5.94), (0, 5.94), (0, 5.68), (s * 2.33, 5.68), (s * 4.13, 4.30)], .13, "yellow", h0=-.02, wh=.025)
    # black bars over the edge, from the rear over the crease to the yellow edge
    for s in (1, -1):
        def st(x, y, z, w=.46, h=.17): return [(x, s * (y - w), z + h), (x, s * (y + .015), z + h), (x, s * (y + .17), z + h * .25), (x, s * (y + .30), z - .30), (x, s * (y + .06), z - .36), (x, s * (y - w), z - .05)]
        q = 4.42; k.loft([st(-5.74, 4.02, 2.70), st(-.05, 4.02, 2.70), st(-.05 + q, 4.02 + q * e, 2.70 + q * m)], "black", wl=.03, wh=.045)
    # horseshoe: a black field with slats, over the crease
    k.plate(Ro, [(-2.55, -1.75), (2.55, -1.75), (3.05, -1.25), (3.05, 0), (-3.05, 0), (-3.05, -1.25)], .125, "black", h0=.05, wh=.02)
    for s in (1, -1):
        k.plate(Bn, [(s * 1.52, 0), (s * 3.05, 0), (s * 3.18, 2.05), (s * 2.72, 2.85), (s * 2.05, 2.85), (s * 1.52, 2.25)], .125, "black", h0=.05, wh=.02)
        k.plate(Bn, [(s * 1.70, .12), (s * 2.92, .12), (s * 3.02, 2.0), (s * 2.64, 2.68), (s * 2.12, 2.68), (s * 1.70, 2.15)], .130, "hole", h0=.05, low=False, wh=.004)
        for i in range(9):
            b = .16 + i * .275; w = 2.95 if b < 1.9 else 2.95 - (b - 1.9) * .52; w0 = 1.68 if b < 2.1 else 1.68 + (b - 2.1) * .75; k.plate(Bn, [(s * w0, b), (s * w, b), (s * w, b + .15), (s * w0, b + .15)], .175, "gun", h0=.10, taper=.03, wh=.02, low=False)
        for i in range(4): k.rect(Ro, *sorted((s * 1.75, s * 2.85)), -1.35 + i * .32, -1.35 + i * .32 + .16, .170, "gun", h0=.10, taper=.03, wh=.02, low=False)
    k.rect(Ro, -1.42, 1.42, -.62, 0, .16, "red", h0=.05, wh=.03); k.plate(Bn, [(-1.42, 0), (1.42, 0), (1.42, 2.35), (1.02, 2.80), (-1.02, 2.80), (-1.42, 2.35)], .16, "red", h0=.05, wh=.03)
    k.rect(Bn, -.95, .95, .42, 2.35, .20, "red", h0=.10, cut=.28, taper=.04, wh=.03); k.bolts(Bn, [(a, b) for a in (-1.2, 1.2) for b in (.25, 2.2)], r=.065, h=.20)
    # louvre panel before the eye box
    for a0, a1, b0, b1 in ((-1.95, 1.95, 3.60, 3.86), (-1.95, 1.95, 5.08, 5.36), (-1.95, -1.62, 3.60, 5.36), (1.62, 1.95, 3.60, 5.36)): k.rect(Bn, a0, a1, b0, b1, .26, "red", h0=.04, taper=.05, wh=.03)
    k.rect(Bn, -1.66, 1.66, 3.84, 5.10, .10, "hole", h0=.04, wh=.004)
    for i in range(4):
        b = 3.90 + i * .30; p = [Bn(-1.65, b, .22), Bn(1.65, b, .22), Bn(1.65, b + .20, .13), Bn(-1.65, b + .20, .13)]; n = Bn.n * .05; k.loft([[v - n for v in p], p], "gun", wh=.015)
    # lower bonnet: ribs in the middle that run over the nose, plates beside them
    k.rect(Bn, -1.72, 1.72, 6.02, 7.44, .05, "black", h0=-.02, wh=.02)
    rib = ((-.12, 0), (-.10, .15), (.10, .15), (.12, 0))
    for i in range(8):
        a = -1.50 + i * .4286; k.loft([[Bn(a + d, b, h) for d, h in rib] for b in (6.06, 7.40)] + [[(7.60 + h, a + d, -.98) for d, h in rib]], "gun", wh=.025, cap1=False)
    for s in (1, -1):
        k.plate(Bn, [(s * 1.90, 6.12), (s * 2.55, 6.12), (s * 4.45, 4.78), (s * 4.82, 7.25), (s * 1.90, 7.25)], .05, "red", h0=-.02, wh=.025); k.bolts(Bn, [(s * 2.15, 7.0), (s * 4.5, 7.0), (s * 4.32, 5.2)], r=.06, h=.09)
    # nose: lamps in black frames
    V = B.Frame((7.525, 0, -.73), (0, 1, 0), (-.2586, 0, 1), (1, 0, 0))
    for s in (1, -1): k.rect(V, *sorted((s * 3.45, s * 4.80)), -.26, .25, .07, "black", h0=-.03, cut=.06, wh=.025); k.rect(V, *sorted((s * 3.60, s * 4.65)), -.16, .15, .11, "lamp", h0=.02, cut=.05, wh=.03)
    # flanks
    for s in (1, -1):
        F = B.Frame((0, s * 5.39, -1.02), (1, 0, 0), (0, -s * .3675, 1), (0, s, 0)); W = B.Frame((0, s * 5.39, 0), (1, 0, 0), (0, 0, 1), (0, s, 0))
        k.plate(F, [(-5.05, .16), (1.05, .16), (.88, 1.75), (.15, 2.72), (-3.75, 2.72), (-4.95, 1.65)], .05, "red", h0=-.02, wh=.025)
        k.plate(F, [(4.75, .16), (7.1, .16), (7.0, .45), (4.75, 1.40)], .05, "red", h0=-.02, wh=.025); k.plate(F, [(1.35, .16), (4.50, .16), (4.50, 1.50), (2.0, 2.52), (1.15, 1.90)], .03, "red", h0=-.02, wh=.02, low=False)
        k.bolts(F, [(-4.75, .4), (-4.65, 1.6), (.7, .4), (5.0, .4), (5.0, 1.05), (6.6, .4)], r=.06, h=.085)
        for a0, a1, b0, b1 in ((-3.45, .10, 1.88, 2.22), (-3.45, .10, .20, .50), (-3.45, -3.10, .20, 2.22), (-.25, .10, .20, 2.22)): k.rect(F, a0, a1, b0, b1, .30, "black", h0=.0, taper=.06, wh=.04)
        k.rect(F, -3.15, -.20, .45, 1.92, .07, "hole", h0=.0, wh=.004)
        for b in (.55, 1.00, 1.45): p = [F(-3.12, b, .26), F(-.23, b, .26), F(-.23, b + .30, .10), F(-3.12, b + .30, .10)]; n = F.n * .06; k.loft([[v - n for v in p], p], "gun", wh=.02)
        # the skirt wall with its lamps
        def X(z): t = (-1.02 - z) / 1.65; return -7.68 + 1.01 * t, 7.60 - 1.21 * t
        k.loft([[(X(z)[0], s * 5.08, z), (X(z)[1], s * 5.08, z), (X(z)[1], s * 5.39, z), (X(z)[0], s * 5.39, z)] for z in (-2.67, -1.0)], "black", cap1=False, wl=.04, wh=.05)
        k.plate(W, [(X(-1.10)[0] + .12, -1.10), (X(-1.10)[1] - .12, -1.10), (X(-1.92)[1] - .10, -1.92), (X(-1.92)[0] + .10, -1.92)], .05, "black", h0=-.02, wh=.025)
        for i in range(8):
            c = -6.05 + i * 1.72; q = (i - 3.5) * .055; k.plate(W, [(c - .52 + q, -1.30), (c + .52 + q, -1.30), (c + .52 - q, -1.72), (c - .52 - q, -1.72)], .085, "gun", h0=.02, wh=.02); k.plate(W, [(c - .42 + q, -1.37), (c + .42 + q, -1.37), (c + .42 - q, -1.65), (c - .42 - q, -1.65)], .105, "lamp", h0=.04, wh=.02, low=False)
        k.plate(W, [(-2.35, -2.02), (2.55, -2.02), (2.55, -2.52), (-2.35, -2.52)], .07, "red", h0=-.02, taper=.03, wh=.025); k.rect(W, -2.0, 1.2, -2.34, -2.18, .075, "hole", h0=.02, low=False, wh=.004)
        for a in (1.50, 1.90): k.rect(W, a, a + .24, -2.38, -2.15, .09, "black", low=False, wh=.02)
        k.plate(W, [(X(-2.05)[0] + .15, -2.05), (-2.55, -2.05), (-2.55, -2.50), (X(-2.50)[0] + .15, -2.50)], .025, "stripe", h0=-.02, wh=.008); k.plate(W, [(2.75, -2.05), (X(-2.05)[1] - .15, -2.05), (X(-2.50)[1] - .15, -2.50), (2.75, -2.50)], .025, "stripe", h0=-.02, wh=.008)
    # rear wall: three layers, grilles, a black bar
    g = 2.08 / 3.72; R = B.Frame((-7.68, 0, -1.02), (0, 1, 0), (g, 0, 1), (-1, 0, 0)); w = lambda b: 5.30 - .3675 * b
    k.plate(R, [(-w(2.35) + .1, 2.35), (w(2.35) - .1, 2.35), (w(3.55) - .15, 3.55), (-w(3.55) + .15, 3.55)], .07, "red", h0=-.02, wh=.03); k.bolts(R, [(a, 2.62) for a in (-3.7, -2.2, -.75, .75, 2.2, 3.7)], r=.12, h=.15)
    for s in (1, -1): k.plate(R, [(s * .06, .98), (s * (w(.98) - .1), .98), (s * (w(2.25) - .1), 2.25), (s * .06, 2.25)], .05, "red", h0=-.02, wh=.025)
    k.plate(R, [(-w(.18) + .05, .18), (w(.18) - .05, .18), (w(.86) - .05, .86), (-w(.86) + .05, .86)], .10, "black", h0=-.02, wh=.035)
    for s in (1, -1):
        k.rect(R, *sorted((s * 2.10, s * 3.80)), 1.08, 2.16, .10, "gun", h0=0, wh=.02); k.rect(R, *sorted((s * 2.22, s * 3.68)), 1.17, 2.07, .105, "hole", h0=.03, low=False, wh=.004)
        for i in range(6): k.rect(R, *sorted((s * 2.20, s * 3.70)), 1.19 + i * .15, 1.19 + i * .15 + .08, .15, "gun", h0=.06, low=False, wh=.02)
        k.rect(R, *sorted((s * 3.3, s * 4.3)), .34, .70, .14, "lamp", h0=.05, cut=.06, wh=.03)
    # the box between the belts
    X = lambda z: (-7.62 + 1.0 * (-1.0 - z) / 1.7, 7.55 - 1.17 * (-1.0 - z) / 1.7)
    k.loft([[(X(z)[0], -1.92, z), (X(z)[1], -1.92, z), (X(z)[1], 1.92, z), (X(z)[0], 1.92, z)] for z in (-2.70, -.98)], "red", cap1=False, wl=.05, wh=.05)
    for c, sg in ((1, 1.17 / 1.7), (-1, -1.0 / 1.7)):
        J = B.Frame((7.55 if c > 0 else -7.62, 0, -1.0), (0, 1, 0), (sg, 0, 1), (c, 0, 0)); k.plate(J, [(-1.60, -.14), (1.60, -.14), (1.42, -.75), (1.42, -1.60), (-1.42, -1.60), (-1.42, -.75)], .06, "black", h0=-.02, wh=.03)
        k.rect(J, -1.25, 1.25, -.42, -.26, .11, "yellow", h0=.02, wh=.02); k.rect(J, -1.12, 1.12, -1.45, -.62, .10, "gun", h0=.02, cut=.12, wh=.03); k.bolts(J, [(a, b) for a in (-.9, .9) for b in (-1.3, -.78)], r=.07, h=.14)
    k.run(int(A[0]), ext=.14, dist=.30, ao=.7, edge=.05)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hull", [(0, 0, 0)])], OUT + "sicht.png", [(35, 25), (215, 25), (0, 0), (90, 0)], size=900)
