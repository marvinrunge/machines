"""What the two Bosses share: rings of a curled body, scales that overlap, the standing blade, the pieces of a head."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
from turm_teile import face

PROF = ((1, -.34), (1, .34), (.70, .96), (.30, 1), (0, .46), (0, -.46), (.30, -1), (.70, -.96))
RED, FRONT = (6, 7, 0, 1, 2), (3, 4, 5)      # sides of a ring: back and flanks, belly


def ring8(o, i, w, prof=PROF):
    """eight corners between the back point o and the belly point i, both (x, z); w half width. side 0 the back, 2 and 6 the flanks, 4 the belly"""
    return [V((i[0] + (o[0] - i[0]) * u, y * w, i[1] + (o[1] - i[1]) * u)) for u, y in prof]


def grow(r, d):
    """the ring's corners moved outwards by d"""
    c = sum(r, V()) / len(r); return [p + (p - c).normalized() * d for p in r]


def scale(k, r0, r1, sides, h, mat, lift=.07, **kw):
    """a scale of the back: its end r1 stands off and covers the next one's start"""
    wrap(k, r0, grow(r1, lift), sides, h, mat, h0=-.07, **kw)


def louvre(k, F, a0, a1, b0, b1, n, lift, h=.045, w=.05, mat="steel", low=False):
    """a flat louvre on a plate of height lift: dark field, frame, leaning slats"""
    G = B.Frame(F.o + F.n * lift, F.u, F.v, F.n); k.rect(G, a0 - w, a1 + w, b0 - w, b1 + w, .006, "hole", h0=-.02, low=False, wh=.002); p = (b1 - b0) / n
    for x0, x1, y0, y1 in ((a0 - w, a1 + w, b0 - w, b0), (a0 - w, a1 + w, b1, b1 + w), (a0 - w, a0, b0, b1), (a1, a1 + w, b0, b1)): k.rect(G, x0, x1, y0, y1, h, "gun", h0=-.02, low=low, wh=.010)
    for i in range(n): b = b0 + p * i; q = [G(a0, b + p * .16, h * .95), G(a1, b + p * .16, h * .95), G(a1, b + p * .70, h * .45), G(a0, b + p * .70, h * .45)]; k.loft([[v - G.n * h * .4 for v in q], q], mat, low=False, wh=min(.012, p * .1))


def patch(a, b, c):
    """point(s, t) in a triangle: s along a-b, t towards c"""
    return lambda s, t: a.lerp(b, s).lerp(c, t)


def wing(k, x, a, b, c, d, s, th=.075, fx=0.):
    """the standing blade: root a (inside) b (outside), tip c (outside) d (inside) as (y, z); red rim, dark face, yellow stripe on both sides; fx: how far the tip lies in front"""
    A, B_, C, D = (V((*p, 0)) for p in (a, b, c, d))
    def Q(u, v, e): p = A.lerp(B_, u).lerp(D.lerp(C, u), v); return V((x + fx * v + e, s * p.x, p.y))
    def slab(P, t, mat, **kw): k.loft([[Q(u, v, -t) for u, v in P], [Q(u, v, t) for u, v in P]], mat, **kw)
    slab([(0, 0), (1, 0), (1, .95), (.55, 1.03), (0, .97)], th / 2, "red", wh=.012); slab([(.17, .02), (.83, .02), (.83, .93), (.55, .97), (.17, .935)], th / 2 + .012, "gun", low=False, wh=.005)
    slab([(.38, .03), (.62, .03), (.62, .90), (.38, .89)], th / 2 + .024, "yellow", low=False, wh=.005)


