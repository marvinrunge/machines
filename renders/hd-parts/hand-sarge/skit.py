"""What the four heavy Grunts share: bodies from rings of eight points, plates on them, ribbed hoses (the Thresher's), weld seams, wedge blades."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/rad"]
from grunt_kit import *
from turm_teile import face


def P8(z, xf, wf, xs, ws, xt, xr, wr):
    """sides: 0 front, 1 front corner, 2 flank, 3 rear corner, 4 back, 5 6 7 the left ones; 1 to 3 on y > 0"""
    return [V(p) for p in ((xf, -wf, z), (xf, wf, z), (xs, ws, z), (xt, ws, z), (xr, wr, z), (xr, -wr, z), (xt, -ws, z), (xs, -ws, z))]


def bil(r0, r1, i, a, b):
    """point on side i: a along it 0..1, b up 0..1"""
    n = len(r0); return r0[i % n].lerp(r0[(i + 1) % n], a).lerp(r1[i % n].lerp(r1[(i + 1) % n], a), b)


def part(k, r0, r1, i, a0, a1, b0, b1, h, mat, inset=.012, cut=(), **kw):
    """a plate on a part of a side; cut: numbers of the corners taken off (0 = a0 b0, 1 = a1 b0, 2 = a1 b1, 3 = a0 b1)"""
    c, e = .22 * (a1 - a0), .30 * (b1 - b0); o = []
    for j, (a, b) in enumerate(((a0, b0), (a1, b0), (a1, b1), (a0, b1))):
        p = (a + (c if a == a0 else -c), b), (a, b + (e if b == b0 else -e)); o += [(a, b)] if j not in cut else [p[0], p[1]] if j in (1, 3) else [p[1], p[0]]
    mid = k.mid; k.mid = sum(r0 + r1, V((0, 0, 0))) / (2 * len(r0)); f = k.panel([bil(r0, r1, i, a, b) for a, b in o], mat, inset=inset, h=h, **kw); k.mid = mid; return f


def slab(k, F, poly, h0, h, mat, **kw): k.loft([[F(a, b, h0) for a, b in poly], [F(a, b, h) for a, b in poly]], mat, **kw)


def curve3(p, t): a, b, c, d = map(V, p); s = 1 - t; return a * s ** 3 + b * 3 * s * s * t + c * 3 * s * t * t + d * t ** 3


def hose(k, p, r0, r1, ribs, mat="gun", n=8, nh=28, bands=(), cuff="steel", steps=12):
    """a ribbed hose along the curve p (four points), a cuff at either end, bands: shares of its length with a metal ring"""
    m = 200; Q = [curve3(p, i / m) for i in range(m + 1)]; S = [0.]
    for a, b in zip(Q, Q[1:]): S.append(S[-1] + (b - a).length)
    def at_(f):
        d = f * S[-1]; i = min(max(next((i for i, s in enumerate(S) if s >= d), m), 1), m); return Q[i - 1].lerp(Q[i], (d - S[i - 1]) / (S[i] - S[i - 1])), (Q[i] - Q[i - 1]).normalized()
    side = ((V(p[3]) - V(p[0])).cross(V(p[1]) - V(p[0]))).normalized()
    def rings(L, n):
        o = []
        for f, r in L: c, d = at_(f); u = (side - d * side.dot(d)).normalized(); w = d.cross(u); o.append([c + (u * math.cos(2 * math.pi * (i + .5) / n) + w * math.sin(2 * math.pi * (i + .5) / n)) * r for i in range(n)])
        return o
    kw = dict(cap0=False, cap1=False); k.loft(rings([(q / steps, r1 - .010) for q in range(steps + 1)], n), mat, high=False, **kw)      # the game's mesh is smooth, the ribs lie in the maps
    k.loft(rings([((q + v) / ribs, r) for q in range(ribs) for v, r in ((.0, r0), (.10, r0), (.22, r1 - .012), (.36, r1), (.64, r1), (.78, r1 - .012), (.90, r0))] + [(1, r0)], nh), mat, low=False, wh=.004, soft=lambda a, b: True, **kw)
    for f, g in ((-1, .045), (.955, 2)):      # cuffs, sunk into the plate they stand on
        a, d = at_(max(f, 0)); b, _ = at_(min(g, 1)); a, b = (a - d * .10, b) if f < 0 else (a, b + d * .10); k.tube(a, b, r1 * 1.22, cuff, n=max(6, n - 1), high=False, cap0=f > 0, cap1=f < 0); k.tube(a, b, r1 * 1.22, cuff, n=24, low=False, wh=.012)
    for f in bands: w = .020; k.loft(rings([(f - w, r1 + .012), (f + w, r1 + .012)], n), cuff, high=False, **kw); k.loft(rings([(f - w, r1), (f - w * .8, r1 + .020), (f + w * .8, r1 + .020), (f + w, r1)], nh), cuff, low=False, wh=.004, soft=lambda a, b: True, **kw)


def weld(k, pts, r=.034, step=.085, mat="steel"):
    """a welded seam: beads in a row along the points, maps only"""
    for a, b in zip(pts, pts[1:]):
        a, b = V(a), V(b); L = (b - a).length; n = max(2, round(L / step)); k.tube(a, b, r * .6, mat, n=10, low=False, wh=.003, mid=[((i + t) / n, r * q) for i in range(n) for t, q in ((.2, .85), (.5, 1.), (.8, .85), (.97, .6)) if (i + t) / n < .999])


def wedge(k, front, w, sweep, th, body="black"):
    """a blade whose two halves meet in a point in front: front = outline (x, z) from the top edge down, as it is in the middle; returns the point maker p(i, y, d) on the front, d in front of it"""
    p = lambda i, y, d=0.: V((front[i][0] - sweep * abs(y) + d, y, front[i][1])); n = len(front)
    k.loft([[p(i, y) for i in range(n)] + [p(i, y, -th) for i in reversed(range(n))] for y in (-w, 0., w)], body, wh=.016); return p


def wskin(k, p, i, j, y0, y1, h, mat, inset=.014, both=True, **kw):
    """a plate on the blade's front from outline point i to j, over both halves and the point between them, or y0 to y1 on the right half"""
    mid = k.mid; k.mid = p(i, 0, -3.); S = [(-y1, 0.), (0., y1)] if both else [(y0, y1)]
    k.skin([[p(q, a), p(q, b), p(q + 1, b), p(q + 1, a)] for q in range(i, j) for a, b in S], h, mat, inset=inset, **kw); k.mid = mid


