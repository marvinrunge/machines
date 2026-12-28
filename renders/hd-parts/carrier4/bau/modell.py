"""Resource Carrier 4, the hull of the hovercraft, modelled by hand with baukasten.py: black core, red plates, yellow ribs over the roof, real
exhausts, sunk side windows, shaft stubs for the engines (the Knight 5's, see triebwerk.py).
blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, numpy as np
from mathutils import Vector as V
NAME = "resource-carrier-4-hull"; OUT = "C:/Projekte/machines/renders/hd-parts/carrier4/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.group("hull", mirror=True)
    yw = lambda x, z: 1.80 + .014 * x + .64 * (2.06 - z)
    H = dict(A=(-4.47, 3.36, -2.08), B=(-4.97, yw(-4.97, -1.07), -1.07), C=(-4.26, yw(-4.26, 2.06), 2.06), D=(3.33, 3.50, -2.08), E=(3.61, yw(3.61, -1.07), -1.07), F=(3.30, yw(3.30, 2.06), 2.06),
             G=(4.65, 1.77, -2.08), H=(6.0, 1.94, -1.07), I=(6.0, 1.43, -1.07), J=(5.12, 1.43, -1.73), K=(5.12, 1.43, -.05))
    n = list(H); pts = [H[c] for c in n] + [(x, -y, z) for x, y, z in H.values()]; ix = lambda c: n.index(c[0]) + (len(n) if len(c) > 1 else 0)
    faces = ["C F F' C'", "F K K' F'", "K J J' K'", "J G G' J'", "B C C' B'", "A B B' A'", "A D G G' D' A'"]
    for q in ("F K I H", "K I J", "I H G J", "F H E", "H E D", "H D G", "C F E B", "B E D A"): faces += [q, " ".join(c + "'" for c in q.split())]
    k.solid(pts, [[ix(c) for c in f.split()] for f in faces], "black", wh=.04)

    def face(*c):                                             # frame and outline of a face given by its corners (right half)
        P = [V(H[q]) for q in c]; u = (P[1] - P[0]).normalized(); nn = u.cross(P[2] - P[0]).normalized(); v = nn.cross(u); m = sum(P, V()) / len(P)
        return B.Frame(P[0], u, v, m), [((p - P[0]).dot(u), (p - P[0]).dot(v)) for p in P]

    def inset(poly, d):
        p = np.array(poly, float); s = np.sign(sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))); L = []
        for i in range(len(p)): e = p[(i + 1) % len(p)] - p[i]; e /= np.linalg.norm(e); q = np.array([-e[1], e[0]]) * s; L.append((q, q @ p[i] + d))
        return [tuple(np.linalg.solve([L[i - 1][0], L[i][0]], [L[i - 1][1], L[i][1]])) for i in range(len(p))]

    red = dict(h0=-.03, taper=.045, wh=.03); xf = lambda z: 3.30 + .31 * (2.06 - z) / 3.13; xr = lambda z: -4.26 - .71 * (2.06 - z) / 3.13
    W = B.Frame((0, yw(0, 0), 0), (1, .014, 0), (0, -.64, 1), (0, 1, 0))
    flip = lambda q: (q.x, -q.y, q.z)
    for s in (1, -1):
        g = lambda f: f if s > 0 else B.Frame(flip(f.o), flip(f.u), flip(f.v), flip(f.n))
        F = g(W); z0, z1 = -.99, 1.93
        k.plate(F, [(xr(z0) + .09, z0), (-3.42, z0), (-3.42, z1), (xr(z1) + .09, z1)], .075, "red", **red)
        k.plate(F, [(-3.30, z0), (-1.12, z0), (-1.12, .78), (-3.30, .78)], .075, "red", **red)                    # under the ribs, a louvre in it
        k.rect(F, -2.95, -1.47, -.70, .50, .088, "hole", h0=.02, cut=.10, low=False, wh=.01)
        for z in (-.62, -.38, -.14, .10, .30): k.rect(F, -2.87, -1.55, z, z + .14, .125, "gun", h0=.02, taper=.02, wh=.02)
        k.plate(F, [(1.46, z0), (xf(z0) - .09, z0), (xf(z1) - .09, z1), (1.46, z1)], .075, "red", **red)
        k.rect(F, 1.85, 3.00, -.45, 1.40, .12, "gun", h0=.02, cut=.10, taper=.03, wh=.025); k.rect(F, 1.97, 2.88, -.33, 1.28, .128, "hole", h0=.05, low=False, wh=.01)
        for i in range(6): k.rect(F, 1.99, 2.86, -.28 + .26 * i, -.13 + .26 * i, .155, "steel", h0=.05, low=False, wh=.02)
        k.bolts(F, [(x, z) for x in (1.66, 3.16) for z in (-.75, 1.70)] + [(-3.12, -.80), (-3.12, .60), (-1.30, .60)], r=.06, h=.10)
        for i in range(4): c = -.72 + .48 * i; k.rect(F, c - .20, c + .20, -.86, -.62, .05, "gun", h0=0, low=False, wh=.02); k.rect(F, c - .15, c + .15, -.82, -.66, .085, "lamp", h0=0, low=False, wh=.02)
        # shaft
        k.tube((0, s * 1.7, .80), (0, s * 3.45, .80), .86, "gun", n=12, turn=.5, cap0=False, cap1=False, wh=.02)
        for y in (2.45, 2.72, 2.99): k.tube((0, s * y, .80), (0, s * (y + .16), .80), .93, "black", n=12, turn=.5, cap0=False, cap1=False, wh=.03)
        # below the belt line
        F, P = face("B", "E", "D", "A"); F = g(F); w = P[1][0]; e0, e1 = P[3], P[2]; at = lambda t: e0[0] + (e1[0] - e0[0]) * t
        for a, b in ((0, .30), (.31, .69), (.70, 1)): k.plate(F, inset([(w * a, 0), (w * b, 0), (at(b), e1[1]), (at(a), e0[1])], .07), .07, "red" if a != .31 else "gun", **red)
        for q in (("H", "E", "D"), ("H", "D", "G")): F, P = face(*q); k.plate(g(F), inset(P, .06), .07, "red", **red)
        # the window: three bars round a sunk pane
        F, P = face("F", "H", "E"); F = g(F); o, q = inset(P, .07), inset(P, .36)
        for i in range(3): j = (i + 1) % 3; k.plate(F, [o[i], o[j], q[j], q[i]], .13, "red" if i != 1 else "gun", h0=-.03, taper=.02, wh=.025)
        k.plate(F, inset(P, .32), .02, "glass", h0=-.03, wh=.006)
    # ribs and belt wrapped over the roof

    def wrap(x, w, h, mat, zend, t=.03):
        R = []
        for y, z, ny, nz in ((-yw(x, zend), zend, -.842, .539), (-yw(x, 2.06), 2.06, -.54, 1.0), (yw(x, 2.06), 2.06, .54, 1.0), (yw(x, zend), zend, .842, .539)):
            R.append([(x - w, y - ny * .04, z - nz * .04), (x + w, y - ny * .04, z - nz * .04), (x + w - t, y + ny * h, z + nz * h), (x - w + t, y + ny * h, z + nz * h)])
        k.loft(R, mat, wh=.03, hide=[0, 4, 8])
    for i in range(5): wrap(-3.08 + .44 * i, .155, .12, "yellow", .92)
    wrap(1.27, .13, .13, "gun", -1.02)
    D = B.Frame((0, 0, 2.06), (1, 0, 0), (0, 1, 0), (0, 0, 1)); y = 1.66
    k.rect(D, -4.16, -3.42, -y, y, .075, "red", **red); k.rect(D, -1.00, 1.06, -y - .04, y + .04, .075, "red", **red); k.plate(D, [(1.48, -y - .05), (3.22, -y - .07), (3.22, y + .07), (1.48, y + .05)], .075, "red", **red)
    k.rect(D, -.72, .78, -1.05, 1.05, .12, "red", h0=.02, cut=.20, taper=.04, wh=.03); k.bolts(D, [(x, q) for x in (-.55, .61) for q in (-.72, .72)], r=.06, h=.145)
    k.rect(D, 1.85, 2.85, -.95, .95, .085, "hole", h0=.02, cut=.10, low=False, wh=.01)
    for i in range(4): k.rect(D, 1.95 + .22 * i, 2.09 + .22 * i, -.87, .87, .115, "gun", h0=.02, low=False, wh=.02)
    # bonnet and eye plate
    M = B.Frame((3.30 + .863 * 2.06, 0, 0), (0, 1, 0), (-.863, 0, 1), (1, 0, 0)); k.plate(M, [(-1.70, .06), (1.70, .06), (1.76, 1.97), (-1.76, 1.97)], .075, "red", **red)
    k.rect(M, -.72, .72, .28, 1.72, .125, "red", h0=.02, cut=.18, taper=.04, wh=.03); k.bolts(M, [(a, b) for a in (-.50, .50) for b in (.50, 1.50)], r=.05, h=.145)
    for s in (1, -1):
        for c in (1.02, 1.38): k.rect(M, s * c - .12, s * c + .12, .35, 1.55, .085, "hole", h0=.02, cut=.05, low=False, wh=.01); k.rect(M, s * c - .045, s * c + .045, .42, 1.48, .105, "gun", h0=.02, low=False, wh=.015)
        k.plate(M, [(s * 1.50, -1.0), (s * 1.87, -1.0), (s * 1.83, -.02), (s * 1.50, -.02)], .075, "red", **red)
    E_ = B.Frame((5.12, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(E_, -1.38, 1.38, -1.66, -.10, .045, "gun", h0=-.02, cut=.12, taper=.02, wh=.02); k.bolts(E_, [(a, b) for a in (-1.18, 1.18) for b in (-1.45, -.32)], r=.05, h=.065)
    # rear: three exhausts
    R = B.Frame((-4.26 - .227 * 2.06, 0, 0), (0, 1, 0), (.227, 0, 1), (-1, 0, 0)); y = lambda z: yw(-4.6, z)
    k.plate(R, [(-y(-.98) + .10, -.98), (y(-.98) - .10, -.98), (y(1.96) - .10, 1.96), (-y(1.96) + .10, 1.96)], .06, "gun", **red)
    for c, z in ((0, 1.06), (1.82, -.14), (-1.82, -.14)):
        x = R(c, z).x; k.tube((x + .1, c, z), (x - .42, c, z), .84, "steel", n=16, r2=.30, mid=[(.86, .88), (1.0, .85), (1.0, .72), (.45, .66)], cap0=False, wh=.02)
        k.tube((x - .02, c, z), (x - .13, c, z), .62, "hole", n=16, cap0=False, wh=.01); k.tube((x - .10, c, z), (x - .32, c, z), .24, "black", n=8, r2=.10, cap0=False, wh=.02)
    k.bolts(R, [(-2.9, -.55), (2.9, -.55), (1.30, 1.55), (-1.30, 1.55)], r=.07, h=.085)
    Q = B.Frame((-4.97, 0, -1.07), (0, 1, 0), (.495, 0, -1), (-1, 0, 0)); k.plate(Q, [(-3.60, .08), (3.60, .08), (3.29, .94), (-3.29, .94)], .07, "gun", **red)
    k.run(int(A[0]), ext=.13, dist=.24, ao=.6, edge=.045)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hull", [(0, 0, 0)])], OUT + "sicht.png", [(35, 25), (145, 20), (0, 0), (90, 0)])
