"""Geo Locator 2 after drawing A: hull, head, dish, antenna blade; by hand with baukasten.py. blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys, math; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, teile as T, teile_mehr as M, numpy as np
from mathutils import Vector
NAME = "geo-locator-2-hull"; OUT = "C:/Projekte/machines/renders/hd-parts/geo2/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.group("hip", mirror=True, place=(0, 0, .80)); q = lambda x, y, z: [(x, y, z), (x, -y, z)]
    k.hull([*q(1.36, 1.52, -.64), *q(-1.39, 1.52, -.64), *q(1.64, 1.54, .0), *q(-1.64, 1.54, .0)], "gun", wl=.03, wh=.04)
    k.hull([*q(1.62, 1.52, -.01), *q(-1.62, 1.52, -.01), *q(1.62, 1.52, .06), *q(-1.62, 1.52, .06), *q(.98, .61, .64), *q(-1.34, .61, .64), *q(-.23, 1.41, .64)], "black", mid=(0, 0, .2), wl=.02, wh=.035)
    F = B.Frame((1.62, 0, .06), (0, 1, 0), Vector((-.64, 0, .58)).normalized(), (1, 0, 1)); k.rect(F, -1.42, 1.42, .015, .085, .03, "red", h0=-.02, wh=.012)
    k.plate(F, [(-.50, .47), (.50, .47), (.45, .80), (-.45, .80)], .045, "red", h0=-.02, wh=.014); k.bolts(F, [(s * a, b) for s in (1, -1) for a, b in ((.41, .53), (.38, .74))], r=.026, h=.058)
    Z = B.Frame((-1.62, 0, .06), (0, 1, 0), Vector((.28, 0, .58)).normalized(), (-1, 0, .3))
    for s in (1, -1):
        k.plate(F, [(s * 1.36, .13), (s * .86, .13), (s * .60, .38), (s * .60, .52), (s * .80, .60)], .045, "red", h0=-.02, wh=.014)
        k.panel([(1.62, s * 1.52, .06), (.98, s * .61, .64), (-.23, s * 1.41, .64)], "red", inset=.05, h=.04, bolts=.024, wh=.014); fl = [(1.62, s * 1.52, .06), (-1.62, s * 1.52, .06), (-.23, s * 1.41, .64)]
        for x0, x1 in ((.20, 1.05), (-.02, .13), (-.62, -.47)): k.panel(fl, "red", inset=.03, h=.03, clip=[((1, 0, 0), x0, x1)], wh=.012)
        # louvres over the rear corner
        rc = [Vector(p) for p in ((-1.62, s * 1.52, .06), (-1.34, s * .61, .64), (-.23, s * 1.41, .64))]; G = k.panel(rc, "gun", inset=.09, h=.03, wh=.014)
        for i in range(6):
            t = .16 + i * .125; a, b = rc[0].lerp(rc[2], t), rc[1].lerp(rc[2], t); d = (b - a).normalized(); e = (rc[2] - rc[0]).normalized() * .055; u = G.n * .085; a, b = a + d * .14, b - d * .14
            if (b - a).dot(d) > .12: k.loft([[a - e * .5, b - e * .5, b + e * .5, a + e * .5], [a - e * .5 + u, b - e * .5 + u, b + e * .2 + u, a + e * .2 + u]], "steel", cap0=False, wh=.012)
        k.plate(Z, [(s * .44, .05), (s * 1.36, .05), (s * .66, .58), (s * .44, .58)], .04, "red", h0=-.02, wh=.014); k.rect(Z, min(s * .33, s * .39), max(s * .33, s * .39), .05, .60, .03, "red", h0=-.02, wh=.010)
    k.rect(Z, -.26, .26, .10, .56, .05, "gun", h0=-.02, cut=.07, wh=.016); k.rect(Z, -.15, .15, .22, .44, .07, "black", h0=0, cut=.03, wh=.012, low=False)
    # ---- head: on a dark collar, red shells with dark seams
    k.group("head", mirror=True, place=(0, 0, 2.05)); k.tube((0, 0, -.72), (0, 0, -.55), .98, "gun", n=24, turn=.5, cap0=False, cap1=False, wh=.02)
    ring = lambda x, y, yy, z: {(1, 1): (x, y, z), (1, -1): (x, -y, z), (-1, 1): (-x, y, z), (-1, -1): (-x, -y, z), (0, 1): (0, yy, z), (0, -1): (0, -yy, z)}
    a, b = ring(1.16, .61, 1.41, -.57), ring(1.08, .57, 1.32, -.12); c = {(u, s): (.46 if u > 0 else -.58, s * .79, .39) for u in (1, -1) for s in (1, -1)}; tip = (-.02, 0, .57); k.hull([*a.values(), *b.values(), *c.values(), tip], "black", mid=(0, 0, -.2), wl=.02, wh=.035)
    for u in (1, -1):
        k.panel([a[u, 1], a[u, -1], b[u, -1], b[u, 1]], "red", inset=.035, h=.035, wh=.014); k.panel([c[u, 1], c[u, -1], tip], "red", inset=.05, h=.03, wh=.014)
        for s in (1, -1):
            k.panel([a[u, s], a[0, s], b[0, s], b[u, s]], "red", inset=.035, h=.035, wh=.014); k.panel([b[u, s], b[0, s], c[u, s]], "red", inset=.04, h=.035, bolts=.024 if u > 0 else 0, wh=.014)
    f = B.Frame((1.08, 0, -.12), (0, 1, 0), Vector((-.62, 0, .51)).normalized(), (1, 0, 1)); g = B.Frame((-1.08, 0, -.12), (0, 1, 0), Vector((.50, 0, .51)).normalized(), (-1, 0, 1))
    k.plate(f, [(-.54, .05), (.54, .05), (.70, .77), (-.70, .77)], .035, "red", h0=-.02, wh=.014); T.slats(k, f, -.46, .46, .33, .68, 5, h=.085, frame="steel", w=.05)
    k.plate(g, [(-.54, .05), (.54, .05), (.72, .69), (-.72, .69)], .035, "red", h0=-.02, wh=.014); k.bolts(g, [(s_ * a_, b_) for s_ in (1, -1) for a_, b_ in ((.46, .11), (.62, .62))], r=.024, h=.046)
    for s in (1, -1):
        H = B.Frame((-.06, s * .79, .39), (1, 0, 0), (0, -s * .975, .222), (0, 0, 1)); w = lambda v: .46 * (1 - v / .81); k.plate(H, [(-w(.06), .06), (w(.06), .06), (w(.42), .42), (-w(.42), .42)], .02, "hole", h0=-.02, wh=.006)
        for i in range(6): x = -.33 + i * .132; v = .81 * (1 - (abs(x) + .05) / .46); k.rect(H, x - .032, x + .032, .02, min(.44, max(.14, v)), .07, "gun", h0=0, wh=.014)
        k.panel([b[0, s], c[1, s], c[-1, s]], "red", inset=.045, h=.035, wh=.014)
    # ---- antenna blade and dish
    k.group("antenna", place=(0, 0, 2.05)); M.blade(k, [(.23, .80, -.10), (.23, .88, -.10), (.23, 1.01, 2.35), (.23, .67, 2.37)], th=.055); k.loft([[(x, .80, .55), (x, .885, .55), (x, .955, 2.30), (x, .75, 2.32)] for x in (.19, .27)], "black", wh=.008); k.tube((.23, .84, -.02), (.23, .84, .30), .085, "gun", n=10, cap0=False, wh=.012)
    k.group("radar", place=(-.51, -.71, 2.22)); P = np.array([(.01, 0, -.02), (-1.22, .08, 1.16), (-1.15, -.32, 2.23), (-.05, -.03, 2.64), (.73, .62, 1.82)]); c0 = P.mean(0); n = np.linalg.svd(P - c0)[2][2]; n = n * np.sign(n[1]); P = P - np.outer((P - c0) @ n, n)
    k.loft([[tuple(p - n * .055) for p in P], [tuple(p + n * .055) for p in P]], "red", wl=.012, wh=.018); m = P[1:].mean(0) * .82 + P[0] * .18; v = m - P[0]; v = v / np.linalg.norm(v); el = [(math.cos(2 * math.pi * i / 20) * .37, math.sin(2 * math.pi * i / 20) * .70) for i in range(20)]
    for sg in (1, -1):
        D = B.Frame(m, np.cross(v, n), v, n * sg)
        k.loft([[D(a_, b_, .04) for a_, b_ in el], [D(a_, b_, .085) for a_, b_ in el], [D(a_ * .93, b_ * .96, .085) for a_, b_ in el], [D(a_ * .91, b_ * .94, .062) for a_, b_ in el]], "gun", cap0=False, wh=.010); k.loft([[D(a_ * .92, b_ * .95, .05) for a_, b_ in el], [D(a_ * .92, b_ * .95, .066) for a_, b_ in el]], "black", cap0=False, wh=.002, low=False)
        for poly in ([(-.20, -.15), (.20, -.15), (.20, .13), (-.20, .13)], [(-.19, .21), (.19, .21), (.15, .40), (.06, .47), (-.06, .47), (-.15, .40)], [(-.19, -.23), (.19, -.23), (.15, -.42), (.06, -.49), (-.06, -.49), (-.15, -.42)]):
            k.plate(D, [(x * 1.13, y * 1.05) for x, y in poly], .085, "gun", h0=.05, wh=.008, low=False); k.plate(D, poly, .105, "lamp", h0=.05, wh=.014)
    k.tube((0, 0, -.45), (0, 0, .20), .10, "gun", n=12, r2=.075, wh=.016); k.tube((0, 0, -.03), (0, 0, .05), .16, "steel", n=14, wh=.014)
    k.run(int(A[0]), ext=.05, dist=.11, ao=.25, edge=.016)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hip", [(0, 0, .80)]), ("head", [(0, 0, 2.05)]), ("antenna", [(0, 0, 2.05)]), ("radar", [(-.51, -.71, 2.22)])], OUT + "sicht.png", [(35, 25), (215, 25), (0, 0), (90, 0)], size=900)
