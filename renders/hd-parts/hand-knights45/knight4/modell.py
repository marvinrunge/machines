"""Knight 4 by hand: the diamond hip, the prow shaped upper body on its turning drum, the four crest blades (not mirrored, as the original's). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-knights45")
from kit45 import *


def build(k):
    k.group("hip", mirror=True); hip(k, dia(.95, .10, .72), dia(.14, .05, -.50), .10, .80)
    k.group("head", mirror=True); F0, F1, B0, B1, A, C = map(V, ((1.66, 0, .21), (1.42, 0, 1.76), (-1.72, 0, .21), (-1.45, 0, 1.76), (0, 0, 3.05), (0, 0, .50)))
    half = [V(p) for p in ((.83, 1.68, .72), (.71, 1.60, 1.76), (-.71, 1.60, 1.76), (-.83, 1.68, .72), (0, .84, 2.64), (0, 1.68, 2.54))]; m = lambda p, s: V((p[0], s * p[1], p[2]))
    pts = [F0, F1, B0, B1, A, C] + half + [m(p, -1) for p in half]; f0, f1, b0, b1, a, c, s0, s1, t1, t0, n, p = range(12)
    H = [(f0, s0, s1, f1), (f1, s1, a), (a, s1, n), (n, s1, p), (s0, t0, t1, s1), (s1, t1, p), (p, t1, n), (n, t1, a), (a, t1, b1), (b1, t1, t0, b0), (c, s0, f0), (c, t0, s0), (c, b0, t0)]
    k.solid(pts, H + [tuple(i + 6 if i > 5 else i for i in reversed(f)) for f in H], "black", wl=.025, wh=.035); mid = k.mid = V((0, 0, 1.4))
    S0, S1, T1, T0, N, P = half; J = lambda z: S0.lerp(S1, (z - .72) / 1.04); L = lambda z: T0.lerp(T1, (z - .72) / 1.04); hood, shield = [], []
    for s in (1, -1):
        q = lambda *l: [m(v, s) for v in l]; fl = plane(F0, m(S0, s), F1, (1, 0, 0)); fu = plane(F1, m(S1, s), A, (1, 0, 1)); bl = plane(B0, m(T0, s), B1, (-1, 0, 0)); bu = plane(B1, m(T1, s), A, (-1, 0, 1)); sd = lambda x, z: V((x, s * J(z).y, z)); S = lambda l: [(s * a_, b_) for a_, b_ in l]
        # front: the red shield round the prow, dark louvres beside it, a yellow plate folded round the corner
        shield.append([fl(0, .27), fl(s * .84, .525), fl(s * .74, 1.735), fl(0, 1.735)]); hood += [q(F1, S1, A), q(A, S1, N), q(N, S1, P)]
        k.skin([[fl(s * 1.17, .63), m(J(.79), s), m(J(1.73), s), fl(s * 1.10, 1.73)], [m(J(.79), s), sd(.30, .79), sd(.30, 1.73), m(J(1.73), s)]], .055, "yellow", inset=.012, wh=.022)
        for i in range(7): z = .66 + i * .145; k.plate(fl, S([(.87, z), (1.14, z + .04), (1.13, z + .115), (.86, z + .075)]), .055, "steel", wh=.012)
        # the flank's rear half and the back quarter are one red plate, quiet: the emblem's place
        k.skin([[sd(.24, .79), m(L(.79), s), m(L(1.73), s), sd(.24, 1.73)], [m(L(.79), s), bl(s * .36, .39), bl(s * .36, 1.73), m(L(1.73), s)]], .06, "red", inset=.012, wh=.024)
        r = V((0, s * .34, 3.05 - .41 * .34 / .84)); t_ = m(T1, s) + V((0, 0, .06)); k.skin([[bu(s * .34, 1.82), t_, bu(s * .34, 2.776)], [bu(s * .34, 2.776), t_, m(N, s), r], [m(N, s), t_, m(P, s)]], .06, "red", inset=.025, wh=.024)
        window(k, fu, S([(.50, 1.93), (.98, 1.93), (.62, 2.42), (.30, 2.46)]), 2, 1)
        k.bolts(fl, S([(.70, .56), (.10, .36), (1.24, .72), (1.55, .80), (1.52, 1.62), (1.20, 1.62)]), r=.030, h=.075); k.bolts(fu, S([(1.30, 1.84), (.16, 2.66), (.14, 1.90)]), r=.030, h=.08); k.bolts(bl, S([(.46, .50), (1.52, .82), (1.48, 1.60), (.46, 1.60)]), r=.030, h=.08); k.bolts(bu, S([(.45, 1.92), (1.25, 1.88), (.44, 2.60)]), r=.030, h=.08)
        # the arm the gun sits on
        r0, r1 = cross(.50, .50, s * 1.52, -.02, 1.96), cross(.44, .44, s * 1.86, -.02, 1.96); k.loft([r0, r1, cross(.34, .34, s * 1.97, -.02, 1.96), cross(.30, .30, s * 2.10, -.02, 1.96)], "black", cap0=False, wh=.022); wrap(k, at(r0, r1, .42), at(r0, r1, .90), range(8), .035, "gun", inset=0, wh=.014)
        # crest sockets
        k.hull([V((x, s * yy, z)) for x, yy, z in ((.08, .84, 2.40), (.42, .84, 2.20), (.08, 1.20, 2.40), (.42, 1.20, 2.20), (.14, .88, 2.66), (.34, .88, 2.66), (.14, 1.16, 2.66), (.34, 1.16, 2.66))], "gun", wh=.018); k.mid = mid
        k.box((1.46, min(s * .24, s * .56), 1.16), (1.70, max(s * .24, s * .56), 1.36), "gun", wh=.018)
        # chin grille below the eye box, a lamp in the brow above it
        k.plate(fl, S([(.10, .44), (.62, .60), (.62, .76), (.10, .66)]), .090, "gun", h0=.03, wh=.012); T.lamp(k, fl, *sorted((s * .20, s * .56)), 1.50, 1.57, h=.10, w=.035)
        for i in range(4): k.plate(fl, S([(.16 + i * .115, .49 + i * .035), (.23 + i * .115, .51 + i * .035), (.23 + i * .115, .66 + i * .022), (.16 + i * .115, .635 + i * .022)]), .100, "hole", h0=.05, low=False, wh=.003)
    k.skin(shield, .065, "red", inset=.012, wh=.024, out=(1, 0, 0)); k.skin(hood, .06, "red", inset=.028, wh=.026)
    # the spine down the back ridge: a dark beam, steel ribs below, yellow vertebrae above
    E = [(-1.70, .33), (-1.45, 1.76), (-.16, 2.90)]; nn = [V((-1, 0, .17)).normalized(), V((-.90, 0, .45)).normalized(), V((-.64, 0, .77)).normalized()]
    def beam(i, w, h): o, u = V((E[i][0], 0, E[i][1])), nn[i]; y = V((0, 1, 0)); return [o + u * h - y * w, o + u * h + y * w, o - u * .16 + y * (w + .13), o - u * .16 - y * (w + .13)]
    k.loft([beam(0, .19, .06), beam(1, .19, .06), beam(2, .15, .06)], "gun", wh=.02)
    for i, cnt, mat, w in ((0, 6, "steel", .14), (1, 5, "yellow", .13)):
        p0, p1 = [V((E[j][0], 0, E[j][1])) + nn[j] * .06 for j in (i, i + 1)]; d = p1 - p0; F = B.Frame(p0, (0, 1, 0), d.normalized(), (-1, 0, .3 + i))
        for j in range(cnt): t = d.length * (.08 + .86 * j / cnt); e = d.length * .86 / cnt * .62; k.plate(F, [(-w, t), (w, t), (w * .82, t + e), (-w * .82, t + e)], .055, mat, h0=-.01, taper=.015, wh=.014)
    # the drum the body turns on, closed below
    k.tube((0, 0, 0), (0, 0, .72), 1.13, "black", n=20, cap1=False, wh=.03); k.tube((0, 0, .06), (0, 0, .20), 1.18, "steel", n=20, wh=.018, cap0=False, cap1=False); k.tube((0, 0, .27), (0, 0, .44), 1.165, "gun", n=20, wh=.016, cap0=False, cap1=False)
    for i in range(20): t = 2 * math.pi * (i + .5) / 20; d = V((math.cos(t), math.sin(t), 0)); k.rect(B.Frame(d * 1.15, (-d.y, d.x, 0), (0, 0, 1), d), -.10, .10, .30, .41, .03, "hole", h0=-.03, low=False, wh=.004)
    # the crest: the original's four blades, each of its own shape
    k.group("kamm")
    for p_ in ([(1.63, .30, 1.20), (1.63, .47, 1.20), (1.39, 1.20, 3.89), (1.42, .52, 3.58)], [(1.64, -.28, 1.20), (1.64, -.47, 1.20), (1.39, -.52, 4.07), (1.38, -.23, 4.04)], [(.24, .92, 2.5), (.24, 1.12, 2.5), (.25, 1.80, 3.60), (.25, 1.29, 3.30)], [(.24, -.88, 2.5), (.24, -1.10, 2.5), (.24, -1.66, 3.62), (.24, -1.13, 3.32)]):
        M.blade(k, p_, th=.06, mat="red"); a_, b_, c_, d_ = map(V, p_); lo, hi = a_.lerp(d_, .22), b_.lerp(c_, .22); l2, h2 = a_.lerp(d_, .66), b_.lerp(c_, .60); M.blade(k, [lo.lerp(hi, .36), lo.lerp(hi, .64), l2.lerp(h2, .62), l2.lerp(h2, .38)], th=.075, mat="gun"); M.blade(k, [a_, b_, b_.lerp(c_, .12), a_.lerp(d_, .12)], th=.10, mat="steel")


main("aggressor-4-knight-hand", FAMILY + "knight4", build, edge=.036, ao=.34, ext=.05, dist=.11)
