"""Plates both Behemoths wear, on a Body (beh_kit): seams down the flank, the face with its cave, the spine, the rear."""
from beh_kit import *


def seam(b, xb, xt, e, s):
    """a cut down the flank from the roof's edge (x = xt) over the fold to the crease (x = xb) and below it (share e of the lower flank): the four points"""
    A, M_, X, B_, C = b.q("A", s), b.q("M", s), b.q("X", s), b.q("B", s), b.q("C", s); f = lambda p, q, x: p.lerp(q, (x - p.x) / (q.x - p.x)); m, t = f(B_, M_, xb), f(A, X, xt)
    d = V((t.x - m.x, t.z - m.z)); g = V((M_.x - A.x, M_.z - A.z)); r = V((A.x - m.x, A.z - m.z)); u = (r.x * d.y - r.y * d.x) / (g.y * d.x - g.x * d.y); return low(b, m, e, s), m, A.lerp(M_, u), t


def low(b, p, e, s): B_, C = b.q("B", s), b.q("C", s); return V((p.x, B_.y + (C.y - B_.y) * e, B_.z + (C.z - B_.z) * e))


def field(b, S0, S1, mat, **kw):
    """the flank between two seams, one plate over the fold and the crease"""
    (l0, m0, d0, t0), (l1, m1, d1, t1) = S0, S1; b.skin([[t0, d0, d1, t1], [d0, m0, m1, d1], [m0, l0, l1, m1]], mat, fold=0, **kw)


def ends(b, e, s):
    """the flank's front edge as a seam, and its rear one (where the fold ends in the crease)"""
    A, B_ = b.q("A", s), b.q("B", s); return (low(b, B_, e, s), B_, A, A)


def nose(b, S, mat, s, **kw):
    """the front field: the fold starts in the corner A"""
    A, B_ = b.q("A", s), b.q("B", s); l, m, d, t = S; e = (l.z - B_.z) / (b.q("C", s).z - B_.z); b.skin([[A, d, t], [A, B_, m, d], [B_, low(b, B_, e, s), l, m]], mat, fold=0, **kw)


def tail(b, S, mat, s, **kw):
    M_, X = b.q("M", s), b.q("X", s); l, m, d, t = S; e = (l.z - m.z) / (b.q("C", s).z - m.z); b.skin([[t, d, M_, X], [d, m, M_], [m, l, low(b, V((M_.x + .25, 0, 0)), e, s), M_]], mat, fold=0, **kw)


def face(b, s, w, e, mat="red", **kw):
    """half the front: one plate from the roof's edge down both sides of the cave; w: half width of the dark spine, e: how far it goes down the cheeks"""
    A, F, I = b.q("A", s), b.q("F", s), b.q("I", s); b.skin([[V((A.x, s * w, A.z)), A, F, I, V((F.x, s * w, F.z))], [F, b.q("B", s), b.q("G", s), I], [b.q("B", s), b.g("B", "C", e, s), b.g("G", "J", e, s), b.q("G", s)]], mat, out=(1, 0, .1), **kw)


DARK = dict(h=.036, wh=.012, low=False)      # dark armour is only baked: the hull itself carries it


def drape(b, poly, faces, ax, mat, **kw):
    """a plate with a free outline laid over folded faces of the hull: poly in the two coordinates ax (0 x, 1 y, 2 z), faces: convex polygons of the hull"""
    L = []
    for f in faces:
        P = [V(p) for p in f]; Q = [(p[ax[0]], p[ax[1]]) for p in P]; Q = Q if area(Q) > 0 else Q[::-1]; C = [tuple(p) for p in poly]
        for i in range(len(Q)):
            (x0, y0), (x1, y1) = Q[i], Q[(i + 1) % len(Q)]; d = lambda p: ((x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0)) / math.hypot(x1 - x0, y1 - y0); R = []
            for a, c in zip(C, C[1:] + C[:1]):
                da, dc = d(a), d(c)
                if da >= -1e-6: R.append(a)
                if (da > 1e-6 and dc < -1e-6) or (da < -1e-6 and dc > 1e-6): t = da / (da - dc); R.append((a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t))
            C = R
            if len(C) < 3: break
        if len(C) < 3 or abs(area(C)) < .004: continue
        n = max(((P[i] - P[0]).cross(P[j] - P[0]) for i in range(1, len(P)) for j in range(i + 1, len(P))), key=lambda v: v.length); r = 3 - ax[0] - ax[1]; O = []
        for u, v in C: p = [0, 0, 0]; p[ax[0]], p[ax[1]] = u, v; p[r] = P[0][r] - (n[ax[0]] * (u - P[0][ax[0]]) + n[ax[1]] * (v - P[0][ax[1]])) / n[r]; O.append(V(p))
        O = [p for i, p in enumerate(O) if (p - O[i - 1]).length > 4e-3]; L.append(O)
    b.skin(L, mat, **{"fold": 0, "inset": 0., **kw})