def wbolts(k, p, places, sweep, r=.036, h=.066):
    """bolts on the blade's front: (outline segment, share down it, y)"""
    for i, t, y in places: a, b = p(i, y), p(i + 1, y); F = B.Frame(a.lerp(b, t), V((-sweep, 1, 0)).normalized(), (b - a).normalized(), (1, 0, 0)); k.bolts(F, [(0, 0)], r=r, h=h)


def beam(k, a, b, w, h, mat="black", s1=1., **kw):
    """a rigid arm of box section from a to b; returns the frames of its outside (y+) and its top (a along, b across) and half its length"""
    a, b = V(a), V(b); d = (b - a).normalized(); u = V((0, 1, 0)); v = d.cross(u).normalized(); v = v if v.z > 0 else -v
    k.loft([[c + u * (x * w * f / 2) + v * (y * h * f / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c, f in ((a, 1), (b, s1))], mat, wl=.012, wh=.020, **kw); return B.Frame((a + b) / 2 + u * w / 2, d, v, u), B.Frame((a + b) / 2 + v * h / 2, d, u, v), (b - a).length / 2


def windows(k, F, rows):
    """the Grunt 3's dark windows in the mask: rows of (b, inner a, outer a)"""
    for s in (1, -1):
        for b, w0, w1 in rows:
            P = [(s * w0, b), (s * w1, b + .05), (s * (w1 - .02), b + .24), (s * w0, b + .20)]; k.plate(F, P, .100, "gun", h0=.03, taper=.012, wh=.010); c = [sum(t) / 4 for t in zip(*P)]; k.plate(F, [(c[0] + (a - c[0]) * .78, c[1] + (d - c[1]) * .72) for a, d in P], .106, "hole", h0=.05, low=False, wh=.003)
            for i in (-.035, .03): k.plate(F, [(c[0] + (a - c[0]) * .70, c[1] + i + (d - c[1]) * .10) for a, d in P], .116, "steel", h0=.05, low=False, wh=.004)


def seat(k, x, z, rows, colours, y1):
    """the closed seat of a gun on the right flank: rows (y, half length, half height), colours: paint of each stretch but the last, y1: where it ends"""
    q = [cross(rx, rz, y, x, z) for y, rx, rz in rows] + [cross(rows[-1][1] * .94, rows[-1][2] * .94, y1, x, z)]; k.loft(q, "black", cap0=False, wh=.020)
    for i, c in enumerate(colours): wrap(k, at(q[i], q[i + 1], .22 if i == 0 else .10), at(q[i], q[i + 1], .92), range(8), .036, c, inset=0, wh=.014)
    D = B.Frame((x, y1, z), (1, 0, 0), (0, 0, 1), (0, 1, 0)); r = rows[-1][2]; disc(k, D, 0, 0, r * .72, .025, "gun", n=24, wh=.010, low=False); k.bolts(D, [(r * .52 * math.cos(i * math.pi / 3), r * .52 * math.sin(i * math.pi / 3)) for i in range(6)], r=.028, h=.045); return q


def field(k, F, a, b, w, h, n, base, upright=True, box=False, frame="gun"):
    """an energy field: n glowing slits on dark ground, sunk in a frame; middle a b, half sizes w h, on a plate of thickness base; maps only, with box the frame stands in the game's mesh too"""
    t = .20 * min(w, h); kw = dict(low=False, wh=.007)
    if box: k.rect(F, a - w, a + w, b - h, b + h, base + .035, frame, h0=base - .04, high=False)
    k.rect(F, a - w + t * .5, a + w - t * .5, b - h + t * .5, b + h - t * .5, base + .004, "hole", h0=base - .03, **kw)
    for a0, a1, b0, b1 in ((-w, w, h - t, h), (-w, w, -h, -h + t), (-w, -w + t, -h, h), (w - t, w, -h, h)): k.rect(F, a + a0, a + a1, b + b0, b + b1, base + .045, frame, h0=base - .03, **kw)
    W, H = (w, h) if upright else (h, w); s = 2 * (W - t * 1.5) / n
    for i in range(n):
        c = -W + t * 1.5 + s * (i + .5); q = (c - s * .29, c + s * .29, -H + t * 1.9, H - t * 1.9); q = q if upright else q[2:] + q[:2]; k.rect(F, a + q[0], a + q[1], b + q[2], b + q[3], base + .016, "lamp", h0=base - .02, cut=s * .12, **kw)


def embrasure(k, point=0.):
    """the housing Old Iron's eye box (front 2.756, half width .47, z .05 to .57) sits in: a sill below, jambs beside it, a hood above that leaves the antennas free. point: how far the sill runs out to a ridge"""
    U = B.Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)); W_ = .66
    slab(k, U, [(2.10, -W_), (2.76, -W_), (2.80 + point, 0), (2.76, W_), (2.10, W_)], -.07, .035, "steel", wh=.016); slab(k, U, [(2.05, -W_), (2.67, -W_), (2.67, -.43), (2.575, -.43), (2.575, .43), (2.67, .43), (2.67, W_), (2.05, W_)], .585, .69, "gun", wh=.016)
    for s in (1, -1): F = B.Frame((0, s * .50, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); slab(k, F, [(2.10, .0), (2.74, .0), (2.64, .62), (2.10, .62)], 0, W_ - .50, "red", wh=.016); k.bolts(B.Frame((2.70, s * .58, .31), (0, 1, 0), V((-.10, 0, .62)).normalized(), (1, 0, 0)), [(0, -.18), (0, .18)], r=.026, h=.02)


def roofseat(k, x, z, r=.37):
    """the round seat for a gun on the roof, closed by a lid"""
    U = B.Frame((x, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, 1)); disc(k, U, 0, 0, r, .055, "steel", n=14, high=False); hoop(k, U, 0, 0, r * .73, r, .060, "steel", n=32, wh=.010, low=False); disc(k, U, 0, 0, r * .70, .050, "yellow", n=32, wh=.010, low=False); k.bolts(U, [(r * .87 * math.cos(i * math.pi / 4), r * .87 * math.sin(i * math.pi / 4)) for i in range(8)], r=.018, h=.072)
