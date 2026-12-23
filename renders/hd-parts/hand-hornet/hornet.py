"""What the two Hornets share. All in the Wasp's metres (Boss 1); setzen.py makes the machine two fifths bigger, as tools/wired-models does."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/hand-boss", "C:/Projekte/machines/renders/hd-parts/hand-thresher"]
from gemein import *
from tteile import curve3
m = lambda p: V((p.x, -p.y, p.z)); X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); same = lambda p: p


def octa(x, zc, hy, hz, c=.32, y=0.):
    """a ring across the x axis with cut corners; sides: 0 right (+y), 1 upper right, 2 top, 3 upper left, 4 left, 5 lower left, 6 bottom, 7 lower right"""
    a = b = 1 - c; return [V((x, y + hy * u, zc + hz * v)) for u, v in ((1, -b), (1, b), (a, 1), (-a, 1), (-1, b), (-1, -b), (-a, -1), (a, -1))]


def bolt(k, p, n, r=.030, h=.08, mat="steel"): k.tube(p, p + n * h, r, mat, n=6, r2=r * .87, low=False, wh=.005)


def shell(k, S, belly, spine=True):
    """the armoured back: S = sections (ridge (x, z), edge (x, y, z)); overlapping scales, the front one in two great plates beside a dark spine"""
    Q = []
    for r, e in S: R, E = V((r[0], 0, r[1])), V(e); Q.append([R, R.lerp(E, .54) + V((0, .10, .13)), E, E + V((-.02, -.16, -.32))])
    st = lambda i, f, up=0.: [p + V((-.3, 0 if j == 0 else .75, 1 if j < 2 else .1)).normalized() * up for j, p in enumerate(at(Q[i], Q[i + 1], f))]
    k.loft([[q[0], q[1], q[2], q[3], V(b), m(q[3]), m(q[2]), m(q[1])] for q, b in zip(Q, belly)], "black", wh=.02, fold=0); k.mid = V((-.1, 0, -.9)); n = len(Q) - 2
    for i in range(n):
        L = .06 + .04 * (i > 0)
        for f0, f1, mat, h in ((.20, 1, "red", .050), (0, .175, "yellow" if i == n - 1 else "gun", .058)):
            a, b = st(i, f0, L * (1 - f0)), st(i, f1, L * (1 - f1)); k.skin([[g(a[j]), g(a[j + 1]), g(b[j + 1]), g(b[j])] for g in (same, m) for j in range(3)], h, mat, inset=.012, h0=-.08, wh=.018)
    a, b = st(n, .02, .10), st(n, 1.); w = lambda q, t: q[0].lerp(q[1], t)
    for g in (same, m): k.skin([[g(w(a, .20)), g(a[1]), g(b[1]), g(w(b, .20))]] + [[g(a[j]), g(a[j + 1]), g(b[j + 1]), g(b[j])] for j in (1, 2)], .062, "red", inset=.014, h0=-.08, wh=.022)
    if spine:      # the dark ridge between them, with a row of steel ribs
        k.skin([[g(a[0]), g(w(a, .165)), g(w(b, .165)), g(b[0])] for g in (same, m)], .030, "gun", inset=.0, h0=-.06, wh=.012)
        for f in (.14, .24, .34, .44): c, d = at(a, b, f), at(a, b, f + .05); k.skin([[g(c[0]), g(w(c, .13)), g(w(d, .13)), g(d[0])] for g in (same, m)], .068, "steel", inset=0, h0=.0, low=False, wh=.008)
    for g in (same, m):
        for i, f, t in ((n, .10, .72), (n, .93, .72), (n, .10, .30), (n, .93, .30)):
            q = st(i, f, .10 * (1 - f)); p = g(q[0].lerp(q[1], t) if t < .5 else q[1].lerp(q[2], t)); u = (g(q[2]) - g(q[1])) if t >= .5 else (g(q[1]) - g(q[0])); nn = u.cross(X); nn = nn if nn.z > 0 else -nn; bolt(k, p, nn.normalized(), h=.088)
    return st, n


def window(k, s, x, P, glow=True):
    """the dark opening beside the head: a framed recess with a glowing field in it; P its outline (y, z)"""
    c = sum((V((0, *p)) for p in P), V()) / len(P); q = lambda f, dx: [V((dx, s * (c.y + (p[0] - c.y) * f), c.z + (p[1] - c.z) * f)) for p in P]
    k.loft([q(1, x - .55), q(1, x - .03), q(.95, x), q(.76, x), q(.72, x - .07)], "gun", cap0=False, cap1=False, wh=.012); k.loft([q(.75, x - .10), q(.75, x - .068)], "hole", cap0=False, wh=.002)
    if glow: k.loft([q(.52, x - .08), q(.50, x - .045)], "lamp", cap0=False, low=False, wh=.006)


def sockets(k, y1=2.10):
    """what the engines turn in, round about their axis"""
    for s in (1, -1):
        r = lambda q, y: [V((q * math.cos(2 * math.pi * i / 16), s * y, -.637 + q * math.sin(2 * math.pi * i / 16))) for i in range(16)]
        k.loft([r(.88, 1.0), r(.82, y1 - .30), r(.82, y1 - .08), r(.76, y1), r(.60, y1), r(.58, y1 - .10)], "gun", cap0=False, cap1=False, wh=.018); k.loft([r(.60, y1 - .12), r(.60, y1 - .07)], "hole", cap0=False, hide=range(16), wh=.003)
        k.loft([r(.80, y1 - .36), r(.866, y1 - .34), r(.862, y1 - .22), r(.80, y1 - .20)], "steel", cap0=False, cap1=False, low=False, wh=.010)


def leaf(k, o, d, w, L, W, s, th=.11):
    """a wing plate from o along d, w across it towards the leading edge: dark core, red plates on both faces, a steel leading edge that runs into the tip"""
    o, d = V(o), V(d).normalized(); w = V(w); w = (w - d * w.dot(d)).normalized(); g = same if s > 0 else m; o, d, w = g(o), g(d), g(w)
    lo = lambda a: -W * (.36 + .16 * min(a / .5, 1)) + max(0, a - .80) * W * 2.2; hi = lambda a: W * (.36 + .06 * min(a / .55, 1) - .10 * max(0, a - .55)); n = d.cross(w)
    F = B.Frame(o, d, w, n); G = B.Frame(o, d, w, -n); C = [(0, lo(0)), (.5 * L, lo(.5)), (.80 * L, lo(.80)), (.97 * L, lo(.97)), (1.06 * L, hi(1.) * .9), (.55 * L, hi(.55)), (0, hi(0))]
    k.loft([[F(a, b, h) for a, b in C] for h in (-th / 2, th / 2)], "black", wh=.018)
    e = lambda a, t: (a * L, lo(a) + .045 + (hi(a) - .30 * W - lo(a) - .045) * t); z = lambda a, t: (a * L, hi(a) - W * (.25 - .215 * t))
    for Q in (F, G):
        for a0, a1, mid in ((.10, .535, (.5,)), (.560, .955, (.80,))): k.plate(Q, [e(a0, 0), *[e(q, 0) for q in mid], e(a1, 0), e(a1, 1), e(a0, 1)], th / 2 + .040, "red", h0=0, low=False, wh=.014)
        k.plate(Q, [z(.05, 0), z(.55, 0), z(1., 0), (1.045 * L, hi(1.) * .82), z(.55, 1), z(.05, 1)], th / 2 + .044, "steel", h0=0, low=False, wh=.012); k.plate(Q, [e(.03, 0), e(.08, 0), e(.08, 1), e(.03, 1)], th / 2 + .040, "yellow", h0=0, low=False, wh=.008)
        k.bolts(Q, [e(a, t) for a in (.15, .49, .60) for t in (.12, .88)], r=.028, h=th / 2 + .055)


def spike(k, a, b, r=.17, foot=.26):
    """a long gilded thorn in a dark socket"""
    a, b = V(a), V(b); d = (b - a).normalized(); k.tube(a, b, r, "yellow", n=6, r2=.012, cap0=False, wh=.012); k.tube(a - d * .10, a + d * foot, r * 1.65, "gun", n=8, r2=r * 1.35, cap0=False, wh=.016); k.tube(a + d * (foot - .10), a + d * (foot - .03), r * 1.52, "steel", n=8, cap0=False, low=False, wh=.008)


def scales(k, R, looks, front, lift=.08):
    """Boss 1's scales over the rings R: looks = for each piece the parts (from, to, paint) of the back, front those of the belly"""
    k.loft(R, "black", wh=.02, fold=0)
    for i, L in enumerate(looks):
        for f0, f1, mat in L: wrap(k, *(grow(at(R[i], R[i + 1], f), lift * f) for f in (f0, f1)), RED, .050, mat, inset=.012, h0=-.09, wh=.018)
        for f0, f1, mat in front[i]: wrap(k, at(R[i], R[i + 1], f0), at(R[i], R[i + 1], f1), FRONT, .045, mat, inset=.010, wh=.014)


