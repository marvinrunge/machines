"""Parts the military factories 3 and 5 share, grown out of factory 1 (../bau-military-factory): the round hall made of equal sectors, its gate, the tall chimney tower with a head.
A Sector is one side of a regular hall, drawn at angle 0 (its wall looks along +x, the hall's middle is the origin); turned(...) writes further copies of a group with the same texels."""
from bau_teile import *


def turned(folder, group, name, deg=0., at=(0, 0, 0), flip=False):
    """after main(): a copy of a finished group, mirrored (flip), turned about the origin and moved; stands in bau.json as <piece>/<group>@<name>, so that the soft shade knows it as a twin (bau_ao.py)"""
    d = W + folder + "/bau/"; z = np.load(d + group + ".npz"); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); F = np.array([1, -1 if flip else 1, 1.]); M = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])
    np.savez(d + group + "@" + name + ".npz", p=z["p"] * F @ M + np.array(at), n=z["n"] * F @ M, uv=z["uv"])


class Sector:
    """x0, h0: distance and half width of the wall's foot; x1, h1: of its top at height z; x2, h2: of the roof's rim; top: height of the roof's peak"""
    def __init__(s, x0, h0, x1, h1, z, x2, h2, top):
        s.x0, s.h0, s.x1, s.h1, s.z, s.x2, s.h2, s.top = x0, h0, x1, h1, z, x2, h2, top; s.F, s.q, s.H = wall((x0, -h0, 0), (x0, h0, 0), (x1, h1, z), (x1, -h1, z), (1, 0, .3)); s.R, s.r, s.L = wall((x2, -h2, z), (x2, h2, z), (0, .01, top), (0, -.01, top), (.3, 0, 1))
        s.hp = h0 + .26 * h0 / x0      # half width of the plinth: at a corner it meets its neighbour's
        s.T = Frame((0, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, 1))

    def x(s, z): return s.x0 + (s.x1 - s.x0) * z / s.z

    def body(s, k): face(k, [(s.x0, -s.h0, 0), (s.x0, s.h0, 0), (s.x1, s.h1, s.z), (s.x1, -s.h1, s.z)], (1, 0, .3))


def corner_beam(k, S, r=.13, side=1):
    """along the edge between two walls"""
    edge_beam(k, V((S.x0, side * S.h0, .02)), (S.x1, side * S.h1, S.z), r, "gun", out=(1, side * .32, .3), cap0=False, cap1=False)


def terrace(k, S, r=.19, mat="red"):
    """the flat ring round the roof with a beam at its rim"""
    face(k, [(S.x1, -S.h1, S.z), (S.x1, S.h1, S.z), (S.x2, S.h2, S.z), (S.x2, -S.h2, S.z)], (0, 0, 1)); d = r * 1.3; w = lambda x: S.h1 + (S.h2 - S.h1) * (S.x1 - x) / (S.x1 - S.x2)
    edge_beam(k, (S.x1, -S.h1 - .05, S.z + .03), (S.x1, S.h1 + .05, S.z + .03), r, "gun", cap0=False, cap1=False); armour(k, S.T, [(S.x1 - d, -w(S.x1 - d)), (S.x1 - d, w(S.x1 - d)), (S.x2 + .02, S.h2), (S.x2 + .02, -S.h2)], h=.12, bolts=.075, bolt_in=.3)


