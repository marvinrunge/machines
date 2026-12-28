"""Hover nozzle of the Knights 4 and 5 and the Commander 4: housing with knee and back fin (right side, l_hv = flip), and one flap in its hinge's space
(x along the hinge, y outwards, z up; .485 half as wide, .90 deep). Its rim, where the flaps hang: x +-1.25, y .56 to 2.59, z -2.05. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-knights45")
from kit45 import *


def grate(k, F, a, b, r, sx, n):
    """the original's oval grille: a steel ring, bars across a dark hole, all in the low mesh"""
    P = lambda q, h: [F(a + math.cos(2 * math.pi * i / n) * q, b + math.sin(2 * math.pi * i / n) * q * sx, h) for i in range(n)]
    k.loft([P(r, .0), P(r * .98, .12), P(r * .86, .12), P(r * .84, .05)], "steel", cap0=False, cap1=False, wh=.012); k.loft([P(r * .88, .02), P(r * .88, .078)], "hole", cap0=False, hide=range(n), wh=.004)
    for i in range(4):
        y = (-.60 + i * .40) * .86; w = math.sqrt(.86 ** 2 - y * y) * r; k.plate(F, [(a - w, b + (y - .10) * r * sx), (a + w, b + (y - .10) * r * sx), (a + w, b + (y + .10) * r * sx), (a - w, b + (y + .10) * r * sx)], .108, "steel", h0=.06, taper=.0, wh=.010)


