"""What the Thresher's pieces share: the thick folded plate with a raised steel rim, and the ribbed hose."""
import math
from mathutils import Vector as V
import baukasten as B


def rimmed(k, rows, out, rim=.11, h=.05, th=.12, mats="red", back=True, soft=False, wh=.018, seam=.014, inner=.018, low=True):
    """a bent plate from rows of points (3D, equally many columns): a steel body th thick whose rim (rim wide, h over the field) runs round the edge, and the field let into it.
    out: a direction, or a function of a point, that says which side is outside; mats: the field's paint, or a list with one for each row of cells
    returns the frame maker f(row, column) (both may be fractions) for bolts on the field"""
    R = [[V(p) for p in r] for r in rows]; n, m = len(R), len(R[0]); out_ = out if callable(out) else (lambda p: V(out)); mats = [mats] * (n - 1) if isinstance(mats, str) else mats
    C = lambda i, j: (R[i + 1][j + 1] - R[i][j]).cross(R[i + 1][j] - R[i][j + 1])      # normal of a cell
    def nn(i, j):
        s = V((0, 0, 0))
        for a in (i - 1, i):
            for b in (j - 1, j):
                if 0 <= a < n - 1 and 0 <= b < m - 1: s = s + C(a, b).normalized()
        s = s.normalized(); return s if s.dot(out_(R[i][j])) > 0 else -s
    N = [[nn(i, j) for j in range(m)] for i in range(n)]; O = [(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, 0, -1)]; L = len(O); pos = {q: i for i, q in enumerate(O)}
    turn = 1 if C(0, 0).dot(N[0][0]) > 0 else -1; g = lambda q: R[q[0]][q[1]]
    def inset(d):
        o = {}
        for q, (i, j) in enumerate(O):
            u, v = (R[i][j] - g(O[q - 1])).normalized(), (g(O[(q + 1) % L]) - R[i][j]).normalized(); nu, nv = N[i][j].cross(u).normalized(), N[i][j].cross(v).normalized(); e = (nu + nv).normalized(); o[i, j] = R[i][j] + e * inset.s * d / max(.45, e.dot(nu))
        return o
    inset.s = 1; mid = sum((p for r in R for p in r), V((0, 0, 0))) / (n * m); size = lambda o: sum((o[q] - mid).length for q in O)
    if size(inset(.05)) > size({q: g(q) for q in O}): inset.s = -1
    I = inset(rim); I2 = inset(rim + inner); I3 = inset(rim + inner + seam); lay = lambda o, z: [o[q] + N[q[0]][q[1]] * z for q in O]; E = {q: g(q) for q in O}
    # the steel body: back, outer edge, rim, inner wall
    rings = [lay(inset(.02), -th), lay(E, -th * .85), lay(E, h), lay(I, h), lay(I2, -.03)]; pts = [p for r in rings for p in r]; F = [(a * L + q, a * L + (q + 1) % L, (a + 1) * L + (q + 1) % L, (a + 1) * L + q) for a in range(4) for q in range(L)]; hide = set(range(L)); inside = {}
    for i in range(n):
        for j in range(m):
            if (i, j) not in pos: inside[i, j] = len(pts); pts += [R[i][j] - N[i][j] * th, R[i][j] - N[i][j] * .03]
    vid = lambda q, top: (4 * L if top else 0) + pos[q] if q in pos else inside[q] + top
    for i in range(n - 1):
        for j in range(m - 1):
            c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; hide.add(len(F)); F.append([vid(q, 1) for q in c])
            if not back: hide.add(len(F))
            F.append([vid(q, 0) for q in c][::-1])
    kw = dict(soft=lambda a, b: True) if soft else {}
    if low: k.solid(pts, F, "steel", hide=hide, high=False)
    k.solid(pts, F, "steel", low=False, wh=wh, **kw)
    # the field
    for lo in ((True, False) if low else (False,)):
        J = I2 if lo else I3
        for mt in dict.fromkeys(mats):
            pts, idx, F, hide = [], {}, [], []; cells = {(i, j) for i in range(n - 1) for j in range(m - 1) if mats[i] == mt}
            def at(q, z):
                if (q, z) not in idx: idx[q, z] = len(pts); pts.append((J[q] if q in pos else g(q)) + N[q[0]][q[1]] * z)
                return idx[q, z]
            for i, j in sorted(cells):
                c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; F.append([at(q, 0) for q in c]); hide.append(len(F)); F.append([at(q, -.05) for q in c][::-1])
                for a, b, nb in ((c[0], c[1], (i - 1, j)), (c[1], c[2], (i, j + 1)), (c[2], c[3], (i + 1, j)), (c[3], c[0], (i, j - 1))):
                    if nb not in cells: hide.append(len(F)); F.append([at(a, -.05), at(b, -.05), at(b, 0), at(a, 0)])
            k.solid(pts, F, mt, hide=hide if lo else (), low=lo, high=not lo, wh=min(wh, .012), **kw)
    G = lambda i, j: I2[i, j] if (i, j) in I2 else R[i][j]
    def frame(r, c):
        i, j = min(int(r), n - 2), min(int(c), m - 2); f, e = r - i, c - j; a, b = G(i, j).lerp(G(i, j + 1), e), G(i + 1, j).lerp(G(i + 1, j + 1), e); u = (G(i, j + 1) - G(i, j)).normalized(); w = C(i, j).normalized(); w = w if w.dot(N[i][j]) > 0 else -w; return B.Frame(a.lerp(b, f), u, w.cross(u), w)
    return frame


def curve3(p, t): a, b, c, d = map(V, p); s = 1 - t; return a * s ** 3 + b * 3 * s * s * t + c * 3 * s * t * t + d * t ** 3


def hose(k, p, r0, r1, ribs, mat, n=8, nh=28):
    """a ribbed hose along the curve p (four points): in the game's mesh a crest and a groove for every rib, round ribs in the fine one"""
    m = 200; Q = [curve3(p, i / m) for i in range(m + 1)]; S = [0.]
    for a, b in zip(Q, Q[1:]): S.append(S[-1] + (b - a).length)
    def at(f):
        d = f * S[-1]; i = min(max(next((i for i, s in enumerate(S) if s >= d), m), 1), m); return Q[i - 1].lerp(Q[i], (d - S[i - 1]) / (S[i] - S[i - 1])), (Q[i] - Q[i - 1]).normalized()
    side = ((V(p[3]) - V(p[0])).cross(V(p[1]) - V(p[0]))).normalized()      # the curve lies nearly in a plane, so one side direction does for all rings
    def rings(L, n):
        o = []
        for f, r in L: c, d = at(f); u = (side - d * side.dot(d)).normalized(); w = d.cross(u); o.append([c + (u * math.cos(2 * math.pi * (i + .5) / n) + w * math.sin(2 * math.pi * (i + .5) / n)) * r for i in range(n)])
        return o
    kw = dict(cap0=False, cap1=False); k.loft(rings([(q / (2 * ribs), r1 if q % 2 else r0) for q in range(2 * ribs + 1)], n), mat, high=False, **kw)
    k.loft(rings([((q + v) / ribs, r) for q in range(ribs) for v, r in ((.0, r0), (.10, r0), (.22, r1 - .012), (.36, r1), (.64, r1), (.78, r1 - .012), (.90, r0))] + [(1, r0)], nh), mat, low=False, wh=.004, soft=lambda a, b: True, **kw); return at