def skull(k, t, nose, x, s_, q_, l_, c_, k_, mark=False):
    """an insect's head from its corners: crown, bridge of the nose, tip (the eye box stands there), and to the right side of it: temple, back of the skull above and below, chin, cheek"""
    T_, N, X = V(t), V(nose), V(x); W_ = lambda s: [V((p[0], s * p[1], p[2])) for p in (s_, q_, l_, c_, k_)]
    k.hull([T_, N, X] + W_(1) + W_(-1), "black", wl=.014, wh=.022, fold=0); mid = k.mid.copy()
    lo, up, chk, snout = [], [], [], []
    for s in (1, -1):
        S, Q, L, C, K = W_(s); P = patch(S, N, T_)
        e = .03 if mark else .30; up.append([P(.03, e), P(1, e), T_]); lo.append([P(.03, .04), P(1, .04), P(1, .26), P(.03, .26)])
        # the face below the brow's edge: red brow, a dark band that falls towards the nose with the glowing eye in it, red cheek; the shield between the eyes runs over both halves
        E_ = patch(S, N, K); M_, K2, N2 = N.lerp(K, .72), K.lerp(S, .24), N.lerp(X, .36); chk.append([N, N2, M_]); snout += [[K2, M_, K], [M_, N2, N.lerp(X, .62), K.lerp(X, .42), K]]
        k.mid = mid; k.skin([[E_(.0, .0), E_(1, .0), E_(1, .24), E_(.0, .05)]], .075, "red", inset=.012, wh=.020); k.skin([[E_(.0, .06), E_(1, .25), E_(1, .50), E_(.0, .34)]], .030, "gun", inset=.006, wh=.010); k.skin([[E_(.0, .35), E_(1, .51), M_, K2]], .060, "red", inset=.012, wh=.018)
        c = E_(.5, .28); n = (N - S).cross(K - S).normalized(); n = n if n.dot(c - mid) > 0 else -n; u = (N - S).normalized(); F = B.Frame(c, u, n.cross(u), n); ab_ = lambda s_, t: ((E_(s_, t) - c).dot(F.u), (E_(s_, t) - c).dot(F.v))
        k.plate(F, [ab_(*q) for q in ((.10, .120), (.50, .195), (.93, .280), (.90, .400), (.70, .425), (.40, .375), (.16, .285))], .058, "lamp", h0=.0, taper=.012, wh=.010)
        for g in (.28, .43, .58, .73): k.plate(F, [ab_(*q) for q in ((g + .030, .10 + g * .18), (g + .044, .10 + g * .18), (g + .014, .33 + g * .16), (g, .33 + g * .16))], .074, "black", h0=.03, low=False, wh=.003)
        # the back of the skull: a red plate each side of a dark band with louvres
        k.mid = mid; k.panel([T_, S, Q], "red", inset=.07, h=.05, wh=.016)
        k.skin([[S, K, C], [S, C, L, Q]], .050, "gun", inset=.02, wh=.016); G = patch(S, C, L); c = G(.42, .30); f = (C - S).normalized(); nn = (C - S).cross(L - S).normalized(); nn = nn if nn.y * s > 0 else -nn; v = nn.cross(f); v = v if v.z > 0 else -v; F = B.Frame(c, f, v, nn)
        for i in range(3): k.plate(F, [(-.62 + i * .36, -.24), (-.46 + i * .36, -.24), (-.34 + i * .36, .24), (-.50 + i * .36, .24)], .075, "yellow" if mark else "lamp", h0=.02, taper=.012, wh=.010)
        for p in (P(.12, .60), P(.93, .60), E_(.10, .52), E_(.80, .60)): nn = (N - S).cross((T_ if (p - S).dot((N - S).cross(T_ - S)) ** 2 < 1e-6 else K) - S).normalized(); nn = nn if nn.dot(p - mid) > 0 else -nn; k.tube(p, p + nn * .082, .030, "steel", n=6, r2=.026, low=False, wh=.005)
    k.mid = mid; k.skin(up, .060, "red", inset=.014, wh=.022); 
    if not mark: k.skin(lo, .066, "yellow", inset=.010, wh=.016)      # one yellow band across the forehead
    else:      # or the mark: a dark shield with two yellow chevrons
        k.skin([[(P := patch(W_(s)[0], N, T_))(.70, .40), P(1, .36), P(1, .84), P(.66, .70)] for s in (1, -1)], .078, "gun", inset=.004, h0=.02, wh=.012)
        for f in (.42, .56): k.skin([[(P := patch(W_(s)[0], N, T_))(.75, f - .03 + .06), P(1, f), P(1, f + .085), P(.73, f + .115)] for s in (1, -1)], .098, "lamp", inset=.004, h0=.05, wh=.008)
    k.skin(chk, .060, "red", inset=.014, wh=.022); k.skin(snout, .045, "gun", inset=.014, wh=.018)
    for s in (1, -1):
        P = patch(N, W_(s)[4], X)
        for t in (.40, .47): k.skin([[P(.34, t), P(.74, t), P(.74, t + .035), P(.34, t + .035)]], .064, "steel", inset=0, h0=.02, low=False, wh=.006)
    (L, C), (L1, C1) = (W_(s)[2:4] for s in (1, -1)); k.panel([L, C, C1, L1], "gun", inset=.05, h=.04, wh=.016); F = B.Frame((L + L1 + C + C1) / 4, (0, 1, 0), (C - L).normalized().cross(V((0, 1, 0))).cross(V((0, 1, 0))), (0, 0, -1)); [k.rect(F, -.42, .42, -.75 + i * .30, -.60 + i * .30, .058, "yellow", h0=.02, low=False, wh=.010) for i in range(5)]