def collar(k, x, z, back=.65):
    """the round seat of the sting, whose node stands at (x, z)"""
    o = lambda f, a: [V((x + a, f * math.cos(math.pi * (i + .5) / 4), z + f * math.sin(math.pi * (i + .5) / 4))) for i in range(8)]
    k.loft([o(.62, -back), o(.62, -.02), o(.55, .06), o(.42, .06), o(.40, -.04)], "gun", cap0=False, cap1=False, wh=.018); k.loft([o(.45, -.10), o(.45, -.03)], "hole", cap0=False, hide=range(8), wh=.003)
    k.bolts(B.Frame((x + .06, 0, z), Y, Z, X), [(.485 * math.cos(math.pi * (i + .5) / 4), .485 * math.sin(math.pi * (i + .5) / 4)) for i in range(8)], r=.026, h=.024)


def neck(k):
    k.loft([ringx(.42, -.10, z=-.12, n=12), ringx(.62, .30, z=-.14, n=12), ringx(.66, .9, z=-.16, n=12)], "gun", cap0=False, cap1=False, wh=.02)
    for r, x0 in ((.52, .08), (.60, .28)): k.loft([ringx(q, x, z=-.13, n=12) for q, x in ((r - .03, x0), (r + .05, x0 + .03), (r + .05, x0 + .09), (r - .03, x0 + .12))], "steel", cap0=False, cap1=False, low=False, wh=.012)