def flankfaces(b, s): q = lambda n: b.q(n, s); return [[q("A"), q("B"), q("M")], [q("A"), q("M"), q("X")], [q("B"), q("C"), q("K"), q("M")]]


def rooffaces(b, s, w):
    q = lambda n: b.q(n, s); c = lambda n: V((b.Q[n][0], s * w, b.Q[n][2])); return [[c("A"), q("A"), q("P"), c("P")], [q("A"), q("X"), q("P")], [c("P"), q("P"), q("X"), c("X")]]


def studs(b, pts, faces, ax, h, r=.042):
    """bolts through a draped plate"""
    for u, v in pts:
        for f in faces:
            P = [V(p) for p in f]; Q = [(p[ax[0]], p[ax[1]]) for p in P]; Q = Q if area(Q) > 0 else Q[::-1]
            if all((Q[i][0] - Q[i - 1][0]) * (v - Q[i - 1][1]) - (Q[i][1] - Q[i - 1][1]) * (u - Q[i - 1][0]) >= 0 for i in range(len(Q))):
                n = (P[1] - P[0]).cross(P[2] - P[0]).normalized(); c = sum(P, V((0, 0, 0))) / len(P); n = n if n.dot(c - b.mid) > 0 else -n; k = 3 - ax[0] - ax[1]; p = [0, 0, 0]; p[ax[0]], p[ax[1]] = u, v
                p[k] = P[0][k] - (n[ax[0]] * (u - P[0][ax[0]]) + n[ax[1]] * (v - P[0][ax[1]])) / n[k]; p = V(p); b.k.tube(p, p + n * h, r, "steel", n=6, low=False, wh=.007); break


def spine(k, F, b0, b1, w, n):
    """steel rungs in the dark channel between the plates"""
    for i in range(n): c = b0 + (b1 - b0) * (i + .5) / n; k.rect(F, -w * .62, w * .62, c - .055, c + .055, .048, "steel", h0=0, cut=.02, low=False, wh=.010)


def channel(b, w):
    """the floor of the channel on the roof: a plate of its own (on the bare hull the bake finds nothing there)"""
    c = lambda n, s: V((b.Q[n][0], s * w, b.Q[n][2])); b.skin([[c("A", 1), c("A", -1), c("P", -1), c("P", 1)]], "gun", h=.020, inset=.0, wh=.006)


def pipe(k, P, r, mat, n=8):
    """a bent bar through these points"""
    P = [V(p) for p in P]; R = []; side = (P[1] - P[0]).cross(P[-1] - P[0]).normalized()
    for i, p in enumerate(P):
        a = (p - P[i - 1]).normalized() if i else (P[1] - P[0]).normalized(); c = (P[i + 1] - p).normalized() if i + 1 < len(P) else a; t = (a + c).normalized(); q = t.cross(side).normalized() / max(.5, t.dot(a)); R.append([p + (side * math.cos(2 * math.pi * j / n) + q * math.sin(2 * math.pi * j / n)) * r for j in range(n)])
    k.loft(R, mat, cap0=False, cap1=False, wh=.012)


def warnbar(k, F, l, w, h, n, cut=.0):
    """a warning bar of real plates: a yellow strip, on it slanted black ones, running outwards from the middle on both sides (the hull's halves share their paint)"""
    k.rect(F, -l, l, -w, w, h, "yellow", h0=0, cut=cut, low=False, wh=.008); p = l / n
    for s in (1, -1):
        for i in range(n):
            a = p * (i + .22); b = a + p * .46; d = w * .55; q = [(a - d * .5, -w), (b - d * .5, -w), (b + d * .5, w), (a + d * .5, w)]
            q = [(min(l, max(.01, x)) * s, y) for x, y in q]; q = q if s > 0 else q[::-1]
            k.loft([[F(x, y, h * .4) for x, y in q], [F(x, y, h + .008) for x, y in q]], "hole", cap0=False, low=False, wh=.004)