def wedge(k, S, panel="red", under="black", rib="gun", share=.80, stripe=False, vent=False, r=.15):
    """one sector of the roof: a dark skin, on it a raised panel, a beam along each of its two ridges (half of it belongs to the neighbour)"""
    face(k, [(S.x2, -S.h2, S.z), (S.x2, S.h2, S.z), (0, 0, S.top)], (.3, 0, 1)); w = lambda b: S.h2 * (1 - b / S.L); e = S.L * share
    armour(k, S.R, [(-w(.10), .10), (w(.10), .10), (w(e), e), (-w(e), e)], h=.08, mat=under, gap=.03); g = lambda b: w(b) - S.h2 * .19; b0, b1 = S.L * .075, S.L * min(share - .05, .70)
    if panel == "red":
        m = S.L * .43
        for q in ([(-g(b0), b0), (g(b0), b0), (g(m), m), (-g(m), m)], [(-g(m), m), (g(m), m), (g(b1), b1), (-g(b1), b1)]): armour(k, S.R, q, h=.24, mat=panel, gap=.045, bolts=.08, bolt_in=.32)
    else:
        q = shrink([(-g(b0), b0), (g(b0), b0), (g(b1), b1), (-g(b1), b1)], .03); k.plate(S.R, q, .24, "red", h0=.02, wh=.04); i = shrink(q, S.h2 * .055)
        for c0, c1 in ((None, S.L * .36), (S.L * .36, None)): armour(k, S.R, cut(i, 1, c0, c1), h=.30, mat=panel, gap=.05, h0=.15, bolts=.07, bolt_in=.3)
        for s in (1, -1): a = s * g(b0) * .36; k.rect(S.R, a - .11, a + .11, min(p[1] for p in i) + .1, S.L * .30, .40, "red", h0=.2, wh=.03)
    if stripe: a = g(b0) * .62; k.rect(S.R, -a, a, S.L * .022, S.L * .056, .16, "stripe", h0=.03, wh=.02)
    if vent: a = g(b0) * .42; vents(k, S.R, -a, a, S.L * .15, S.L * .33, n=5, h=.40)
    for s in (1, -1): edge_beam(k, V((S.x2, s * S.h2, S.z)) + V((.02, 0, .06)), V((S.x2, s * S.h2, S.z)).lerp(V((0, 0, S.top)), share + .02) + V((0, 0, .06)), r, rib, out=(.2, s * .1, 1), cap0=False, cap1=False)


def spline(W_, n=3, soft=2):
    """a smooth way through 3D points"""
    W_ = [V(p) for p in W_]; E = [W_[0], *W_, W_[-1]]; c = lambda p, t: .5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t ** 3); Q = [c(E[i:i + 4], j / n) for i in range(len(W_) - 1) for j in range(n)] + [W_[-1]]
    for _ in range(soft): Q = [Q[0]] + [(a + b * 2 + c_) / 4 for a, b, c_ in zip(Q, Q[1:], Q[2:])] + [Q[-1]]
    return Q


def hose(k, pts, r=.2, mat="gun", step=.24, sides=8, clamps=(), n=3):
    """a thick ribbed hose: the game's mesh is a smooth tube, its rings are in the maps; clamps: shares of its length with a steel collar (mesh)"""
    Q = spline(pts, n); pipe(k, Q, r, mat, n=sides, cap=(False, False), wh=0); L = [0.]
    for a, b in zip(Q, Q[1:]): L.append(L[-1] + (b - a).length)

    def at(d): i = max(0, min(len(Q) - 2, next((j for j, l in enumerate(L) if l > d), len(Q)) - 1)); t = (d - L[i]) / (L[i + 1] - L[i]); return Q[i].lerp(Q[i + 1], t), (Q[i + 1] - Q[i]).normalized()
    for i in range(int(L[-1] / step)): p, d = at((i + .5) * step); w = step * .30; k.tube(p - d * w, p + d * w, r * 1.02, mat, n=16, mid=((.5, r * 1.02 + .055),), low=False, wh=.02)
    for t in clamps: p, d = at(L[-1] * t); k.tube(p - d * .13, p + d * .13, r * 1.42, "steel", n=sides, wh=.03)


def vent_bay(k, S, m=1., lean=False):
    """a wall with three ventilators, a dark recess above them and a ribbed hose running through; m: size of the details; lean: fewer triangles, for a hall with many of them. Not mirrored"""
    F, q, H = S.F, S.q, S.H; S.body(k); plinth(k, (S.x0, -S.hp, 0), (S.x0, S.hp, 0), (1, 0, 0), h=.72, t=.26, ends=(False, False)); b1 = .72 + (H - .72) * .52; w = lambda b: S.h0 + (S.h1 - S.h0) * b / H; c = 2.15 * m
    courses(k, F, q, [[-c - .35, .9 * m, c + 1.2 * m]], [.70, b1], h=.17, bolts=.08); up = cut(q, 1, b1, H - .05); a0, a1 = -2.55 * m, .35 * m
    armour(k, F, cut(up, 0, None, a0), h=.17, bolts=.08); armour(k, F, cut(up, 0, a1, w(H) * .62), h=.17, bolts=.08); armour(k, F, cut(up, 0, w(H) * .62, None), h=.17, bolts=.08)
    t = H - .05 - .85 * m; armour(k, F, [(a0, t), (a1, t), (a1, H - .05), (a0, H - .05)], h=.17); armour(k, F, [(a0, b1), (a1, b1), (a1, t), (a0, t)], h=.05, mat="black", gap=.02, wh=.02)
    y = .72 + (b1 - .72) * .56
    for i in (-1, 0, 1): porthole(k, F, i * c, y, .72 * m, h=.30, mat="red" if i else "gun", on=.17, n=11 if lean else 14)
    lamp_strip(k, F, a1 + .75 * m, a1 + 2.35 * m, H - .05 - .62 * m, H - .05 - .30 * m, h=.22, low=False)
    P = lambda a, b, h: F(a * m, b, h); d = t - b1
    hose(k, [P(-3.35, 1.02, .16), P(-3.05, 1.12, .62), P(-2.05, 1.05, .74), P(-1.12, 1.35 * m ** .5, .70), P(-1.08, y + .2, .62), P(-1.75, b1 - .1, .60), P(-1.85, b1 + d * .5, .48), P(-1.25, b1 + d * .72, .40), P(-.55, b1 + d * .72, .30)], r=.21 * m, clamps=(.10, .60), **(dict(sides=6, n=2) if lean else {}))
    k.rect(F, -.80 * m, .05 * m, b1 + d * .42, t - .06, .52, "gun", h0=.02, cut=.16 * m, wh=.04); k.rect(F, -3.95 * m, -3.0 * m, .80, 1.32, .42, "gun", h0=.1, cut=.14, wh=.04)


