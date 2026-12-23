"""Resource Carrier 2, the hull, modelled by hand with baukasten.py: a black core with a bolted rim and roof frame, three red plates to a
face between dark riveted straps, triangle lamps, warning stripes along the sides and a grille in the keel.
blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B
NAME = "resource-carrier-2-hull"; OUT = "C:/Projekte/machines/renders/hd-parts/carrier2/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((1, 0, .8), .80); k.group("hull", mirror=True)
    def lim(z): t = max(0, (z + .28) / 2.26); return -3.31 + 1.44 * t, 3.31 - .72 * t, 2.98 - 1.28 * t
    def ring(z, d, c=.13): r, f, y = lim(z); r -= d; f += d; y += d; return [(f, -y + c, z), (f, y - c, z), (f - c, y, z), (r + c, y, z), (r, y - c, z), (r, -y + c, z), (r + c, -y, z), (f - c, -y, z)]
    k.loft([ring(-.60, -.10), ring(-.28, -.08), ring(1.90, -.08)], "black", cap0=False, cap1=False, wh=.02)
    k.loft([ring(-.69, -.21), ring(-.60, 0), ring(-.30, .01), ring(-.24, -.02), ring(-.24, -.10)], "black", cap1=False, wh=.03)      # rim
    k.loft([ring(1.74, -.10), ring(1.74, .02), ring(1.90, .02), ring(1.985, -.07), ring(1.985, -.24)], "gun", cap0=False, cap1=False, wh=.03)   # roof frame
    faces = {"side": (B.Frame((0, 2.98 - 1.28 * .28 / 2.26, 0), (1, 0, 0), (0, -1.28 / 2.26, 1), (0, 1, 0)), lambda z: lim(z)[:2], (-1.20, -.78, 1.18, 1.60)),
             "left": (B.Frame((0, -2.98 + 1.28 * .28 / 2.26, 0), (1, 0, 0), (0, 1.28 / 2.26, 1), (0, -1, 0)), lambda z: lim(z)[:2], (-1.20, -.78, 1.18, 1.60)),
             "front": (B.Frame((3.31 - .72 * .28 / 2.26, 0, 0), (0, 1, 0), (-.72 / 2.26, 0, 1), (1, 0, 0)), lambda z: (-lim(z)[2], lim(z)[2]), (-1.30, -.95, .95, 1.30)),
             "rear": (B.Frame((-3.31 + 1.44 * .28 / 2.26, 0, 0), (0, 1, 0), (1.44 / 2.26, 0, 1), (-1, 0, 0)), lambda z: (-lim(z)[2], lim(z)[2]), (-1.30, -.95, .95, 1.30))}
    for name, (F, L, (a0, a1, a2, a3)) in faces.items():
        sidey = name in ("side", "left"); z0, z1 = .36, 1.68; m = .07; zc = .30 if sidey else -.16
        red = dict(h0=-.09, taper=.035, wh=.025)
        k.plate(F, [(L(z0)[0] + m, z0), (a0 - .03, z0), (a0 - .03, z1), (L(z1)[0] + m, z1)], .015, "red", **red); k.plate(F, [(a3 + .03, z0), (L(z0)[1] - m, z0), (L(z1)[1] - m, z1), (a3 + .03, z1)], .015, "red", **red)
        k.rect(F, a1 + .03, a2 - .03, zc, z1, .015, "red", **red)
        for u, v in ((a0, a1), (a2, a3)):
            k.rect(F, u + .03, v - .03, -.20, 1.72, -.030, "gun", h0=-.09, wh=.012, low=False); k.bolts(F, [((u + v) / 2, z) for z in ((.50, 1.0, 1.50) if sidey else (.0, .50, 1.0, 1.50))], r=.055, h=.012)
        for c in ((a0 + L(1.5)[0]) / 2 + .02, (a3 + L(1.5)[1]) / 2 - .02):                               # lamps
            k.plate(F, [(c - .27, 1.36), (c + .27, 1.36), (c, 1.62)], .034, "black", h0=0, wh=.008, low=False); k.plate(F, [(c - .225, 1.378), (c + .225, 1.378), (c, 1.598)], .050, "lamp", h0=.0, taper=.02, wh=.010, low=False)
        if sidey:
            k.plate(F, [(L(-.22)[0] + .09, -.22), (L(-.22)[1] - .09, -.22), (L(.22)[1] - .09, .22), (L(.22)[0] + .09, .22)], .030, "stripe", h0=-.09, wh=.012)
            k.rect(F, -.52, .92, .52, 1.46, .055, "red", h0=0, cut=.16, taper=.035, wh=.022); k.rect(F, -.02, .42, .60, .74, .085, "gun", h0=.03, cut=.04, wh=.015, low=False)
            k.bolts(F, [(a, b) for a in (-.36, .76) for b in (.70, 1.28)], r=.045, h=.075)
        elif name == "rear":
            for z in (.22, .44, .66, .88, 1.10): k.plate(F, [(-.62, z), (.62, z), (.62, z + .11), (-.62, z + .11)], .075, "gun", h0=0, taper=.02, wh=.018)     # cooling ribs
            k.rect(F, -.72, .72, .12, 1.31, .022, "lamp", h0=0, low=False, wh=.006)
        for u in (-.55, -.2, .2, .55): pass
    # rim bolts and the seam lamps of the roof
    R = B.Frame((3.31, 0, -.45), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.bolts(R, [(a, 0) for a in (-2.3, -1.4, -.5, .5, 1.4, 2.3)], r=.06, h=.028); R = B.Frame((-3.31, 0, -.45), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.bolts(R, [(a, 0) for a in (-2.3, -1.4, -.5, .5, 1.4, 2.3)], r=.06, h=.028)
    for s in (1, -1): R = B.Frame((0, 2.98 * s, -.45), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.bolts(R, [(a, 0) for a in (-2.6, -1.6, -.5, .5, 1.6, 2.6)], r=.06, h=.028)
    D = B.Frame((0, 0, 1.90), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.rect(D, -1.70, 2.42, -1.53, 1.53, .02, "black", h0=-.02, wh=.004)
    for a, b in ((-1.46, -.72), (-.55, .55), (.72, 1.46)): k.rect(D, -1.60, 2.32, a, b, .115 if a == -.55 else .095, "red", h0=.0, taper=.035, wh=.025)
    for s in (1, -1):
        k.bolts(D, [(x, s * .635) for x in (-1.3, -.3, .7, 1.7)], r=.05, h=.045)
        k.plate(D, [(1.90, s * 1.09 - .19), (1.90, s * 1.09 + .19), (2.18, s * 1.09)], .125, "lamp", h0=.05, taper=.02, wh=.01, low=False)
    # keel
    P = [(-3.04, -.60), (-2.60, -2.00), (2.67, -2.00), (3.11, -.60)]; k.loft([[(x, -1.50, z) for x, z in P], [(x, 1.50, z) for x, z in P]], "black", wl=.05, wh=.05, hide=(3,))
    for sx, x0 in ((1, 2.67), (-1, -2.60)):
        F = B.Frame((x0, 0, -2.00), (0, 1, 0), (sx * .44 / 1.40, 0, 1), (sx, 0, 0)); k.rect(F, -1.34, 1.34, .08, 1.10, .035, "gun", h0=-.01, cut=.10, wh=.02)
        for i in range(6):
            c = -1.05 + .42 * i; k.rect(F, c - .16, c + .16, .18, 1.00, .040, "hole", h0=0, low=False, wh=.006)
            for j in range(5): k.rect(F, c - .15, c + .15, .22 + .16 * j, .31 + .16 * j, .062, "black", h0=.02, low=False, wh=.012)
    k.run(int(A[0]), ext=.13, dist=.24, ao=.6, edge=.045)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hull", [(0, 0, 0)])], OUT + "sicht.png", [(35, 25), (145, 20), (0, 0), (90, 0)])
