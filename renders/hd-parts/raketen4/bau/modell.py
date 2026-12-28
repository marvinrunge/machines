"""Launcher 4 (two large missiles): eight-sided foot, turning dome, rail and missile by hand. extra = the original's green vents. -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from turm_teile import *


def build(k):
    k.group("hip"); c = dict(corner=True); a, b = ring(3.26, 0, **c), ring(1.56, 2.62, **c); k.loft([a, b, ring(1.40, 2.76, **c), ring(1.20, 2.92, **c)], "black", cap0=False, wl=.03, wh=.05); k.tube((0, 0, 2.8), (0, 0, 3.24), 1.02, "gun", n=20, r2=.95, wh=.03, cap0=False)
    # four big red plates; between them dark sides with slats and lamps; a yellow collar
    for i in (0, 2, 4, 6): wrap(k, at(a, b, .07), at(a, b, .90), (i,), .09, "red", inset=.05, wh=.04)
    for i in (1, 3, 5, 7):
        wrap(k, at(a, b, .07), at(a, b, .28), (i,), .09, "red", inset=.05, wh=.04); F, w0, w1, h = face(a, b, i); T.slats(k, F, -.52, .52, -.60, .62, 7, h=.13, mat="steel", field="lamp", frame="gun", w=.09); T.lamp(k, F, -.22, .22, .92, 1.0, h=.12, frame="gun", w=.05)
    wrap(k, at(a, b, .915), at(a, b, .985), range(8), .07, "yellow", inset=0, wh=.02)
    for i in range(0, 8, 2): F, w0, w1, h = face(a, b, i); k.bolts(F, [(s * (w0 - .32), -1.22) for s in (1, -1)] + [(s * (w1 - .02), .98) for s in (1, -1)], r=.045, h=.13)
    six = lambda x, xs, y, z: [Vector(p) for p in ((x, 0, z), (xs, y, z), (-xs - .3, y, z), (-x, 0, z), (-xs - .3, -y, z), (xs, -y, z))]
    k.group("body", place=(0, 0, 4.54)); r = [six(1.74, .84, 1.58, -1.22), six(1.92, .98, 1.72, -.95), six(1.64, .72, 1.70, .95), six(1.10, .42, 1.18, 1.36)]; k.tube((0, 0, -1.6), (0, 0, -1.1), .90, "gun", n=20, wh=.02, cap0=False); k.loft(r, "black", wl=.03, wh=.05)
    # a red shell in front and one behind, each folded over two sides; tall green vents let into them; the crown in one piece
    for s in ((5, 0), (2, 3)):
        wrap(k, at(r[1], r[2], .03), at(r[1], r[2], .97), s, .08, "red", inset=.035, wh=.035)
        for i in s: F, w0, w1, h = face(r[1], r[2], i); T.slats(k, F, -.42, .42, -.55, .50, 6, h=.17, mat="extra", field="hole", frame="gun", w=.07, low=True); k.bolts(F, [(t * (w1 - .16), q) for t in (1, -1) for q in (-.74, .72)], r=.036, h=.12)
    wrap(k, at(r[2], r[3], .06), at(r[2], r[3], .96), range(6), .07, "red", inset=0, wh=.03); wrap(k, r[0], at(r[0], r[1], .9), range(6), .05, "yellow", inset=0, wh=.02)
    for i in (1, 4): F, *_ = face(r[1], r[2], i); k.plate(F, [(math.cos(j * math.pi / 8) * .80, math.sin(j * math.pi / 8) * .80) for j in range(16)], .10, "gun", wh=.02)
    for y in (-.36, .36):
        k.tube((0, y, 1.26), (0, y, 2.42), .09, "gun", n=12, r2=.24, wh=.014, cap0=False)
        for z0, z1, m in ((1.62, 1.86, "red"), (1.92, 2.12, "steel"), (2.18, 2.44, "red")): q = lambda z: .09 + (z - 1.26) / 1.16 * .15 + .018; k.tube((0, y, z0), (0, y, z1), q(z0), m, n=12, r2=q(z1), wh=.010)
    # outwards is +z here (the node lies on its side): hub, rail, back blast box, and the missile clear of them
    k.group("rakete", place=(0, 1.8, 4.6)); k.tube((0, 0, -.06), (0, 0, .42), .92, "gun", n=18, r2=.62, wh=.025, cap0=False)
    P = [(-3.30, .36), (2.30, .36), (2.56, .52), (2.56, .76), (-3.30, .76)]; k.loft([[(x, y, z) for x, z in P] for y in (-.30, .30)], "black", wh=.025)
    for s in (1, -1): k.plate(B.Frame((0, s * .30, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)), [(-3.05, .41), (2.26, .41), (2.46, .54), (2.46, .70), (-3.05, .70)], .035, "red", wh=.014)
    for x in (-2.3, -.2, 1.4): k.loft([[(x + d, y, z) for y, z in ((-.40, .70), (.40, .70), (.52, 1.06), (.44, 1.08), (.30, .88), (-.30, .88), (-.44, 1.08), (-.52, 1.06))] for d in (-.13, .13)], "gun", wh=.014)
    X = [(-.76, .56), (-.60, .40), (.60, .40), (.76, .56), (.66, 1.90), (.50, 2.02), (-.50, 2.02), (-.66, 1.90)]; g = lambda x, f: [Vector((x, y * f, (z - 1.2) * f + 1.2)) for y, z in X]
    k.loft([g(-4.02, .92), g(-3.94, 1.), g(-3.30, 1.), g(-3.18, .88)], "black", wh=.03); wrap(k, g(-3.90, 1.), g(-3.62, 1.), range(8), .04, "stripe", inset=0, wh=.012)
    F = B.Frame((-4.02, 0, 1.2), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); T.slats(k, F, -.50, .50, -.58, .58, 6, h=.08, mat="steel")
    c = lambda x, q, n=16: [Vector((x, math.cos(2 * math.pi * i / n) * q, 1.29 + math.sin(2 * math.pi * i / n) * q)) for i in range(n)]
    k.loft([c(-3.12, .36), c(-2.98, .47), c(.62, .47), c(1.10, .34), c(2.55, .34), c(2.74, .48)], "steel", cap0=False, cap1=False, wh=.014); k.loft([c(2.72, .485), c(2.86, .485), c(3.70, .27), c(4.40, .09), c(4.66, .015)], "red", wh=.012); k.loft([c(-3.22, .34), c(-3.05, .30)], "hole", wh=.01)
    for x in (.02, .24, .46): k.loft([c(x - .07, .482), c(x + .07, .482)], "black", wh=.006, low=False)
    k.loft([c(-2.62, .50), c(-2.36, .50)], "red", wh=.012); k.loft([c(2.10, .36), c(2.36, .36)], "yellow", wh=.012)
    for x0, q in ((-2.50, .44), (1.40, .33)):
        for j in range(4): t = math.pi / 4 + j * math.pi / 2; d = Vector((0, math.cos(t), math.sin(t))); o = Vector((0, 0, 1.29)); e = Vector((1, 0, 0)); M.blade(k, [o + e * x0 + d * q, o + e * (x0 + 1.05) + d * q, o + e * (x0 + .55) + d * .98, o + e * x0 + d * .98], th=.05, mat="steel", inlay="black" if x0 < 0 else None)


main("emplacement-launcher-4", "raketen4", build, ext=.13, dist=.28, ao=.55, edge=.060, look={"extra": ((.12, .52, .10), .34, .1)}, show=(("hip", [(0, 0, 0)]), ("body", [(0, 0, 4.54)])))
