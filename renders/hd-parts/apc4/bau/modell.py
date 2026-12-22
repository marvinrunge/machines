"""APC 4, the hull after drawing B, by hand with baukasten.py. blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, teile as T
from mathutils import Vector
NAME = "apc-4-hull"; OUT = "C:/Projekte/machines/renders/hd-parts/apc4/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((1, 1, 1), .62); k.group("hull", mirror=True)
    H = [(-5.75, 5.12, -1.98), (8.70, 5.12, -1.98), (9.25, 5.35, -.22), (-.32, 3.0, 3.14), (-2.50, 3.0, 3.14), (-6.05, 5.38, .30)]; P = H + [(x, -y, z) for x, y, z in H]
    k.solid(P, [(0, 1, 2, 5), (5, 2, 3), (5, 3, 4), (6, 7, 8, 11), (11, 8, 9), (11, 9, 10), (0, 1, 7, 6), (1, 2, 8, 7), (2, 3, 9, 8), (3, 4, 10, 9), (4, 5, 11, 10), (5, 0, 6, 11)], "red", wl=.05, wh=.06)
    m = -3.36 / 9.57; e = 2.35 / 9.57; Bn = B.Frame((-.32, 0, 3.14), (0, 1, 0), (1, 0, m), (0, 0, 1)); Ro = B.Frame((-.32, 0, 3.14), (0, 1, 0), (1, 0, 0), (0, 0, 1))
    # roof: a red rim round a black plate
    k.rect(Ro, -2.62, 2.62, -2.05, -.12, .07, "red", h0=-.02, wh=.025); k.rect(Ro, -2.25, 2.25, -1.78, -.40, .10, "black", h0=.02, cut=.10, wh=.025); k.bolts(Ro, [(a, b) for a in (-2.44, 2.44) for b in (-1.85, -1.08, -.32)], r=.06, h=.11)
    # black bars on the edges, all the way to the front
    for s in (1, -1):
        def st(x, y, z, w=.34, h=.15): return [(x, s * (y - w), z + h), (x, s * (y + .02), z + h), (x, s * (y + .15), z + h * .2), (x, s * (y + .24), z - .24), (x, s * (y + .02), z - .30), (x, s * (y - w), z - .05)]
        k.loft([st(-2.56, 3.0, 3.14), st(-.32, 3.0, 3.14), st(9.0, 3.0 + 9.32 * e, 3.14 + 9.32 * m)], "black", wl=.03, wh=.04)
    # the lane: black, a stepped steel edge, a smooth plate down its middle
    k.plate(Bn, [(-1.02, .30), (1.02, .30), (1.02, 3.3), (.86, 3.7), (.86, 7.0), (1.10, 7.5), (1.10, 9.42), (-1.10, 9.42), (-1.10, 7.5), (-.86, 7.0), (-.86, 3.7), (-1.02, 3.3)], .05, "black", h0=-.02, wh=.02)
    k.plate(Bn, [(-.72, .55), (.72, .55), (.72, 3.4), (.56, 3.8), (.56, 7.1), (.78, 7.6), (.78, 9.40), (-.78, 9.40), (-.78, 7.6), (-.56, 7.1), (-.56, 3.8), (-.72, 3.4)], .09, "gun", h0=.02, wh=.02)
    for s in (1, -1):
        for i in range(4): k.rect(Bn, *sorted((s * .60, s * .98)), 2.62 + i * .27, 2.62 + i * .27 + .15, .15, "steel", h0=.03, wh=.03, low=False)
        # rear plate with three blocks, a round intake, a stepped front plate with two lamps
        k.plate(Bn, [(s * 1.12, .30), (s * 2.55, .30), (s * 2.85, 1.0), (s * 2.95, 3.55), (s * 2.45, 4.05), (s * 1.55, 4.05), (s * 1.12, 3.6)], .07, "red", h0=-.02, wh=.03)
        for i in range(3): k.rect(Bn, *sorted((s * 1.32, s * 2.52)), .46 + i * 1.08, .46 + i * 1.08 + .92, .30, "red", h0=.04, taper=.13, wh=.04)
        T.fan(k, Bn, s * 3.32, 4.95, .60, h=.12)
        k.plate(Bn, [(s * 1.22, 4.35), (s * 2.25, 4.35), (s * 2.55, 4.75), (s * 2.55, 5.65), (s * 3.35, 6.35), (s * 3.10, 6.95), (s * 2.45, 6.75), (s * 2.35, 8.55), (s * 1.30, 8.55), (s * 1.30, 7.5), (s * 1.05, 7.0)], .17, "red", h0=-.02, taper=.10, wh=.035)
        k.plate(Bn, [(s * 1.42, 7.70), (s * 2.28, 7.70), (s * 2.28, 8.80), (s * 1.42, 8.80)], .22, "black", h0=0, taper=.05, wh=.03)
        k.rect(Bn, *sorted((s * 1.52, s * 1.80)), 8.20, 8.68, .27, "lamp", h0=.1, wh=.03); k.rect(Bn, *sorted((s * 1.90, s * 2.20)), 8.20, 8.68, .27, "lamp", h0=.1, wh=.03)
        k.plate(Bn, [(s * 2.75, 7.15), (s * 4.72, 7.15), (s * 5.02, 9.25), (s * 2.75, 9.25)], .05, "red", h0=-.02, wh=.025); k.bolts(Bn, [(s * 2.95, 7.4), (s * 4.55, 7.4), (s * 4.8, 9.0), (s * 2.95, 9.0), (s * 1.3, 3.75), (s * 2.7, 3.55)], r=.06, h=.10)
        k.plate(Bn, [(s * 3.05, 1.0), (s * 3.25, 1.0), (s * 3.85, 3.6), (s * 3.15, 3.9)], .05, "red", h0=-.02, wh=.02, low=False)
    # the front: corner plates with lamps, between them a deep black box with a yellow light bar
    V = B.Frame((9.25, 0, -.22), (0, 1, 0), (.3125, 0, 1), (1, 0, 0))
    for s in (1, -1):
        k.rect(V, *sorted((s * 2.85, s * 5.18)), -1.70, -.06, .14, "red", h0=-.02, cut=.05, wh=.03); k.bolts(V, [(s * a, b) for a in (3.05, 4.95) for b in (-1.52, -.24)], r=.06, h=.18)
        k.rect(V, *sorted((s * 3.45, s * 4.80)), -1.30, -.42, .20, "steel", h0=.05, taper=.04, wh=.03); k.rect(V, *sorted((s * 3.58, s * 4.67)), -1.18, -.54, .23, "lamp", h0=.1, wh=.04)
    k.rect(V, -2.80, 2.80, -1.70, -.06, .02, "hole", h0=-.03, wh=.004)
    for a0, a1, b0, b1 in ((-2.85, 2.85, -.26, -.04), (-2.85, 2.85, -1.74, -1.50), (-2.85, -2.62, -1.74, -.04), (2.62, 2.85, -1.74, -.04)): k.rect(V, a0, a1, b0, b1, .17, "black", h0=-.02, taper=.03, wh=.03)
    k.rect(V, -1.75, 1.75, -.98, -.80, .10, "lamp", h0=0, wh=.03)
    for s in (1, -1):
        # upper flank: b runs up the slope, 0 at the belt line
        o = Vector((-6.05, s * 5.38, .30)); u = (Vector((9.25, s * 5.35, -.22)) - o).normalized(); f = Vector((-.32, s * 5.369, .105)); v = (Vector((-.32, s * 3.0, 3.14)) - f).normalized(); F = B.Frame(o, u, v, (0, s, .5))
        k.plate(F, [(.55, .16), (7.75, .16), (7.75, 2.02), (6.75, 2.35), (2.25, 2.35), (.55, .85)], .05, "red", h0=-.02, wh=.025); k.plate(F, [(8.05, .16), (13.9, .16), (8.05, 2.32)], .05, "red", h0=-.02, wh=.025); k.plate(F, [(3.55, 2.60), (6.35, 2.60), (5.75, 3.35), (4.10, 3.35)], .05, "red", h0=-.02, wh=.025, low=False)
        T.slats(k, F, 2.35, 5.95, .42, 1.95, 6, h=.17, frame="black", w=.13, low=True); k.plate(F, [(6.08, .30), (6.95, .30), (7.35, .62), (7.35, 1.72), (6.95, 2.07), (6.08, 2.07)], .14, "gun", h0=0, wh=.03)
        for i in range(3): k.tube(F(6.42, .62 + i * .52, .08), F(6.42, .62 + i * .52, .21), .13, "lamp", n=10, low=False, wh=.02)
        for i in range(2): k.rect(F, 6.80, 7.15, .92 + i * .28, 1.10 + i * .28, .18, "lamp", h0=.05, low=False, wh=.02)
        k.bolts(F, [(.8, .4), (8.3, .4), (8.3, 1.85), (13.0, .32), (10.8, .4)], r=.06, h=.09)
        # lower flank: plates and five vent boxes that lean out at the top
        W = B.Frame((0, s * 5.36, -.10), (1, 0, 0), (0, s * .14, 1), (0, s, 0)); k.rect(W, -5.85, 8.95, -.20, -.03, .05, "red", h0=-.02, low=False, wh=.02); k.rect(W, -5.60, 8.65, -1.80, -.98, .05, "red", h0=-.02, wh=.02, low=False); k.rect(W, -5.70, 8.80, -.92, -.26, .05, "red", h0=-.02, wh=.02, low=False)
        for i in range(8): k.bolts(W, [(-5.35 + i * 1.98, -1.66), (-5.35 + i * 1.98, -.38)], r=.05, h=.08)
        for i, (x, top) in enumerate(((-5.12, .16), (-2.27, .22), (.62, .28), (3.60, .34), (6.45, .40))):
            q = lambda b, d: (x + (-b) * .19 + d, b); O = lambda b: .06 + (top - .02) * (1 + (b + .02) / 1.75) if b > -1.75 else .06
            k.loft([[W(*q(b, d), 0) for d, b in ((0, -.02), (1.62, -.02), (1.62, -1.76), (0, -1.76))], [W(*q(b, d), O(b)) for d, b in ((.0, -.02), (1.62, -.02), (1.62, -1.76), (0, -1.76))]], "black", cap0=False, wl=.02, wh=.035)
            tilt = (top - .02) / 1.75; G = B.Frame(W(x, 0, .04 + top), (1, 0, 0), Vector(W.v) + Vector((-.19, 0, 0)) + W.n * tilt, (0, s, 0)); T.slats(k, G, .20, 1.42, -1.60, -.20, 7, h=.07, mat="gun")
        for x0 in (-5.27, -2.38, .44, 3.46, 6.27): T.hazard(k, (x0, s * 5.08, -1.95), (x0 + 2.33, s * 5.08, -1.95), (x0 + 2.17, s * 5.26, -2.53), (x0 + .16, s * 5.26, -2.53))
        T.hazard(k, (-5.92, s * 5.12, -1.62), (-6.12, s * 5.27, .15), (-7.71, s * 5.87, -.54), (-7.61, s * 5.79, -1.43))
        T.hazard(k, (8.62, s * 2.95, -1.95), (8.62, s * 5.02, -1.95), (8.70, s * 4.88, -2.54), (8.70, s * 3.09, -2.54))
    T.hazard(k, (8.62, -2.86, -1.95), (8.62, 2.86, -1.95), (8.70, 2.72, -2.54), (8.70, -2.72, -2.54))
    # rear: a riveted red slope, black ribs, a black wall with lamps and a red panel
    g = 3.55 / 2.84; R = B.Frame((-6.05, 0, .30), (0, 1, 0), (g / 1.6, 0, 1 / 1.6), (-1, 0, 1)); w = lambda b: 5.38 - 2.38 * b / 4.54
    k.plate(R, [(-w(2.10) + .12, 2.10), (w(2.10) - .12, 2.10), (w(4.40) - .12, 4.40), (-w(4.40) + .12, 4.40)], .07, "red", h0=-.02, wh=.03); k.bolts(R, [(a, 2.32) for a in (-3.7, -2.2, -.75, .75, 2.2, 3.7)] + [(a, 4.18) for a in (-2.6, -1.3, 0, 1.3, 2.6)], r=.07, h=.12)
    k.plate(R, [(-w(.10) + .06, .10), (w(.10) - .06, .10), (w(2.0) - .06, 2.0), (-w(2.0) + .06, 2.0)], .03, "black", h0=-.02, wh=.02)
    for i in range(6):
        b = .16 + i * .305; k.loft([[R(-w(b) + .15, b, .02), R(-w(b) + .15, b + .05, .15), R(-w(b) + .15, b + .17, .15), R(-w(b) + .15, b + .22, .02)], [R(w(b) - .15, b, .02), R(w(b) - .15, b + .05, .15), R(w(b) - .15, b + .17, .15), R(w(b) - .15, b + .22, .02)]], "gun", wh=.025)
    Q = B.Frame((-6.05, 0, .30), (0, 1, 0), (-.1316, 0, 1), (-1, 0, 0)); k.rect(Q, -5.05, 5.05, -2.12, -.08, .06, "black", h0=-.02, cut=.05, wh=.03); k.bolts(Q, [(-4.7 + i * .94, b) for i in range(11) for b in (-1.95, -.25)], r=.055, h=.10)
    k.rect(Q, -1.35, 1.35, -1.75, -.45, .12, "steel", h0=0, taper=.04, wh=.03); k.rect(Q, -1.18, 1.18, -1.58, -.62, .15, "red", h0=.05, wh=.03)
    for s in (1, -1): T.lamp(k, Q, *sorted((s * 2.95, s * 4.45)), -1.45, -.62, h=.17, frame="steel", w=.12)
    k.run(int(A[0]), ext=.16, dist=.34, ao=.7, edge=.05)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hull", [(0, 0, 0)])], OUT + "sicht.png", [(35, 25), (215, 25), (0, 0), (90, 0)], size=900)
