"""What the walker's pieces share: the Gorilla's helpers and plates that follow a Haut (formen.py)."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/hand-gorilla", "C:/Projekte/machines/renders/hd-parts/hand-laeufer"]
from gteile import *
from formen import *
VF = lambda t: B.Frame(*(tuple(q) for q in t))


def kern(k, h, th, vs, d, mat="black", cap0=True, cap1=True):
    """the dark body under the plates, d below the skin"""
    R = lambda vs, th: [[V(p - n * d) for p, n in zip(*h.at(np.full(len(th), v), np.array(th, float)))] for v in vs]
    k.loft(R(vs, th), mat, cap0=cap0, cap1=cap1, high=False); t = dense(list(th) + [th[0] + 360], 4)[:-1]; k.loft(R(dense(vs, 4), t), mat, low=False, soft=lambda i, j: True, fold=0, wh=.02)


def schale(k, h, v0, v1, t0, t1, th, mat="red", us=4, vs=(0, .33, .67, 1), h0=-.09, lift=None, extra=None, n=6, **kw):
    """a curved plate between the rows v0, v1 and the angles t0, t1 (numbers or functions of v)"""
    f = lambda t, v: t(v) if callable(t) else t
    def P(U, W): v = v0 + (v1 - v0) * W; a, b = f(t0, v), f(t1, v); p, m = h.at(v, a + (b - a) * U); return (p + m * extra(U, W)[..., None] if extra else p), m
    us = np.linspace(0, 1, us + 1) if np.isscalar(us) else np.array(us, float); sheet(k, P, us, vs, th, mat, h0=h0, lift=lift, fine=(dense(us, n), dense(vs, n)), **kw); return P


def rohr(k, h, t0, t1, th, z0, z1, mat="red", us=5, vs=(0, .16, .38, .70, 1), h0=-.05, **kw):
    """a curved plate whose upper and lower edge follow the round: z0, z1 are functions of the angle in degrees"""
    q = np.linspace(0, 1, 400); zz = h.raw(q, 0)[..., 2]; vz = lambda z: np.interp(-z, -zz, q)
    def P(U, W): t = t0 + (t1 - t0) * U; a, b = vz(z0(t)), vz(z1(t)); return h.at(a + (b - a) * W, t)
    us = np.linspace(0, 1, us + 1); sheet(k, P, us, vs, th, mat, h0=h0, fine=(dense(us, 6), dense(vs, 6)), **kw)


def warn(k, F, r, h=.05, h0=-.04, low=True):
    """a warning triangle: yellow plate, a dark rim line, the mark in black"""
    t = lambda q, z: [F(a * q * r, b * q * r, z) for a, b in ((-.90, -.60), (.90, -.60), (.13, .86), (-.13, .86))]
    k.loft([t(1, h0), t(1, h)], "extra", cap0=False, wh=.010, low=low); A, C = t(.86, h - .01), t(.68, h - .01)
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)): q = (A[i], A[j], C[j], C[i]); k.loft([q, [p + F.n * .030 for p in q]], "hole", cap0=False, low=False, wh=.002)
    k.plate(F, [(-.06 * r, -.10 * r), (.06 * r, -.10 * r), (.09 * r, .28 * r), (-.09 * r, .28 * r)], h + .020, "hole", h0=0, low=False, wh=.002); k.rect(F, -.07 * r, .07 * r, -.34 * r, -.20 * r, h + .020, "hole", h0=0, low=False, wh=.002)


def klinge(k, p, s0=.20, s1=.60):
    """a blade as on the crest of the Knight 4: p = root, root, tip, tip; race colour, a dark slot, a steel root"""
    M.blade(k, p, th=.06, mat="red"); a, b, c, d = map(V, p); lo, hi = a.lerp(d, s0), b.lerp(c, s0); l2, h2 = a.lerp(d, s1), b.lerp(c, s1 + .02); M.blade(k, [lo.lerp(hi, .36), lo.lerp(hi, .64), l2.lerp(h2, .62), l2.lerp(h2, .38)], th=.082, mat="gun"); M.blade(k, [a, b, b.lerp(c, .10), a.lerp(d, .10)], th=.10, mat="steel")


def reif(k, rings, mat, **kw):
    """a closed ring: the last section joins the first, so nothing covers its opening (a loft would close it with a disc)"""
    n, m = len(rings[0]), len(rings); k.solid([p for r in rings for p in r], [(i * n + j, i * n + (j + 1) % n, (i + 1) % m * n + (j + 1) % n, (i + 1) % m * n + j) for i in range(m) for j in range(n)], mat, low=False, soft=lambda i, j: i % n == j % n or i // n == j // n, **kw)


def duese(k, top, bot, r0, r1, n=10):
    """a hollow bell from top to bottom: outer wall, lip, dark throat, a restrained glow deep inside"""
    a, b = V(top), V(bot); d = (b - a).normalized(); e = d.cross(V((0, 1, 0))).normalized(); f = d.cross(e); L = (b - a).length; g = lambda t, q, n=n: [a + d * t + (e * math.cos(2 * math.pi * (i + .5) / n) + f * math.sin(2 * math.pi * (i + .5) / n)) * q for i in range(n)]
    k.loft([g(0, r0), g(L * .55, r0 + (r1 - r0) * .72), g(L, r1), g(L + .001, r1 - .07), g(L * .30, r0 * .72)], "gun", cap0=False, high=False); N = 24
    reif(k, [g(0, r0, N), g(L * .30, r0 + (r1 - r0) * .48, N), g(L * .55, r0 + (r1 - r0) * .74, N), g(L * .80, r0 + (r1 - r0) * .92, N), g(L, r1, N), g(L + .001, r1 - .06, N), g(L * .60, r0 * .90, N), g(L * .30, r0 * .70, N)], "steel", wh=0)
    k.loft([g(L * .29, .01, N), g(L * .29, r0 * .71, N), g(L * .60, r0 * .885, N), g(L * .97, r1 - .070, N), g(L * .97, r1 - .055, N), g(L * .60, r0 * .90, N), g(L * .27, r0 * .73, N), g(L * .27, .01, N)], "hole", low=False, wh=0); reif(k, [g(L * .44, r0 * .80 + .015, N), g(L * .44, r0 * .76, N), g(L * .62, r0 * .85, N), g(L * .62, r0 * .90, N)], "lamp", wh=0)
    for t, q, u in ((.20, .32, .020), (.62, .80, .022)): q = r0 + (r1 - r0) * q; reif(k, [g(L * t, q - .02, N), g(L * t + .02, q + u + .012, N), g(L * t + .07, q + u + .016, N), g(L * t + .09, q - .01, N)], "gun", wh=0)
