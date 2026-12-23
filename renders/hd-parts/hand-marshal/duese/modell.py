"""Marshal, the hover foot (right side, l_hv = flip): the Commander 5's, wider and heavier as the drawing asks. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-marshal")
from mkit import *


def build(k):
    k.stripe = ((1, 1, 1), .36); k.group("hv"); Zt, Zb = -.02, -2.06; xo = lambda z: .86 - .2745 * (z - Zt); yo = lambda z: 2.62 - .2353 * (z - Zt); yi = lambda z: .74 + .0588 * (z - Zt)
    rim = lambda z: [(xo(z), yi(z), z), (xo(z), yo(z), z), (-xo(z), yo(z), z), (-xo(z), yi(z), z)]; k.loft([rim(Zb), rim(Zt)], "black", wl=.05, wh=.055)
    # frames in which (a, b) are the machine's own (y, z) or (x, z)
    Fr = B.Frame((xo(0), 0, 0), (0, 1, 0), (-.2745, 0, 1), (1, 0, 0)); Re = B.Frame((-xo(0), 0, 0), (0, 1, 0), (.2745, 0, 1), (-1, 0, 0)); Ou = B.Frame((0, yo(0), 0), (1, 0, 0), (0, -.2353, 1), (0, 1, 0)); In = B.Frame((0, yi(0), 0), (1, 0, 0), (0, .0588, 1), (0, -1, 0))
    Up = B.Frame((0, 0, Zt), (1, 0, 0), (0, 1, 0), (0, 0, 1)); Un = B.Frame((0, 0, Zb), (1, 0, 0), (0, 1, 0), (0, 0, -1)); k.mid = V((0, 1.75, -1)); c = lambda sx, y, z: (sx * xo(z), y(z), z); zt = -.09
    # front: one red plate round the oval grille, dark flames licking up from the foot, slats round the inner corner
    k.plate(Fr, [(yi(-.1) + .03, zt), (yo(-.1) - .03, zt), (yo(-1.64) - .03, -1.64), (1.90, -1.64), (1.66, -1.42), (1.66, -1.06), (1.50, -.90), (yi(-.9) + .03, -.90)], .065, "red", wh=.03)
    grate(k, Fr, 1.70, -.55, .50, .46, n=20, bars=4); k.rect(Fr, 1.38, 2.01, -.265, -.110, .085, "gun", h0=.02, wh=.014, low=False)
    for i in range(3): k.rect(Fr, 1.44 + i * .19, 1.57 + i * .19, -.225, -.150, .105, "lamp", h0=.02, wh=.01, low=False)
    k.plate(Fr, M.curve([(1.96, -1.62), (1.76, -1.42), (1.98, -1.10), (1.98, -1.36), (2.16, -1.38), (2.02, -1.16), (2.30, -.86), (2.22, -1.16), (2.36, -1.36), (2.40, -1.28), (2.62, -1.06), (2.54, -1.24), (2.74, -1.40), (2.88, -1.50), (2.86, -1.62), (2.40, -1.60)]), .072, "black", h0=.03, wh=.005, low=False)
    T.slats(k, Fr, .84, 1.54, -1.60, -.98, 6, h=.12, mat="steel", low=True); k.bolts(Fr, [(.95, -.22), (yo(-.2) - .13, -.22), (.92, -.80), (yo(-1.2) - .13, -1.10), (2.85, -1.90), (.84, -1.90)], r=.030, h=.110)
    # outside: one great calm red plate in a dark frame, the emblem's place
    k.plate(Ou, [(-xo(-.1) + .13, -.20), (xo(-.1) - .13, -.20), (xo(-1.58) - .15, -1.58), (-xo(-1.58) + .15, -1.58)], .060, "red", wh=.030); k.bolts(Ou, [(s * a, b) for s in (1, -1) for a, b in ((.66, -.30), (1.06, -1.48), (1.22, -1.92))], r=.030, h=.100)
    for s in (1, -1): k.plate(Ou, [(s * (xo(-.12) - .02), -.12), (s * (xo(-.12) - .09), -.12), (s * (xo(-1.62) - .10), -1.62), (s * (xo(-1.62) - .02), -1.62)], .075, "gun", wh=.016, low=False)
    # back in the second colour with the family's flame; the fin stands on the plate
    k.plate(Re, [(yi(-.1) + .03, zt), (yo(-.1) - .03, zt), (yo(-1.64) - .03, -1.64), (yi(-1.64) + .03, -1.64)], .055, "yellow", wh=.03); g = lambda L: [(a * 1.12 - .13, b) for a, b in L]
    k.plate(Re, M.curve(g([(1.02, -1.50), (.80, -1.10), (1.08, -.66), (1.08, -.98), (1.22, -1.04), (1.16, -.62), (1.50, -.26), (1.38, -.66), (1.50, -.90), (1.58, -.80), (1.62, -.62), (1.86, -1.24), (1.50, -1.54), (1.26, -1.60)])), .068, "red", h0=.02, wh=.006, low=False)
    k.plate(Re, M.curve(g([(1.16, -1.44), (1.04, -1.16), (1.36, -.92), (1.30, -1.12), (1.46, -1.40), (1.30, -1.54)])), .080, "yellow", h0=.03, wh=.006, low=False); k.bolts(Re, [(.92, -.22), (2.48, -.22), (.86, -1.54), (2.84, -1.54), (2.88, -1.90), (.82, -1.90)], r=.030, h=.10)
    # the bar round the foot; inside plates beside the knee, a vent below it
    k.skin([[c(*p, -1.70), c(*q, -1.70), c(*q, -2.05), c(*p, -2.05)] for p, q in (((1, yi), (1, yo)), ((1, yo), (-1, yo)), ((-1, yo), (-1, yi)), ((-1, yi), (1, yi)))], .10, "black", inset=.018, wh=.028)
    k.plate(In, [(-.86, -.14), (-.70, -.14), (-.72, -1.64), (-1.24, -1.64)], .045, "red", wh=.02); k.plate(In, [(.86, -.14), (.70, -.14), (.72, -.90), (1.04, -.90)], .045, "red", wh=.02); T.slats(k, In, .78, 1.18, -1.60, -.98, 6, h=.08, mat="steel", low=False)
    # top: a red plate with a dark vent, below the thruster's opening
    k.plate(Up, [(-.80, 1.42), (.80, 1.42), (.80, 2.56), (-.80, 2.56)], .055, "red", wh=.025); deep(k, up(Up, .050), -.42, .42, 1.72, 2.28, 5, h=.050, w=.055, upright=True, low=False); k.bolts(Up, [(s * .70, y) for s in (1, -1) for y in (1.52, 2.46)], r=.028, h=.085)
    k.rect(Un, -1.24, 1.24, .80, 2.90, .02, "hole", wh=.004)
    for a0, a1, b0, b1 in ((-1.34, 1.34, .68, .84), (-1.34, 1.34, 2.86, 3.02), (-1.34, -1.18, .68, 3.02), (1.18, 1.34, .68, 3.02)): k.rect(Un, a0, a1, b0, b1, .08, "gun", wh=.02, low=False)
    # the knee, the Commander 5's: a dark block to the hip, its top framed in red
    K = [(.64, .90, -1.26), (.64, 1.39, .02), (.27, .54, .25), (.10, .14, -.50)]; k.hull([p for x, y, z in K for p in ((x, y, z), (-x, y, z))], "gun", wl=.035, wh=.04); a, b, c_, d = K; w = lambda p: (-p[0], p[1], p[2]); k.panel([b, c_, w(c_), w(b)], "black", inset=.025, h=.03, wh=.015)
    for f in (lambda p: p, w):
        k.panel([f(p) for p in (a, b, c_, d)], "black", inset=.025, h=.035, bolts=.022, wh=.018); t = V(f(b)); u = V(f(c_)); e = V((-.13 if f(b)[0] > 0 else .13, 0, 0)); n_ = V((0, .040, .055)); k.loft([[t, t + e, t + e + n_, t + n_], [u, u + e, u + e + n_, u + n_]], "red", wh=.018)
    U = B.Frame((0, .52, -.88), (1, 0, 0), V((0, -.76, .76)).normalized(), (0, -1, -1)); k.panel([a, d, w(d), w(a)], "black", inset=.025, h=.03, wh=.015)
    for i in range(5): k.rect(U, -.335 + i * .15, -.265 + i * .15, -.16, .06, .075, "steel", wh=.012, low=False)
    # claws: two in front, two outside, the fin behind
    F = lambda y0, y1, d: ((1.44, y0, -2.05), (1.44, y1, -2.05), (1.24, y1 - d, -3.05), (1.24, y0 + d, -3.05)); O = lambda x0, x1, d: ((x0, 3.10, -2.05), (x1, 3.10, -2.05), (x1 - d, 3.38, -3.02), (x0 + d, 3.38, -3.02))
    for q in (F(.66, 1.84, .24), F(1.90, 3.08, .24), O(-1.40, -.03, .28), O(.03, 1.40, .28), ((-.98, 1.92, -.39), (-1.40, 1.93, -2.0), (-1.98, 2.48, -1.36), (-1.80, 2.47, -.56))): T.flap2(k, *q)


main("administrator-6-commander-nozzle-hand", FAMILY + "duese", build, edge=.050, ao=.42, ext=.10, dist=.22)
