"""Overseer 3 by hand: the six-sided body, the narrow head, the dish its six legs hang on. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-overseer")
from gemein import *


def build(k):
    k.group("body", mirror=True); H = lambda ax, c, ay, z: [V(p) for p in ((ax, -c, z), (ax, c, z), (0, ay, z), (-ax, c, z), (-ax, -c, z), (0, -ay, z))]; m = lambda p, s: V((p[0], p[1] * s, p[2])); g = lambda a, b, f: a.lerp(b, f)
    R = [H(.70, .52, 1.12, -.45), H(.86, .64, 1.38, .10), H(.88, .66, 1.42, .78), H(.70, .56, 1.25, 1.41)]; R[3][2].z = R[3][5].z = 1.20; k.loft(R, "black", wl=.016, wh=.026); k.mid = mid = V((0, 0, .5))
    for s in (1, -1):
        for x in (1, -1):      # front and back
            c = lambda i, j=1: V((x * R[i][j].x, s * R[i][j].y, R[i][j].z)); y = lambda i, v: V((x * R[i][1].x, s * v, R[i][1].z)); i0 = .10 if x > 0 else .40
            # the shoulder folds over the front's corner beside the dark V; the belly plate runs round the corner to the arm; yellow below
            q0, q1, q2 = g(c(2), c(3), .02), c(3), g(y(2, .22), y(3, .22), .02); e0, e1 = c(3, 2), g(c(2, 2), c(3, 2), .02); t0 = V((0, s * R[3][1].y, R[3][1].z)); k.skin([[q0, q1, e0, e1], [q0, q1, q2], [q1, t0, e0]], .055, "red", inset=.016, wh=.018)
            k.skin([[y(1, i0), c(1), c(2), y(2, i0)], [c(1), c(1, 2), c(2, 2), c(2)]], .050, "red", inset=.016, wh=.016)
            if x > 0: flame(k, [c(1), c(1, 2), c(2, 2), c(2)], s, (1, s, 0), 1.18)
            k.skin([[g(c(0), c(1), .08), g(c(0, 2), c(1, 2), .08), c(1, 2), c(1)]], .045, "yellow", inset=.016, wh=.015)
        fin(k, -.11, s, [(.70, 1.24), (.98, 1.20), (1.38, 2.06), (1.26, 2.90), (1.08, 2.12)], (.86, 1.335, .19, .12, (.29, .95)))
        F = B.Frame((0, s * 1.40, .44), (1, 0, 0), (0, s * .06, 1), (0, s, 0)); k.hull([F(a, b, h) for a, b, h in ((-.26, -.30, -.12), (.26, -.30, -.12), (.26, .30, -.12), (-.26, .30, -.12), (-.15, -.22, .13), (.15, -.22, .13), (.15, .22, .13), (-.15, .22, .13))], "gun", wh=.018); T.slats(k, F, -.13, .13, -.18, .18, 4, h=.175, mat="steel"); k.mid = mid      # where the weapon sits
    for x in (1, -1):
        F2, h2 = slope((x * .88, .78), (x * .70, 1.41), (x, 0, .1)); F1, h1 = slope((x * .86, .10), (x * .88, .78), (x, 0, 0)); F0, h0 = slope((x * .70, -.45), (x * .86, .10), (x, 0, -.2))
        k.plate(F2, [(-.12, -h2 + .02), (.12, -h2 + .02), (.50, h2 - .06), (-.50, h2 - .06)], .040, "gun", taper=.012, wh=.014)      # the V with its red ribs
        for i in range(5): w = .055 + i * .034; k.rect(F2, -w, w, -h2 + .10 + i * .095, -h2 + .165 + i * .095, .075, "red", h0=.02, low=False, wh=.012)
        if x > 0:
            k.rect(F1, -.065, .065, -h1 + .03, h1 - .02, .045, "gun", wh=.012)
            for s in (1, -1): oval(k, F1, s * .365, .02, .225, .62, h=.115); k.bolts(F1, [(s * .15, h1 - .07), (s * .57, h1 - .07), (s * .15, -h1 + .07), (s * .57, -h1 + .07)], r=.020, h=.066)
        else: disc(k, F1, 0, 0, .335, .04, "gun", n=20, wh=.010); rotor(k, F1, 0, 0, .30, n=18); k.bolts(F1, [(s * .56, b) for s in (1, -1) for b in (-h1 + .08, h1 - .08)], r=.020, h=.066)
        k.plate(F0, [(-.47, -h0 + .05), (.47, -h0 + .05), (.57, h0 - .02), (-.57, h0 - .02)], .035, "black", wh=.012); k.rect(F0, -.045, .045, -h0 + .09, h0 - .06, .075, "red", wh=.010)
        for s in (1, -1): deep(k, F0, *sorted((s * .13, s * .36)), -h0 + .14, h0 - .10, 4, h=.11); k.plate(F0, [(s * .435, -h0 + .10), (s * .48, -h0 + .10), (s * .535, h0 - .06), (s * .435, h0 - .06)], .070, "red", wh=.010)
    k.loft([[V((-.04 + x * q, y * q, z_)) for x, y in ((.78, .30), (.20, .66), (-.20, .66), (-.78, .30), (-.78, -.30), (-.20, -.66), (.20, -.66), (.78, -.30))] for z_, q in ((1.36, .98), (1.45, .98), (1.48, .93))], "gun", cap0=False, wh=.012)

    # the head: tall and narrow, highest at the back; one yellow band over all of it
    k.group("head", mirror=True); a0, a1, t, u, b0, b1, c0, c1 = (V(p) for p in ((.70, .26, -.02), (.655, .26, .86), (-.24, .26, 1.14), (-.66, .26, -.02), (.13, .62, -.02), (.12, .80, .68), (-.13, .62, -.02), (-.14, .80, .68)))
    k.hull([m(p, s) for p in (a0, a1, t, u, b0, b1, c0, c1) for s in (1, -1)], "black", wl=.014, wh=.024); L = [a0, a1, t, u]; k.skin([[p, q, m(q, -1), m(p, -1)] for p, q in zip(L, L[1:])], .055, "yellow", inset=.012, wh=.020)
    for s in (1, -1):
        Q = lambda P, h, mat, **kw: k.skin([[m(p, s) for p in f] for f in P], h, mat, **kw)
        # each side: a red cheek, a dark plate, in the middle a tall slot with louvres
        Q([[g(a0, b0, .06), g(a0, b1, .97), g(a1, b1, .08)]], .045, "red", inset=.012, wh=.014); Q([[g(u, c0, .06), g(u, c1, .97), g(t, c1, .08)]], .045, "red", inset=.012, wh=.014)
        Q([[g(a0, b0, .10), b0, b1]], .030, "gun", inset=.014, wh=.012); Q([[g(u, c0, .10), c0, c1]], .030, "gun", inset=.014, wh=.012); Q([[g(a1, b1, .10), b1, g(t, b1, .10)], [b1, c1, g(t, b1, .10)]], .035, "gun", inset=.012, wh=.012)
        F = B.Frame((0, s * .71, .33), (1, 0, 0), V((0, s * .18, .70)).normalized(), (0, s, 0)); k.plate(F, [(-.125, -.34), (.125, -.34), (.17, .0), (.125, .34), (-.125, .34), (-.17, .0)], .085, "red", taper=.012, h0=-.05, wh=.014); k.plate(F, [(-.08, -.28), (.08, -.28), (.115, .0), (.08, .28), (-.08, .28), (-.115, .0)], .092, "hole", low=False, wh=.003)
        for i in range(6): v = -.24 + i * .085; w = .105 - abs(i - 2.5) * .012; k.rect(F, -w, w, v, v + .045, .115, "steel", h0=.05, low=False, wh=.008)

    k.group("hip", mirror=True); D = lambda f, z: [V((x * f, y * f, z)) for x, y in ((1.46, 0), (.72, 1.16), (-.72, 1.16), (-1.46, 0), (-.72, -1.16), (.72, -1.16))]; R = [D(.20, -.74), D(.88, .10), D(1., .18), D(1., .38), D(.94, .44)]; k.loft(R, "black", wh=.025); k.mid = V((0, 0, 0))
    wrap(k, R[2], R[3], range(6), .035, "red", inset=.014, wh=.014)
    for i in range(6): wrap(k, at(R[0], R[1], .30), at(R[0], R[1], .94), (i,), .040, "gun", inset=.03, wh=.018)
    F = B.Frame((0, 0, -.74), (1, 0, 0), (0, 1, 0), (0, 0, -1)); disc(k, F, 0, 0, .20, .05, "steel", n=12, wh=.014)
    U = B.Frame((0, 0, .44), (1, 0, 0), (0, 1, 0), (0, 0, 1)); T.lamp(k, U, 1.09, 1.17, -.07, .07, h=.05, w=.03); T.lamp(k, U, -1.17, -1.09, -.07, .07, h=.05, w=.03); k.loft([[V((x * f, y * f, z)) for x, y in ((.86, .64), (0, 1.30), (-.86, .64), (-.86, -.64), (0, -1.30), (.86, -.64))] for z, f in ((.42, .90), (.49, .90))], "gun", cap0=False, wh=.014)      # the seat of the body


main("administrator-3-overseer-hand", "hand-overseer/rumpf3", build, edge=.030, ao=.32)