def tube_end(k, p, d, r=.16):
    """the gilded nut a hose ends in"""
    p, d = V(p), V(d).normalized(); k.tube(p - d * .10, p + d * .12, r, "yellow", n=6, cap0=False, wh=.014)


def rings_box(z, f, r, w): return [V((x, y, z)) for x, y in ((f, -.52 * w), (f, .52 * w), (f * .42, w), (r * .42, w), (r, .52 * w), (r, -.52 * w), (r * .42, -w), (f * .42, -w))]


def kopf(k, t, nose, x, s_, q_, l_, c_, k_, mark=False):
    """an insect's head from its corners: crown, bridge of the nose, tip (the eye box stands there), and to the right side of it: temple, back of the skull above and below, chin, cheek"""
    T_, N, X = V(t), V(nose), V(x); W_ = lambda s: [V((p[0], s * p[1], p[2])) for p in (s_, q_, l_, c_, k_)]
    k.hull([T_, N, X] + W_(1) + W_(-1), "black", wl=.014, wh=.022, fold=0); mid = k.mid.copy()
    lo, up, chk, snout = [], [], [], []
    for s in (1, -1):
        S, Q, L, C, K = W_(s); P = patch(S, N, T_)
        up.append([P(.03, .03), P(1, .03), T_] if mark else [P(.05, .60), P(1, .29), T_]); lo.append([P(.04, .36), P(1, .04), P(1, .26), P(.05, .57)]); mark or up.append([P(.03, .03), P(.93, .03), P(.03, .33)])
        # the face below the brow's edge: red brow, a dark band that falls towards the nose with the glowing eye in it, red cheek; the shield between the eyes runs over both halves
        E_ = patch(S, N, K); M_, K2, N2 = N.lerp(K, .72), K.lerp(S, .24), N.lerp(X, .36); chk.append([N, N2, M_]); snout += [[K2, M_, K], [M_, N2, N.lerp(X, .62), K.lerp(X, .42), K]]
        k.mid = mid; k.skin([[E_(.0, .0), E_(1, .0), E_(1, .24), E_(.0, .05)]], .075, "red", inset=.012, wh=.020); k.skin([[E_(.0, .06), E_(1, .25), E_(1, .50), E_(.0, .34)]], .030, "gun", inset=.006, wh=.010); k.skin([[E_(.0, .35), E_(1, .51), M_, K2]], .060, "red", inset=.012, wh=.018)
        c = E_(.5, .28); n = (N - S).cross(K - S).normalized(); n = n if n.dot(c - mid) > 0 else -n; u = (N - S).normalized(); F = B.Frame(c, u, n.cross(u), n); ab_ = lambda s_, t: ((E_(s_, t) - c).dot(F.u), (E_(s_, t) - c).dot(F.v))
        k.plate(F, [ab_(*q) for q in ((.10, .120), (.50, .195), (.93, .280), (.90, .400), (.70, .425), (.40, .375), (.16, .285))], .058, "lamp", h0=.0, taper=.012, wh=.010)
        for g in (.28, .43, .58, .73): k.plate(F, [ab_(*q) for q in ((g + .030, .10 + g * .18), (g + .044, .10 + g * .18), (g + .014, .33 + g * .16), (g, .33 + g * .16))], .074, "black", h0=.03, low=False, wh=.003)
        # the back of the skull: a red plate each side of a dark band with louvres
        k.mid = mid; k.panel([T_, S, Q], "red", inset=.07, h=.05, wh=.016)
        k.skin([[S, K, C], [S, C, L, Q]], .050, "gun", inset=.02, wh=.016); G = patch(S, C, L); c = G(.42, .30); f = (C - S).normalized(); nn = (C - S).cross(L - S).normalized(); nn = nn if nn.y * s > 0 else -nn; v = nn.cross(f); v = v if v.z > 0 else -v; F = B.Frame(c, f, v, nn)
        for i in range(3): k.plate(F, [(-.62 + i * .36, -.24), (-.46 + i * .36, -.24), (-.34 + i * .36, .24), (-.50 + i * .36, .24)], .075, "yellow", h0=.02, taper=.012, wh=.010)
        for p in (P(.12, .60), P(.93, .60), E_(.10, .52), E_(.80, .60)): nn = (N - S).cross((T_ if (p - S).dot((N - S).cross(T_ - S)) ** 2 < 1e-6 else K) - S).normalized(); nn = nn if nn.dot(p - mid) > 0 else -nn; k.tube(p, p + nn * .082, .030, "steel", n=6, r2=.026, low=False, wh=.005)
    k.mid = mid; k.skin(up, .060, "red", inset=.014, wh=.022); 
    if not mark: k.skin(lo, .066, "yellow", inset=.010, wh=.016)      # one yellow band across the forehead
    else:      # or the mark: a dark shield with two yellow chevrons
        k.skin([[(P := patch(W_(s)[0], N, T_))(.22, .16), P(1, .06), P(1, .80), P(.34, .62)] for s in (1, -1)], .078, "gun", inset=.004, h0=.02, wh=.012)
        for a, f, w in ((.34, .15, .17), (.42, .45, .15)): k.skin([[(P := patch(W_(s)[0], N, T_))(a, f + .08), P(1, f), P(1, f + w), P(a, f + .08 + w * .8)] for s in (1, -1)], .098, "yellow", inset=.004, h0=.05, wh=.008)
    k.skin(chk, .060, "red", inset=.014, wh=.022); k.skin(snout[0::2], .045, "gun", inset=.014, wh=.018); k.skin(snout[1::2], .050, "red", inset=.014, wh=.018); k.skin([[N.lerp(X, .66), X, K_.lerp(X, .48)] for K_ in (W_(1)[4], W_(-1)[4])], .058, "steel", inset=.010, wh=.014)
    (L, C), (L1, C1) = (W_(s)[2:4] for s in (1, -1)); k.panel([L, C, C1, L1], "gun", inset=.05, h=.04, wh=.016); F = B.Frame((L + L1 + C + C1) / 4, (0, 1, 0), (C - L).normalized().cross(V((0, 1, 0))).cross(V((0, 1, 0))), (0, 0, -1)); [k.rect(F, -.42, .42, -.75 + i * .30, -.60 + i * .30, .058, "yellow", h0=.02, low=False, wh=.010) for i in range(5)]


