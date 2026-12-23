"""Civilian Lab 1, the tall rear block (node lac1e): two arched ribs, between them a red shield with its intake and pipes over a dark slope with yellow bars."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *
PR = [(.34, 0), (-.37, 3.59), (-2.40, 6.63), (-5.44, 8.66), (-9.03, 9.38)]; X, Y = -9.03, 7.8; RIB = 6.86      # the block's side outline (x, z) from the front foot to the back


def build(k):
    k.group("hinten", mirror=True); k.mid = V((-5, 0, 3))
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(PR, PR[1:])):
        if i > 1: face(k, [(x0, -Y, z0), (x0, Y, z0), (x1, Y, z1), (x1, -Y, z1)], (1, 0, 1))
        elif i == 1: face(k, [(-1.6, -Y, 5.43), (-1.6, Y, 5.43), (x1, Y, z1), (x1, -Y, z1)], (1, 0, 1))
    for s in (1, -1): [face(k, [(a[0], s * 6.8, a[1]), (a[0], s * Y, a[1]), (b[0], s * Y, b[1]), (b[0], s * 6.8, b[1])], (1, 0, .3)) for a, b in zip(PR[:2], PR[1:3])]
    # ---- the ribs: thick red armour folded over the block's edge, in four lengths
    n = []      # outward direction of the outline at each of its points
    for i in range(len(PR)):
        d = [V((b[0] - a[0], 0, b[1] - a[1])).normalized() for a, b in zip(PR[max(0, i - 1):i + 1], PR[max(0, i - 1) + 1:i + 2])] if 0 < i < 4 else [V((PR[1][0] - PR[0][0], 0, PR[1][1])).normalized()] if i == 0 else [V((PR[4][0] - PR[3][0], 0, PR[4][1] - PR[3][1])).normalized()]
        m = sum((V((v.z, 0, -v.x)) for v in d), V()).normalized(); n.append(m / (m.dot(V((d[0].z, 0, -d[0].x)))))
    pt = lambda i, t: (V((PR[i][0], 0, PR[i][1])).lerp(V((PR[i + 1][0], 0, PR[i + 1][1])), t), n[i].lerp(n[i + 1], t))
    H = .36
    def rib(stations, s, mat="red", y0=RIB, y1=Y + .32, h=H):
        R = []
        for i, t in stations: p, m = pt(i, t); y = V((0, s, 0)); R.append([p + y * y0 - m * .04, p + y * y0 + m * (h - .08), p + y * (y0 + .10) + m * h, p + y * (y1 - .16) + m * h, p + y * y1 + m * (h - .16), p + y * y1 - m * .62, p + y * (Y - .02) - m * .62])
        k.loft(R, mat, hide=[j * 7 + q for j in range(len(R) - 1) for q in (5, 6)], wh=.05, fold=1.5)
    for s in (1, -1):
        rib([(0, .20), (0, .97)], s); rib([(0, .995), (1, 0), (1, .62)], s); rib([(1, .65), (2, 0), (2, .52)], s); rib([(2, .55), (3, 0), (3, .985)], s); plinth(k, (.34, s * (Y - .78), 0), (.34, s * (Y + .2), 0), (1, 0, 0), h=.72, t=.24, blocks=0)
    # ---- between them the dark slope with yellow bars
    F3, q3, h3 = wall((-2.4, -7, 6.63), (-2.4, 7, 6.63), (-5.44, 7, 8.66), (-5.44, -7, 8.66), (1, 0, 1)); F4, q4, h4 = wall((-5.44, -7, 8.66), (-5.44, 7, 8.66), (X, 7, 9.38), (X, -7, 9.38), (0, 0, 1))
    # the shield's outline (y, way up the slope), v = 0 at the slope's foot: a round belly that lies on the roof, a waist, then out round the dark fields' rounded tops
    bez = lambda a, c, b, n: [tuple(a[j] * (1 - t) ** 2 + 2 * c[j] * t * (1 - t) + b[j] * t * t for j in (0, 1)) for t in [i / n for i in range(n)]]
    V4 = h3; belly = bez((0, -1.02), (2.75, -1.0), (3.72, -.16), 6)[1:]; side = bez((3.72, -.16), (4.45, .62), (3.72, 1.55), 6) + bez((3.72, 1.55), (3.10, 2.35), (3.55, V4 - .1), 5) + bez((3.55, V4 - .1), (3.78, V4 + .75), (4.55, V4 + 1.30), 4) + [(4.55, V4 + 1.30)]; TOP = V4 + 2.42
    def R3(a, v, h=0):      # a place on the unrolled front: roof, slope, top
        if v < 0: return V((-2.4 - v, a, 6.33 + h))
        return F3(a, v, h) if v <= V4 else F4(a, v - V4, h)
    def soft(a, v, h, w=.45): return sum((R3(a, v + w * j / 3, h) for j in range(-3, 4)), V()) / 7      # the same with the folds rounded off, for the hoses
    for s in (1, -1):
        o = lambda q: [(s * a, b) for a, b in q]; r = lambda y0, y1, b0, b1: o([(y0, b0), (y1, b0), (y1, b1), (y0, b1)])
        armour(k, F3, r(3.0, 6.86, .02, h3), h=.09, mat="black", gap=.03); armour(k, F4, r(3.0, 6.86, .0, 1.95), h=.09, mat="black", gap=.03)
        for b, w in ((.55, 4.12), (1.45, 3.92), (2.35, 3.62), (3.22, 3.66)): u0, u1 = sorted((s * w, s * 6.30)); k.rect(F3, u0, u1, b - .12, b + .12, .18, "yellow", h0=.03, wh=.03)
        u0, u1 = sorted((s * 4.15, s * 6.05)); k.rect(F4, u0, u1, .54, .78, .18, "yellow", h0=.03, wh=.03)
        # the red plate above a dark field, its lower edge the field's round top
        k.plate(F4, shrink(o(bez((4.60, 1.34), (5.15, 1.72), (6.86, 1.74), 6) + [(6.86, 1.74), (6.86, h4 - .10), (4.60, h4 - .10)]), .03), .20, "red", h0=-.03, wh=.05); [bolt(k, F4, s * a, b, .08, .20) for a, b in ((4.95, h4 - .42), (6.5, h4 - .42), (6.5, 2.08))]
        armour(k, F4, r(0, 4.60, 2.42, h4 - .10), h=.20, gap=.03); bolt(k, F4, s * 4.2, h4 - .42, .08, .20); bolt(k, F4, s * .5, h4 - .42, .08, .20)
    # ---- the shield itself: one red plate over roof, slope and top, both folds taken in two steps
    cuts_ = [-.22, .25, V4 - .34, V4 + .34]; half = belly + side + [(4.55, TOP)]; ring = [(-a, b) for a, b in reversed(half)] + [(0, -1.02)] + half; ends = [min(b for _, b in ring) - 1, *cuts_, TOP + 1]
    k.mid = V((-6, 0, 5)); parts = [cut(ring, 1, a, b) for a, b in zip(ends, ends[1:])]; k.skin([[R3(a, v) for a, v in q] for q in parts], .25, "red", inset=.02, wh=.05, fold=3.)
    armour(k, F3, [(-2.55, .32), (2.55, .32), (2.45, 1.95), (-2.45, 1.95)], h=.40, gap=0, h0=.2, bolts=.09, bolt_in=.30)      # the calm plate
    for s in (1, -1): [bolt(k, F3, s * a, b, .08, .25) for a, b in ((3.62, .55), (3.05, 1.75), (3.15, 3.0))]; bolt(k, F4, s * 4.1, 1.45, .08, .25)
    k.loft([[F3(a, b, z) for a, b in ((-1.95 + d, 1.98 + d), (1.95 - d, 1.98 + d), (1.75 - d, 2.28), (.85 - d, 2.78 - d), (-.85 + d, 2.78 - d), (-1.75 + d, 2.28))] for z, d in ((.2, 0), (.50, 0), (.64, .13))], "gun", cap0=False, wh=.04); lamp_strip(k, Frame(F3(0, 2.36, .64), F3.u, F3.v, F3.n), -.62, .62, -.14, .14, h=.05, low=False, frame="black")
    k.skin([[R3(a, v) for a, v in ((-.52, 2.70), (.52, 2.70), (.52, V4), (-.52, V4))], [R3(a, v) for a, v in ((-.52, V4), (.52, V4), (.52, V4 + .32), (-.52, V4 + .32))]], .60, "gun", h0=.2, inset=0, wh=.04, fold=3.)      # the neck between the intake and the ventilator
    porthole(k, F4, 0, 1.25, .92, bars=5, h=.30, n=20, on=.25)
    # ---- the hoses: out of the neck, a dip, then the wide loop and back into the ventilator's side
    W = [(.40, 3.12), (.95, 3.05), (1.45, 2.93), (1.90, 3.22), (2.30, 3.58), (2.95, 3.76), (3.62, 4.10), (3.86, 4.58), (3.50, 5.02), (2.75, 5.16), (1.90, 5.13), (.95, 5.03)]
    cat = lambda p, t: tuple(.5 * (2 * p[1][j] + (p[2][j] - p[0][j]) * t + (2 * p[0][j] - 5 * p[1][j] + 4 * p[2][j] - p[3][j]) * t * t + (3 * p[1][j] - p[0][j] - 3 * p[2][j] + p[3][j]) * t ** 3) for j in (0, 1)); E = [W[0], *W, W[-1]]; path = [cat(E[i:i + 4], t) for i in range(len(W) - 1) for t in (0, .33, .67)] + [W[-1]]
    for _ in range(3): path = [path[0]] + [tuple((a[j] + 2 * b[j] + c[j]) / 4 for j in (0, 1)) for a, b, c in zip(path, path[1:], path[2:])] + [path[-1]]
    for s in (1, -1):
        Q = [soft(s * a, v, .43) for a, v in path]; pipe(k, Q, .17, "gun", n=10, cap=(False, False), wh=0)
        for i, j in ((2, 3), (-3, -4), (13, 14), (22, 23)): d = (Q[j] - Q[i]).normalized(); k.tube(Q[i] - d * .10, Q[i] + d * .10, .23, "steel", n=10, wh=.02)      # clamps
    edge_beam(k, (X + .04, -RIB, 9.40), (X + .04, RIB, 9.40), .20, "gun", h=.18)


main("civilian-lab-1-rear-hand", "bau-civilian-lab/hinten", build)
