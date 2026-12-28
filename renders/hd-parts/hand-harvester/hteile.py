"""What the legs of the Harvester and the Widow share: the six-sided limb, its window of yellow ribs, blocks and shells."""
import math, sys
from mathutils import Vector as V
import baukasten as B
from turm_teile import at, wrap, W
sys.path.insert(0, W + "hand-thresher"); from tteile import curve3


class Limb:
    """x, z of the top, half its width, half the width below the bevel, the bevel's drop, half the keel's width, the keel's z"""
    def __init__(s, R): s.R = R
    def v(s, x):
        R = s.R; i = next((i for i in range(len(R) - 1) if R[i][0] >= x >= R[i + 1][0]), 0); a, b = R[i], R[i + 1]; f = (x - a[0]) / (b[0] - a[0]); return [p + (q - p) * f for p, q in zip(a, b)]
    def ring(s, x): _, t, w, w2, d, k, b = s.v(x); return [V((x, *q)) for q in ((-w, t), (w, t), (w2, t - d), (k, b), (-k, b), (-w2, t - d))]
    def side(s, x, g, sy): r = s.ring(x); p = r[3].lerp(r[2], g); return V((p.x, sy * p.y, p.z))
    def frame(s, x0, x1, sy): a, b, c = s.side(x0, .5, sy), s.side(x1, .5, sy), s.side((x0 + x1) / 2, 1, sy); u = (b - a).normalized(); o = (a + b) / 2; n = u.cross(c - o).normalized(); return B.Frame(o, u, n.cross(u), (0, sy, -.2))
    def flat(s, F, sy, pts): return [((q - F.o).dot(F.u), (q - F.o).dot(F.v)) for q in (s.side(x, g, sy) for x, g in pts)]
    def top(s, x0, x1): a, b = s.v(x0)[1], s.v(x1)[1]; return B.Frame(((x0 + x1) / 2, 0, (a + b) / 2), (0, 1, 0), V((x1 - x0, 0, b - a)).normalized(), (0, 0, 1))      # on its back, b running towards the end


def ribs(k, L, x0, x1, arch, n, sy, y_=.05, rim=.10, h=.085, low=True, ylow=False, glow=0.):
    """the yellow window under a dark arch, dark ribs across it; arch: (part of the length, height) of its upper edge"""
    F = L.frame(x0, x1, sy); X = lambda f: x0 + (x1 - x0) * f; top = lambda f: next(a[1] + (b[1] - a[1]) * (f - a[0]) / (b[0] - a[0]) for a, b in zip(arch, arch[1:]) if a[0] <= f <= b[0])
    k.plate(F, L.flat(F, sy, [(X(0), .02)] + [(X(f), g) for f, g in arch] + [(X(1), .02)]), y_, "hole" if glow else "yellow", wh=.008, low=ylow)
    if glow:      # an energy field in place of the yellow paint: a dark ground, the light a little smaller on it, a slit in every gap between the ribs
        for i in range(n):
            f0, f1 = (i + .5 - glow / 2) / n, (i + .5 + glow / 2) / n; k.plate(F, L.flat(F, sy, [(X(f0), .10), (X(f1), .10), (X(f1), top(f1) - .07), (X(f0), top(f0) - .07)]), y_ + .012, "lamp", h0=y_ - .01, wh=.004, low=False)
    e = [(X(f), g) for f, g in arch]; o = [(X(f + (f - .5) * .08), g + rim) for f, g in arch]
    for i in range(len(e) - 1): k.plate(F, L.flat(F, sy, [e[i], e[i + 1], o[i + 1], o[i]]), h, "gun", wh=.014, low=False)
    for i in range(n - 1):
        f = (i + 1) / n; q = .16 / n; k.plate(F, L.flat(F, sy, [(X(f - q), .02), (X(f + q), .02), (X(min(f + q + .02, 1)), top(min(f + q, 1)) + .03), (X(f - q + .02), top(max(f - q, 0)) + .03)]), y_ + .030, "black", taper=.010, wh=.014, low=low)


