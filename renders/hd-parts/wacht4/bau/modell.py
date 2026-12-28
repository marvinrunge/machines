"""Sentry 4 (four boxes of rockets): hexagonal foot, wedge, the pair of boxes by hand. extra = the original's white blocks. -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from turm_teile import *
hexa = lambda f, z: [Vector((x * f, y * f, z)) for x, y in ((2.14, -1.24), (2.14, 1.24), (0, 2.48), (-2.14, 1.24), (-2.14, -1.24), (0, -2.48))]


def build(k):
    k.stripe = ((0, 1, 1), .30); k.group("hip"); lo, hi, top = hexa(1., 0), hexa(1., .92), hexa(.965, 1.0); k.loft([lo, hi, top], "black", cap0=False, wh=.03)
    # every side: the red middle, white blocks at both ends, as in the original
    for i in range(6):
        F, w, _, h = face(lo, hi, i); f = lambda x0, x1, x2, x3: [(x0, -.38), (x1, -.38), (x3, .40), (x2, .40)]
        k.plate(F, f(-.60, .60, -.44, .44), .06, "red", wh=.022); [k.plate(F, [(s * p, q) for p, q in f(.66, 1.17, .50, 1.17)], .05, "extra", wh=.022) for s in (1, -1)]; k.bolts(F, [(s * .47, -.29) for s in (1, -1)] + [(s * .34, .31) for s in (1, -1)], r=.026, h=.085)
        j = (i + 1) % 6; t = [top[i], top[j], hexa(.60, 1.0)[j], hexa(.60, 1.0)[i]]; k.mid = Vector((0, 0, 0)); k.panel(t, "red" if i not in (1, 4) else "black", inset=.045, h=.045, bolts=.026, bolt_in=.10, out=(0, 0, 1), wh=.022)
    k.tube((0, 0, .98), (0, 0, 1.22), 1.24, "gun", n=20, r2=1.18, wh=.02, cap0=False); k.tube((0, 0, 1.2), (0, 0, 1.42), 1.0, "black", n=20, wh=.02, cap0=False)
    k.group("body", place=(0, 0, .5)); P = [(1.20, .88), (1.44, 1.16), (.68, 2.40), (.04, 3.42), (-.12, 3.60), (-1.16, 3.60), (-1.30, 3.38), (-1.28, 1.16), (-1.08, .88)]; Y = [1.02, 1.20, 1.02, .92, .84, .84, .92, 1.20, 1.02]
    half = lambda s: [Vector((x, s * y, z)) for (x, z), y in zip(P, Y)]; L, R = half(-1), half(1); n = len(P); k.solid(L + R, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], "black", wl=.03, wh=.045)
    q = lambda i, f: L[i % n].lerp(R[i % n], f); k.mid = Vector((-.2, 0, 2.2)); strip = lambda seg, f0, f1, h, m, **kw: k.skin([[q(i, f0), q(i + 1, f0), q(i + 1, f1), q(i, f1)] for i in seg], h, m, **kw)
    # one red shield from the crown down the slope, yellow strips beside it, one plate over crown and back
    strip((1, 2), .20, .80, .07, "red", inset=.02, wh=.028); strip((3, 4, 5), .03, .97, .06, "red", inset=.02, wh=.028); strip((6,), .06, .94, .06, "red", inset=.02, wh=.028); strip((1, 2), .015, .185, .045, "yellow", inset=.015, wh=.02); strip((1, 2), .815, .985, .045, "yellow", inset=.015, wh=.02)
    d = Vector((-.76, 0, 1.24)).normalized(); F = B.Frame((1.06, 0, 1.78), (0, 1, 0), d, (1, 0, .6)); T.slats(k, F, -.32, .32, -.52, -.06, 5, h=.13, mat="steel", field="lamp", frame="gun", w=.05); k.rect(F, -.32, .32, -.52, -.06, .080, "lamp", h0=0, low=False, wh=.003); T.lamp(k, F, -.28, .28, 1.08, 1.15, h=.115, frame="gun", w=.04)
    k.bolts(F, [(s * .60, b) for s in (1, -1) for b in (-.60, .20)] + [(s * .46, 1.5) for s in (1, -1)], r=.028, h=.10)
    F = B.Frame((-1.29, 0, 2.3), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); T.slats(k, F, -.44, .44, -.80, .10, 8, h=.12, mat="steel", frame="gun", w=.06); T.lamp(k, F, -.30, .30, .62, .70, h=.10, frame="gun", w=.04)
    for s in (1, -1):
        G = B.Frame((0, s * 1.20, 1.16), (1, 0, 0), (0, -s * .124, 1), (0, s, 0)); k.plate(G, [(-1.14, .06), (1.20, .06), (.56, 1.14), (.02, 2.0), (-.06, 2.1), (-1.14, 2.1)], .045, "red", wh=.025)
        k.plate(G, M.curve([(-.98, .20), (-.2, .10), (.86, .22), (.40, .55), (.30, 1.0), (.10, .70), (-.10, .66), (-.10, 1.2), (-.42, 1.62), (-.30, 1.0), (-.62, .74), (-.66, 1.0), (-.80, 1.2), (-1.02, .7)]), .058, "yellow", h0=.02, wh=.008, low=False)
        r = [cross(.56, .62, s * .94, -.55, 2.0), cross(.56, .62, s * 1.20, -.55, 2.0), cross(.44, .50, s * 1.30, -.55, 2.0)]; k.loft(r, "gun", cap0=False, wh=.02); k.tube((-.52, s * 1.2, 2.0), (-.52, s * 1.62, 2.0), .30, "steel", n=12, wh=.014, cap0=False)
        M.blade(k, [(.80, s * .10, 2.05), (.80, s * .46, 2.05), (.86, s * .50, 4.55), (.86, s * .34, 4.60)], th=.05, mat="red", inlay="black")
    # a pair of boxes one above the other, four tubes each, joined by a dark spine
    k.group("kasten", place=(-.44, 2.0, 2.97))
    for z in (0., 1.53):
        sec = [(-.70, -.62), (-.60, -.73), (.60, -.73), (.70, -.62), (.70, .62), (.60, .73), (-.60, .73), (-.70, .62)]; r = [[Vector((x, a, b + z)) for a, b in sec] for x in (-1.0, .98)]; k.loft(r, "black", wh=.025)
        for s in ((4, 5, 6), (0, 1, 2)): wrap(k, at(*r, .10), at(*r, .86), s, .045, "red", inset=.012, wh=.02)
        for i in (3, 7):
            wrap(k, at(*r, .10), at(*r, .86), (i,), .045, "red", inset=.03, wh=.02); s = 1 if i == 3 else -1; F = B.Frame((0, s * .70, z), (1, 0, 0), (0, 0, 1), (0, s, 0))
            for j in range(6): k.rect(F, -.66 + j * .20, -.58 + j * .20, -.42, .42, .055, "black", h0=.03, wh=.006, low=False)
        wrap(k, at(*r, .885), at(*r, .985), range(8), .035, "stripe", inset=0, wh=.008); F = B.Frame((.98, 0, z), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(F, -.62, .62, -.65, .65, .05, "gun", cut=.07, wh=.014)
        for a in (-.31, .31):
            for b in (-.32, .32):
                c = lambda q, h: [F(a + math.cos(i * math.pi / 8) * q, b + math.sin(i * math.pi / 8) * q, h) for i in range(16)]
                k.loft([c(.27, .03), c(.27, .12), c(.22, .12), c(.215, .058)], "steel", cap0=False, cap1=False, wh=.010); k.loft([c(.225, .03), c(.225, .062)], "hole", cap0=False, wh=.003); k.loft([c(.14, .05), c(.10, .085), c(.03, .11)], "red", cap0=False, wh=.006, low=False)
        F = B.Frame((-1.0, 0, z), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); T.slats(k, F, -.54, .54, -.54, .54, 7, h=.07, mat="gun", frame="stripe", w=.07)
    k.rect(B.Frame((0, 0, .72), (1, 0, 0), (0, 1, 0), (0, 0, 1)), -.70, .62, -.45, .45, .14, "gun", wh=.02); k.tube((0, -.70, 0), (0, -.86, 0), .34, "gun", n=12, wh=.014, cap0=False)


main("emplacement-sentry-4", "wacht4", build, ext=.09, dist=.20, ao=.38, edge=.042, look={"extra": ((.74, .72, .67), .42, .05)}, show=(("hip", [(0, 0, 0)]), ("body", [(0, 0, .5)]), ("kasten", [(-.44, 2.0, 2.97)])))