def plain_bay(k, S):
    """the same wall where a tower hides most of it: plates alone"""
    F, q, H = S.F, S.q, S.H; S.body(k); plinth(k, (S.x0, -S.hp, 0), (S.x0, S.hp, 0), (1, 0, 0), h=.72, t=.26, ends=(False, False)); courses(k, F, q, [[-4.6, 4.6], [-4.2, 4.2]], [.70, .72 + (H - .72) * .52, H - .05], h=.17, bolts=.08)


def gate(k, S, GX, HALF, TOP, DEEP, horn, back):
    """factory 1's portal and guide horns in a leaning wall: GX where the portal's face stands, horn the foot of the horns, back how far its cheeks reach. Mirrored group; stripes need k.stripe"""
    w, zt, c = HALF + .12, TOP + .12, .62; fx = S.x
    for s in (1, -1): face(k, [(fx(0), s * w, 0), (S.x0, s * S.h0, 0), (S.x1, s * S.h1, S.z), (fx(S.z), s * w, S.z)], (1, 0, .3))
    face(k, [(fx(zt), -w, zt), (fx(zt), w, zt), (S.x1, w, S.z), (S.x1, -w, S.z)], (1, 0, .3)); G = Frame((GX, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    door_frame(k, G, HALF, TOP, w=.62, h=.16, depth=1.0, corner=c); k.fine = .4; recess(k, G, HALF, TOP, DEEP, corner=c); k.fine = 1.
    O = [(-HALF - .56, 0), (-HALF - .56, TOP - .02), (-HALF + c - .26, TOP + .56), (HALF - c + .26, TOP + .56), (HALF + .56, TOP - .02), (HALF + .56, 0)]
    for a, b in zip(O, O[1:]): n = V((0, (a[1] - b[1]), (b[0] - a[0]))); n = n if n.dot(V((0, a[0] + b[0], a[1] + b[1] - 2.6))) > 0 else -n; face(k, [(GX - .02, *a), (GX - .02, *b), (back, *b), (back, *a)], n, "red", t=.2)
    I = [(HALF, 0), (HALF, TOP - c), (HALF - c, TOP), (-HALF + c, TOP), (-HALF, TOP - c), (-HALF, 0)]; N = [(p[0] * .93, p[1] * (.955 if p[1] else 1)) for p in I]
    for d in (1.5, 3.0):
        for i in range(5): k.loft([[G(*I[i], -d), G(*N[i], -d), G(*N[i], -d - .35), G(*I[i], -d - .35)], [G(*I[i + 1], -d), G(*N[i + 1], -d), G(*N[i + 1], -d - .35), G(*I[i + 1], -d - .35)]], "gun", cap0=False, cap1=False, hide=(3,), wh=.03)
    for s in (1, -1): Q = Frame((GX - 2.35, s * HALF, 1.9), (1, 0, 0), (0, 0, 1), (0, -s, 0)); k.rect(Q, -.32, .32, -.8, .75, .08, "gun", h0=-.02, wh=.02, low=False); k.rect(Q, -.13, .13, -.65, .6, .10, "lamp", h0=.05, wh=.02, low=False)
    for s in (1, -1):
        y0, y1, h = s * 3.25, s * 4.62, horn; prof = [(h - .3, 0), (h + 3.22, 0), (h + 3.22, .22), (h + 2.05, 1.06), (h - .3, 1.68)]
        k.loft([[V((x, y, z)) for x, z in prof] for y in (y0, y1)], "gun", wh=.07, hide=(0, 4)); m = (y0 + y1) / 2; F = Frame((h + 2.635, m, .64), (0, 1, 0), V((-1.17, 0, .84)).normalized(), (1, 0, 1)); k.rect(F, -.52, .52, -.52, .50, .06, "stripe", h0=-.03, wh=.02, low=False)
        F = Frame((h + .85, m, 1.38), (0, 1, 0), V((-2.35, 0, .62)).normalized(), (0, 0, 1)); armour(k, F, [(-.55, -1.05), (.55, -1.05), (.55, 1.05), (-.55, 1.05)], h=.10, gap=0, bolts=.07, bolt_in=.17)


# ================================================================ the tower: a tall chimney with a wider head
class Tower:
    """nodes Chim (factory 3), Chim01, Chim02 (factory 5): the back along -x. zs top of the shaft, zw widest place, zt mouth"""
    def __init__(s, zs, zw, zt): s.K = [(0, -14.4, -3.4, 5.5), (zs, -9.64, -3.4, 3.12), (zw, -10.46, -2.41, 4.05), (zt, -7.33, -3.4, 1.965)]; s.zs, s.zw, s.zt = zs, zw, zt

    def at(s, z):
        """back, front, half width at height z"""
        for (z0, *a), (z1, *b) in zip(s.K, s.K[1:]):
            if z <= z1 + 1e-6: t = (z - z0) / (z1 - z0); return [p + (q - p) * t for p, q in zip(a, b)]
        return list(s.K[-1][1:])

    def faces(s, k, i, front0=0., lo=None, hi=None):
        """the dark body of part i (0 shaft, 1 skirt, 2 head) between the heights lo and hi, its front only from front0 up"""
        z0 = s.K[i][0] if lo is None else lo; z1 = s.K[i + 1][0] if hi is None else hi; (b0, f0, y0), (b1, f1, y1) = s.at(z0), s.at(z1); P = lambda x, y, z: V((x, y, z))
        face(k, [P(b0, -y0, z0), P(b0, y0, z0), P(b1, y1, z1), P(b1, -y1, z1)], (-1, 0, 0))
        for q in (1, -1): face(k, [P(b0, q * y0, z0), P(f0, q * y0, z0), P(f1, q * y1, z1), P(b1, q * y1, z1)], (0, q, 0))
        a = max(front0, z0)
        if a < z1: _, fa, ya = s.at(a); face(k, [P(fa, -ya, a), P(fa, ya, a), P(f1, y1, z1), P(f1, -y1, z1)], (1, 0, 0))

    def course(s, k, z0, z1, e0, e1, low=.32, up=.20, dents=(), mark=None, bolts=True):
        """grey armour folded round the back between z0 and z1, its ends on the sides at x = e0 (below) and e1 (above); mark: "yellow" or "stripe", a marked plate at its front end"""
        (B0, _, Y0), (B1, _, Y1) = s.at(z0), s.at(z1); P = lambda x, y, z: V((x, y, z)); q = [[P(e0, t * Y0, z0), P(B0, t * Y0, z0), P(B1, t * Y1, z1), P(e1, t * Y1, z1)] for t in (1, -1)]; lean, side = (B1 - B0) / (z1 - z0), (Y0 - Y1) / (z1 - z0)
        N = [V((0, 1, side)), V((-1, 1, (lean + side) / 1.6)), V((-1, -1, (lean + side) / 1.6)), V((0, -1, side))]; out = lambda R, d: [p + v * d for p, v in zip(R, N)]
        o = [q[0][0], q[0][1], q[1][1], q[1][0]]; u = [q[0][3], q[0][2], q[1][2], q[1][3]]; R = [out(o, -.05), out(o, low), out(u, up), out(u, -.05)]; st = [(0, 0., 0., 0.)]
        for i, D in ((0, dents), (1, ()), (2, [(1 - t, *r) for t, *r in dents])):
            l = (o[i + 1] - o[i]).length; e = 1 if i == 0 else -1
            for t, w, hoch, ein in sorted(D): st += [(i, t - w / l, 0., 0.), *sorted([(i, t - e * .25 * w / l, hoch, ein), (i, t + e * .35 * w / l, hoch * .8, ein * .8)]), (i, t + w / l, 0., 0.)]
            st.append((i, 1., 0., 0.))
        pts = []
        for j, r in enumerate(R):
            for i, t, hoch, ein in st: p = r[i].lerp(r[i + 1], t) + (V((0, 0, hoch)) if j < 2 else V()) - (N[i].lerp(N[i + 1], t) * ein if j == 1 else V()); pts.append(V((p.x, p.y, max(p.z, 0.))))
        n = len(st); k.solid(pts, [(r * n + i, r * n + i + 1, (r + 1) % 4 * n + i + 1, (r + 1) % 4 * n + i) for r in range(4) for i in range(n - 1)] + [(0, n, 2 * n, 3 * n), (n - 1, 2 * n - 1, 3 * n - 1, 4 * n - 1)], "extra", hide=range(3 * (n - 1), 4 * (n - 1)), wh=.055, fold=0)
        a, c = R[1], R[2]
        for t, i, j in ((1, 0, 1), (-1, 3, 2)):
            S, w, hh = wall(a[j], a[i], c[i], c[j]); S = S if S.n.y * t > 0 else Frame(S.o, S.u, S.v, -S.n); hin, vor = [((v[0][0] + v[1][0]) / 2, hh / 2) for v in ((w[0], w[3]), (w[1], w[2]))]; d = 1 if hin[0] > vor[0] else -1
            if mark: armour(k, S, [w[1], (w[1][0] + d * 1.45, w[1][1]), (w[2][0] + d * 1.45, w[2][1]), w[2]], h=.07, mat=mark, gap=.12, h0=-.04, wh=.03)
            elif bolts: bolt(k, S, vor[0] + d * .6, hh / 2, .09, 0)
            if bolts: bolt(k, S, hin[0] - d * .6, hh / 2, .09, 0)
        if bolts:
            S, w, hh = wall(a[1], a[2], c[2], c[1]); S = S if S.n.x < 0 else Frame(S.o, S.u, S.v, -S.n)
            for e in (-1, 1): bolt(k, S, e * (min(abs(w[1][0]), abs(w[2][0])) - .55), hh / 2, .09, 0)

    def side(s, k, i, back, rows=(), h=.15, bolts=.085, lo=None, hi=None):
        """red armour on both sides of part i, from the slanting line back = (x below, x above) to the front edge; rows: heights of its joints"""
        z0 = s.K[i][0] if lo is None else lo; z1 = s.K[i + 1][0] if hi is None else hi; (b0, f0, y0), (b1, f1, y1) = s.at(z0), s.at(z1)
        for t in (1, -1):
            F, q, H = wall((b0, t * y0, z0), (f0, t * y0, z0), (f1, t * y1, z1), (b1, t * y1, z1), (0, t, 0)); m = (b0 + f0) / 2; B = lambda z: (z - z0) / (z1 - z0) * H; r = [B(z) for z in (z0, *rows, z1)]
            area = [(back[0] - m, 0), (f0 - m, 0), (f1 - m, H), (back[1] - m, H)]; courses(k, F, area, [[] for _ in r[1:]], r, h=h, gap=.045, bolts=bolts)

    def front(s, k, i, rows=(), lo=None, hi=None, bolts=.085):
        z0 = s.K[i][0] if lo is None else lo; z1 = s.K[i + 1][0] if hi is None else hi; (_, f0, y0), (_, f1, y1) = s.at(z0), s.at(z1); F, q, H = wall((f0, -y0, z0), (f0, y0, z0), (f1, y1, z1), (f1, -y1, z1), (1, 0, 0)); B = lambda v: (v - z0) / (z1 - z0) * H; r = [B(v) for v in (z0, *rows, z1)]
        courses(k, F, q, [[] for _ in r[1:]], r, h=.15, gap=.045, bolts=bolts); return F, H

    def mouth(s, k):
        z, b, f, y = s.K[3]; T = lambda q, d: [V((f + d, -y - d, q)), V((f + d, y + d, q)), V((b - d, y + d, q)), V((b - d, -y - d, q))]
        k.loft([T(z - .55, .20), T(z - .55, .34), T(z - .08, .30), T(z + .06, .18), T(z + .06, -.26), T(z - .04, -.40)], "gun", cap0=False, cap1=False, wh=.05); k.loft([T(z, -.38), T(z - .95, -.47)], "hole", cap0=False, cap1=False, wh=.01); k.loft([T(z - .95, -.57), T(z, -.48)], "hole", cap0=False, cap1=False, wh=.01, low=False)
        for t in (1, -1):
            for x in (b + .5, (b + f) / 2, f - .5): bolt(k, Frame((x, t * (y + .32), z - .3), (1, 0, 0), (0, 0, 1), (0, t, 0)), 0, 0, .08, 0)

    def pipes(s, k, z0, z1, x=(-4.55, -3.95), r=.20):
        """two pipes up each side, held by straps, the second a little shorter; they start inside the hall's roof"""
        y = lambda z: s.at(z)[2]
        for t in (1, -1):
            for x_, e in zip(x, (0, 1.4)): top = z1 - e; pipe(k, [V((x_, t * (y(z0) + .48), z0)), V((x_, t * (y(top) + .48), top)), V((x_, t * (y(top) - .15), top))], r, "gun", n=8, bend=.45, seg=3, rings=((0, .93),), cap=(False, False))
            for z in np.linspace(z0 + 2.0, z1 - 3.0, max(1, int((z1 - z0) / 4))): F, _, _ = wall((x[0], t * y(z), z), (x[1], t * y(z), z), (x[1], t * y(z + 1), z + 1), (x[0], t * y(z + 1), z + 1), (0, t, 0)); w = abs(x[1] - x[0]) / 2 + .32; k.rect(F, -w, w, -.16, .16, .76, "steel", h0=.12, wh=.03)


# ================================================================ the labs' way in, as in ../bau-civilian-lab/vorn (whose door leaves fit)
def lab_door(k, door, front, back, half=3.43, top=4.60, c=.42, pocket=6.97, lights=True):
    """the lined way in from x = front to the dark end at x = back, open where the leaves (node at x = door) slide into the wall; pocket: how far they need. Mirrored group"""
    for s in (1, -1):
        k.fine = .15; face(k, [(door - .88, s * (half - .02), 0), (door - .88, s * pocket, 0), (door - .88, s * pocket, top), (door - .88, s * (half - .02), top)], (1, 0, 0), "hole"); face(k, [(door - .88, s * pocket, 0), (door + .12, s * pocket, 0), (door + .12, s * pocket, top), (door - .88, s * pocket, top)], (0, -s, 0), "hole", t=.02)
        for x0, x1 in ((front, door + .06), (door - .90, back)): k.fine = .8; face(k, [(x0, s * half, 0), (x1, s * half, 0), (x1, s * half, top - c), (x0, s * half, top - c)], (0, -s, 0), "gun")
        k.fine = .6; face(k, [(front, s * half, top - c), (back, s * half, top - c), (back, s * (half - c), top), (front, s * (half - c), top)], (0, -s, -1), "gun"); k.fine = 1.
        if lights and front - door > 1.1: m, w = (front + door) / 2 + .05, (front - door) / 2 - .25; Q = Frame((m, s * half, 0), (1, 0, 0), (0, 0, 1), (0, -s, 0)); k.rect(Q, -w, w, .5, 3.7, .10, "red", cut=.14, wh=.03); k.rect(Q, -.16, .16, 1.3, 2.9, .16, "gun", h0=.05, wh=.02, low=False); k.rect(Q, -.07, .07, 1.42, 2.78, .18, "lamp", h0=.1, wh=.015, low=False)
    k.fine = .5; face(k, [(front, -half + c, top), (front, half - c, top), (back, half - c, top), (back, -half + c, top)], (0, 0, -1), "gun"); k.fine = .25; face(k, [(back, -half, 0), (back, half, 0), (back, half, top), (back, -half, top)], (1, 0, 0), "hole"); k.fine = 1.


def post(k, F, a0, a1, b0, b1, h=.26, mat="steel", r=.26):
    """an upright of bare metal between two plates, with a round boss"""
    k.rect(F, a0, a1, b0, b1, h, mat, h0=-.03, cut=.12, wh=.045); m, n = (a0 + a1) / 2, (b0 + b1) / 2; R = lambda q, z: [F(m + math.cos(math.tau * i / 16) * q, n + math.sin(math.tau * i / 16) * q * 1.25, z) for i in range(16)]; k.loft([R(r * 1.5, h - .02), R(r * 1.5, h + .03), R(r * 1.25, h + .03)], "gun", cap0=False, low=False, wh=.01); k.loft([R(r, h), R(r, h + .08), R(r * .7, h + .11)], mat, cap0=False, low=False, wh=.02)
    for x in (a0 + .2, a1 - .2):
        for y in (b0 + .2, b1 - .2): bolt(k, F, x, y, .06, h)