def block(k, S, mat, **kw):
    """a block of the shin from rings (x, half width outside, half width inside, z inside, z outside, bevel)"""
    R = [[V((x, y, z)) for y, z in ((-w + c, z1), (w - c, z1), (w, z1 - c), (v, z0), (-v, z0), (-w, z1 - c))] for x, w, v, z0, z1, c in S]; k.loft(R, mat, **kw); return R


def shell(k, R, i, sides, h, mat, f0=0., f1=1., **kw): wrap(k, at(R[i], R[i + 1], f0), at(R[i], R[i + 1], f1), sides, h, mat, **kw)


def rost(k, F, a0, a1, b0, b1, n, h=.032, mat="steel"):
    """bars before a dark field, flat enough for the maps alone"""
    k.rect(F, a0, a1, b0, b1, .008, "hole", low=False, wh=.002); p = (b1 - b0) / n
    for i in range(n): b = b0 + p * (i + .5); k.rect(F, a0 + p * .1, a1 - p * .1, b - p * .27, b + p * .27, h, mat, h0=0, low=False, wh=min(.008, p * .12))


class Hull:
    """a faceted body from rings of equally many corners; v counts the rings, u runs along a side"""
    def __init__(s, R, mid): s.R, s.mid, s.n = R, V(mid), len(R[0])
    def P(s, j, u, v): i = min(int(v), len(s.R) - 2); f = v - i; k = (j + 1) % s.n; return s.R[i][j].lerp(s.R[i + 1][j], f).lerp(s.R[i][k].lerp(s.R[i + 1][k], f), u)
    def sheet(s, j, u0, u1, v0, v1): v = [v0] + [i for i in range(1, len(s.R) - 1) if v0 < i < v1] + [v1]; return [[s.P(j, u0, a), s.P(j, u1, a), s.P(j, u1, b), s.P(j, u0, b)] for a, b in zip(v, v[1:])]
    def fr(s, j, u, v):
        i = min(int(v), len(s.R) - 2); a, b = (s.P(j, 1, v) - s.P(j, 0, v)).normalized(), (s.P(j, u, i + 1 - 1e-4) - s.P(j, u, i)).normalized(); n = a.cross(b).normalized(); return B.Frame(s.P(j, u, v), a, b, n if n.dot(s.P(j, u, v) - s.mid) > 0 else -n)


def hose(k, p, r0, r1, ribs, mat, n=10, m=14, nh=28):
    """a finely ribbed hose along the curve p (four points): a smooth tube in the game's mesh, the ribs in its maps"""
    M = 200; Q = [curve3(p, i / M) for i in range(M + 1)]; S = [0.]
    for a, b in zip(Q, Q[1:]): S.append(S[-1] + (b - a).length)
    def at_(f): d = f * S[-1]; i = min(max(next((i for i, s in enumerate(S) if s >= d), M), 1), M); return Q[i - 1].lerp(Q[i], (d - S[i - 1]) / (S[i] - S[i - 1])), (Q[i] - Q[i - 1]).normalized()
    side = ((V(p[3]) - V(p[0])).cross(V(p[1]) - V(p[0]))).normalized()
    def rings(L, n):
        o = []
        for f, r in L: c, d = at_(f); u = (side - d * side.dot(d)).normalized(); w = d.cross(u); o.append([c + (u * math.cos(2 * math.pi * (i + .5) / n) + w * math.sin(2 * math.pi * (i + .5) / n)) * r for i in range(n)])
        return o
    kw = dict(cap0=False, cap1=False); k.loft(rings([(i / m, r1) for i in range(m + 1)], n), mat, high=False, **kw)
    k.loft(rings([((q + v) / ribs, r) for q in range(ribs) for v, r in ((.0, r0), (.12, r0), (.26, r1), (.74, r1), (.88, r0))] + [(1, r0)], nh), mat, low=False, wh=.003, soft=lambda a, b: True, **kw); return at_