def ribbed(k, p, r0, r1, ribs, seg=11, n=8):
    """a ribbed hose along the curve p (four points): smooth and round in the game's mesh, its ribs, steel over dark grooves, come from the fine one"""
    P = [curve3(p, i / 200) for i in range(201)]; S = [0.]; [S.append(S[-1] + (b - a).length) for a, b in zip(P, P[1:])]; side = ((V(p[3]) - V(p[0])).cross(V(p[1]) - V(p[0]))).normalized()
    def ring(f, r, n):
        i = min(max(next((i for i, x in enumerate(S) if x >= f * S[-1]), 200), 1), 200); d = (P[i] - P[i - 1]).normalized(); u = (side - d * side.dot(d)).normalized(); w = d.cross(u); c = P[i - 1].lerp(P[i], (f * S[-1] - S[i - 1]) / (S[i] - S[i - 1])); return [c + (u * math.cos(2 * math.pi * (j + .5) / n) + w * math.sin(2 * math.pi * (j + .5) / n)) * r for j in range(n)]
    kw = dict(cap0=False, cap1=False); k.loft([ring(i / seg, r1 * 1.02, n) for i in range(seg + 1)], "rubber", high=False, **kw); k.loft([ring(i / 40, r0, 20) for i in range(41)], "rubber", low=False, wh=.002, **kw)
    for q in range(ribs): k.loft([ring((q + v) / ribs, r, 20) for v, r in ((.16, r0 * .97), (.26, r1 * .97), (.40, r1), (.62, r1), (.76, r1 * .97), (.86, r0 * .97))], "gun", low=False, wh=.003, **kw)


def go(name, piece, build, edge=.030, ao=.32): k = B.Kit(name, W + "hand-hornet/" + piece + "/bau/"); k.mid = V((0, 0, 0)); build(k); k.run(int(sys.argv[sys.argv.index("--") + 1]), ext=.075, dist=.16, ao=ao, edge=edge)