def build(k):
    k.stripe = ((1, 0, 1), .34); k.group("hv"); X = lambda z: .72 - .25 * (z + .02); Yo = lambda z: 2.11 - .2163 * (z + .02); Yi = lambda z: .62 + .024 * (z + .02); c = lambda sx, y, z: V((sx * X(z), y(z), z)); mid = V((0, 1.5, -1.1))
    q = lambda z: [c(1, Yi, z), c(1, Yo, z), c(-1, Yo, z), c(-1, Yi, z)]; k.loft([q(-2.10), q(-.02)], "black", wl=.045, wh=.055)
    k.loft([[(sx * r, 1.575 + sy * r * .80, z) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for r, z in ((.98, -2.36), (1.10, -2.04))], "gun", wh=.03, cap1=False)
    Fr = B.Frame((X(0), 0, 0), (0, 1, 0), (-.25, 0, 1), (1, 0, 0)); Re = B.Frame((-X(0), 0, 0), (0, 1, 0), (.25, 0, 1), (-1, 0, 0)); Ou = B.Frame((0, Yo(0), 0), (1, 0, 0), (0, -.2163, 1), (0, 1, 0)); In = B.Frame((0, Yi(0), 0), (1, 0, 0), (0, .024, 1), (0, -1, 0)); Up = B.Frame((0, 0, -.02), (1, 0, 0), (0, 1, 0), (0, 0, 1)); Un = B.Frame((0, 0, -2.36), (1, 0, 0), (0, 1, 0), (0, 0, -1)); k.mid = mid
    # the front's red plate runs round the corner over the outside: the emblem's place; the back yellow with the original's red flame
    zt, zb = -.11, -1.78; e = V((.05, 0, 0))
    k.skin([[Fr(Yi(zt) + .05, zt), c(1, Yo, zt), c(1, Yo, zb), Fr(2.02, zb), Fr(1.62, -1.02), Fr(Yi(-.94) + .05, -.92)], [c(1, Yo, zt), c(-1, Yo, zt) + e, c(-1, Yo, zb) + e, c(1, Yo, zb)]], .065, "red", inset=.012, wh=.030)
    k.plate(Re, [(Yi(zt) + .05, zt), (Yo(zt) - .05, zt), (Yo(zb) - .05, zb), (Yi(zb) + .05, zb)], .055, "yellow", wh=.030)
    k.skin([[c(*a, -1.84), c(*b, -1.84), c(*b, -2.08), c(*a, -2.08)] for a, b in (((1, Yi), (1, Yo)), ((1, Yo), (-1, Yo)), ((-1, Yo), (-1, Yi)), ((-1, Yi), (1, Yi)))], .08, "gun", inset=.014, wh=.026)
    grate(k, Fr, 1.36, -.57, .48, .46, 18)
    for i in range(3): T.lamp(k, Fr, 1.13 + i * .17, 1.23 + i * .17, -.235, -.175, h=.10, w=.025)
    # yellow louvres in the dark lower inner corner, shorter where the red plate's edge rises
    for i in range(6): z = -1.70 + i * .118; w = 1.93 - max(0, z + 1.60) * .52; k.plate(Fr, [(.66, z), (w, z), (w - .04, z + .075), (.66, z + .075)], .085, "yellow", taper=.012, wh=.014)
    k.bolts(Fr, [(.78, -.24), (1.98, -.26), (.76, -.80), (2.20, -1.10), (2.30, -1.60), (2.38, -1.92), (.74, -1.92), (1.50, -1.92)], r=.030, h=.105)
    k.plate(Re, M.curve([(.86, -1.55), (.64, -1.12), (.92, -.68), (.92, -1.00), (1.06, -1.06), (1.00, -.64), (1.34, -.28), (1.22, -.68), (1.34, -.92), (1.42, -.82), (1.46, -.64), (1.70, -1.28), (1.34, -1.58), (1.10, -1.68)], n=6), .070, "red", h0=.02, wh=.006, low=False); k.plate(Re, M.curve([(1.00, -1.48), (.88, -1.20), (1.20, -.96), (1.14, -1.16), (1.30, -1.44), (1.14, -1.58)], n=6), .082, "yellow", h0=.03, wh=.006, low=False)
    k.bolts(Re, [(.78, -.24), (1.98, -.24), (2.30, -1.60), (.76, -1.60), (2.38, -1.92), (.74, -1.92)], r=.030, h=.10)
    T.lamp(k, Ou, -.20, .20, -.32, -.24, h=.105, w=.045); k.bolts(Ou, [(s * a, b) for s in (1, -1) for a, b in ((.58, -.24), (.92, -1.58), (.84, -1.92))], r=.030, h=.095)
    for s in (1, -1): k.plate(In, [(s * .74, -.18), (s * .78, -.18), (s * 1.10, -1.68), (s * .74, -1.68)], .045, "red", wh=.02)
    T.slats(k, In, -.60, .60, -1.70, -1.12, 5, h=.075, mat="steel", low=False); k.bolts(In, [(-.95, -1.92), (.95, -1.92), (0, -1.92)], r=.030, h=.095)
    # the lid with the original's yellow sickle; below, the dark mouth in its frame
    k.plate(Up, [(-.64, .70), (.64, .70), (.64, 2.03), (-.64, 2.03)], .05, "black", wh=.025); arc = [math.pi * (.15 + 1.45 * i / 12) for i in range(13)]
    k.plate(Up, [(math.cos(t) * .46 + .02, 1.62 + math.sin(t) * .27) for t in arc] + [(math.cos(t) * .30 + .08, 1.60 + math.sin(t) * .15) for t in arc[::-1]], .066, "yellow", h0=.02, wh=.006, low=False); k.bolts(Up, [(s * .55, y) for s in (1, -1) for y in (1.32, 1.94)], r=.028, h=.07)
    k.rect(Un, -.84, .84, .96, 2.20, .012, "hole", wh=.004); [k.rect(Un, -.84, .84, .99 + i * .25, 1.07 + i * .25, .035, "steel", wh=.012, low=False) for i in range(5)]
    # the knee: a dark block into the hip, its slope on top red
    K = [(.64, .66, -1.01), (.64, 1.21, .06), (.28, .28, .28), (.12, -.04, -.40)]; k.hull([p for x, y, z in K for p in ((x, y, z), (-x, y, z))], "gun", wl=.03, wh=.04); a, b, c_, d = K; w = lambda p: (-p[0], p[1], p[2]); k.panel([b, c_, w(c_), w(b)], "red", inset=.05, h=.045, bolts=.024, wh=.020)
    for f in (lambda p: p, w): k.skin([[f(p) for p in t] for t in ((b, d, c_), (b, a, d))], .04, "black", inset=.05, wh=.018)
    k.panel([a, d, w(d), w(a)], "black", inset=.05, h=.04, wh=.018)
    # the original's fin at the back
    T.flap2(k, (-.80, 1.54, -.30), (-1.13, 1.55, -1.60), (-1.80, 2.13, -1.12), (-1.66, 2.12, -.46), th=.07)
    k.group("klappe"); T.flap2(k, (-.485, .03, -.05), (.485, .03, -.05), (.285, .11, -.90), (-.285, .11, -.90), th=.06, cut=.36)
    for s in (1, -1): k.tube((s * .16, .0, -.01), (s * .36, .0, -.01), .045, "steel", n=8, wh=.008, low=False)


main("hover-nozzle-hand", FAMILY + "duese", build, edge=.036, ao=.34)
