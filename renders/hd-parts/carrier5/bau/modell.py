"""Resource Carrier 5, the hull, modelled by hand with baukasten.py: the big cargo pyramid. Black core, riveted beams, large red doors, triangle
lamps, warning band along the sides, louvres in the rear doors, grille and cheeks at the keel.
blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B
NAME = "resource-carrier-5-hull"; OUT = "C:/Projekte/machines/renders/hd-parts/carrier5/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((1, 0, .8), 1.55); k.group("hull", mirror=True)
    def lim(z): t = (z + 2.41) / 6.53; return -7.20 + 1.76 * t, 7.20 - 1.81 * t, 5.73 - 1.92 * t
    def ring(z, d, c=.26): r, f, y = lim(z); r -= d; f += d; y += d; return [(f, -y + c, z), (f, y - c, z), (f - c, y, z), (r + c, y, z), (r, y - c, z), (r, -y + c, z), (r + c, -y, z), (f - c, -y, z)]
    k.loft([ring(-2.36, -.16), ring(4.05, -.16)], "black", cap0=False, cap1=False, wh=.03)
    k.loft([ring(-2.41, -.40), ring(-2.41, 0), ring(-1.93, .02), ring(-1.86, -.04), ring(-1.86, -.18)], "gun", cap1=False, wh=.045)      # foot beam
    k.loft([ring(3.62, -.18), ring(3.62, .02), ring(3.98, .02), ring(4.12, -.10), ring(4.12, -.46)], "gun", cap0=False, cap1=False, wh=.05)  # roof beam
    t0 = 2.41 / 6.53
    faces = {"side": (B.Frame((0, 5.73 - 1.92 * t0, 0), (1, 0, 0), (0, -1.92 / 6.53, 1), (0, 1, 0)), lambda z: lim(z)[:2], (-4.60, -4.00, 4.00, 4.60)),
             "left": (B.Frame((0, -5.73 + 1.92 * t0, 0), (1, 0, 0), (0, 1.92 / 6.53, 1), (0, -1, 0)), lambda z: lim(z)[:2], (-4.60, -4.00, 4.00, 4.60)),
             "front": (B.Frame((7.20 - 1.81 * t0, 0, 0), (0, 1, 0), (-1.81 / 6.53, 0, 1), (1, 0, 0)), lambda z: (-lim(z)[2], lim(z)[2]), (-3.62, -3.06, 3.06, 3.62)),
             "rear": (B.Frame((-7.20 + 1.76 * t0, 0, 0), (0, 1, 0), (1.76 / 6.53, 0, 1), (-1, 0, 0)), lambda z: (-lim(z)[2], lim(z)[2]), (-3.62, -3.06, 3.06, 3.62))}
    red = dict(h0=-.17, taper=.05, wh=.04)
    for name, (F, L, (a0, a1, a2, a3)) in faces.items():
        side = name in ("side", "left"); z0, z1, m = (-.50 if side else -1.76), 3.54, .13
        k.plate(F, [(L(z0)[0] + m, z0), (a0 - .06, z0), (a0 - .06, z1), (L(z1)[0] + m, z1)], .02, "red", **red); k.plate(F, [(a3 + .06, z0), (L(z0)[1] - m, z0), (L(z1)[1] - m, z1), (a3 + .06, z1)], .02, "red", **red)
        for u, v in ((a0, a1), (a2, a3)):                                                                # upright beams
            k.rect(F, u, v, z0 - .02, z1 + .04, .075, "gun", h0=-.17, taper=.03, wh=.03); k.bolts(F, [((u + v) / 2, z) for z in ((.3, 1.6, 2.9) if side else (-1.2, .3, 1.6, 2.9))], r=.10, h=.115)
        if name == "front":
            k.rect(F, a1 + .06, a2 - .06, z0, z1, .03, "red", **red); k.bolts(F, [(s * 2.75, z) for s in (1, -1) for z in (-1.45, .9)], r=.075, h=.06)
            for s in (1, -1):
                k.rect(F, *sorted((s * 1.05, s * 2.45)), -1.40, -.45, .045, "hole", h0=0, cut=.10, low=False, wh=.01)
                for z in (-1.32, -1.10, -.88, -.66): k.rect(F, *sorted((s * 1.12, s * 2.38)), z, z + .13, .085, "gun", h0=.0, low=False, wh=.02)
        else:                                                                                            # two door leaves with a real gap
            for s in (1, -1):
                k.plate(F, [(s * .06, z0), (s * (a2 - .06), z0), (s * (a2 - .06), z1), (s * .06, z1)], .03, "red", **red)
                w = a2 - .06; hz = (.55, .95) if side else (1.15, 1.55); k.rect(F, *sorted((s * .20, s * .52)), *hz, .13, "gun", h0=.0, cut=.06, taper=.03, wh=.025, low=False)
                k.bolts(F, [(s * (w - .28), z) for z in ((-.2, 1.35, 3.25) if side else (-1.45, .9, 3.25))], r=.075, h=.06)
                if side: k.rect(F, *sorted((s * .85, s * (w - .62))), -.05, 1.95, .085, "red", h0=.0, cut=.26, taper=.05, wh=.035)
                else:
                    lo, hi = sorted((s * .45, s * 2.55)); k.rect(F, lo, hi, -1.45, .25, .045, "lamp", h0=0, cut=.10, low=False, wh=.01)
                    for i in range(5): z = -1.36 + .32 * i; k.rect(F, lo + .08, hi - .08, z, z + .20, .115, "gun", h0=0, taper=.025, wh=.025)
        for s in (1, -1):                                                                                # lamps
            c = s * (a2 - .75); k.plate(F, [(c - .52, 2.62), (c + .52, 2.62), (c, 3.20)], .075, "black", h0=0, taper=.02, wh=.014, low=False); k.plate(F, [(c - .43, 2.665), (c + .43, 2.665), (c, 3.14)], .11, "lamp", h0=0, taper=.03, wh=.018, low=False)
        if side: k.plate(F, [(L(-1.76)[0] + .16, -1.76), (L(-1.76)[1] - .16, -1.76), (L(-.62)[1] - .16, -.62), (L(-.62)[0] + .16, -.62)], .05, "stripe", h0=-.17, taper=.03, wh=.025)
    for F, u in ((B.Frame((7.2, 0, -2.17), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 4.8), (B.Frame((-7.2, 0, -2.17), (0, 1, 0), (0, 0, 1), (-1, 0, 0)), 4.8), (B.Frame((0, 5.73, -2.17), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 6.2), (B.Frame((0, -5.73, -2.17), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 6.2)):
        k.bolts(F, [(u * t, 0) for t in (-1, -.6, -.2, .2, .6, 1)], r=.11, h=.03)
    # roof
    D = B.Frame((0, 0, 4.03), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.rect(D, -5.0, 4.95, -3.4, 3.4, .0, "black", h0=-.05, wh=.004)
    for a, b in ((-3.28, -2.62), (-1.98, 1.98), (2.62, 3.28)): k.rect(D, -4.86, 4.81, a, b, .11, "red", h0=.0, taper=.05, wh=.04)
    for s in (1, -1):
        k.rect(D, -4.92, 4.87, *sorted((s * 2.04, s * 2.56)), .15, "gun", h0=.0, taper=.04, wh=.03); k.bolts(D, [(x, s * 2.30) for x in (-4.2, -2.1, 0, 2.1, 4.2)], r=.10, h=.19)
        k.plate(D, [(3.55, s * 1.32 - .42), (3.55, s * 1.32 + .42), (4.25, s * 1.32)], .145, "black", h0=.05, taper=.02, wh=.014, low=False); k.plate(D, [(3.64, s * 1.32 - .29), (3.64, s * 1.32 + .29), (4.12, s * 1.32)], .18, "lamp", h0=.05, taper=.03, wh=.018, low=False)
    k.rect(D, -3.9, -.35, -1.45, 1.45, .165, "red", h0=.05, cut=.30, taper=.05, wh=.035); k.rect(D, -.10, .06, -1.7, 1.7, .125, "hole", h0=.05, low=False, wh=.01)
    # keel
    P = [(-7.01, -2.38), (-6.50, -4.34), (6.27, -4.38), (6.90, -2.38)]; k.loft([[(x, -1.62, z) for x, z in P], [(x, 1.62, z) for x, z in P]], "black", hide=(3,), wh=.04)
    for s in (1, -1): k.loft([[(x, s * y, z) for x, z in ((-7.10, -2.38), (-6.60, -4.24), (-6.40, -4.38), (6.30, -4.38), (6.80, -4.16), (7.12, -2.38))] for y in (1.60, 1.98)], "red", hide=(5,), cap0=False, wh=.05)
    for sx, x0, l in ((1, 6.27, .63 / 2.0), (-1, -6.50, .51 / 1.96)):
        F = B.Frame((x0, 0, -4.36), (0, 1, 0), (sx * l, 0, 1), (sx, 0, 0))
        k.rect(F, -1.56, 1.56, .14, 1.86, .045, "hole", h0=-.02, low=False, wh=.01)
        for i in range(6): c = -1.30 + .52 * i; k.rect(F, c - .17, c + .17, .20, 1.80, .12, "gun", h0=-.02, taper=.03, wh=.03)
    k.run(int(A[0]), ext=.20, dist=.36, ao=.9, edge=.06)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hull", [(0, 0, 0)])], OUT + "sicht.png", [(35, 25), (145, 20), (0, 0), (90, 0)])
