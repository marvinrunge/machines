"""Shared parts of the civilian buildings (factories 1, 3, 5, lab 3, garrison): sand-coloured chimneys with interlocking courses, walls with clasps over a channel of pipes, the gate, pistons and their hoods.
Modules are built once round the plane y = 0, facing +x, and set in place afterwards: stellen() writes <group>@<name>.npz (twins, they share their texels)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *
UP = V((0, 0, 1)); _pipe, _vents = pipe, vents


def vents(k, F, a0, a1, b0, b1, n=6, h=.17, low=None, **kw):
    """the kit's slats; low ones (h up to .17) are in the maps alone, their frame stays in the mesh"""
    _vents(k, F, a0, a1, b0, b1, n=n, h=h, low=h > .175 if low is None else low, **kw)


def pipe(k, pts, r=.3, mat="gun", n=12, rings=(), ring="steel", **kw):
    """the kit's pipe, its collars in the maps alone (saves some 40 triangles each)"""
    _pipe(k, pts, r, mat, n, **kw); P = [V(p) for p in pts]
    for i, t in rings: c = P[i].lerp(P[i + 1], t); d = (P[i + 1] - P[i]).normalized(); w = max(.10, r * .32); k.tube(c - d * w, c + d * w, r + min(.09, r * .24), ring, n=24, low=False, wh=.02)


def stellen(folder, group, name, deg=0., at=(0, 0, 0), flip=False, scale=(1, 1, 1), ab=None, schnitt=None, neig=0.):
    """a copy of a built group turned by deg about z, then moved to at; flip: mirrored (y -> -y) before; ab: triangles that lie wholly below this height (in the group's own space) are left out; schnitt: (n, d) keeps only what has p . n > d in the group's own space, cut clean (or a list of such cuts); neig: tilted first, down towards +x by so many degrees"""
    d = W + folder + "/bau/"; z = dict(np.load(d + group + ".npz"))
    if ab is not None: w = np.repeat(z["p"].reshape(-1, 3, 3)[..., 2].max(1) > ab, 3); z = {a: z[a][w] for a in ("p", "n", "uv")}
    for c in ([] if not schnitt else schnitt if isinstance(schnitt, list) else [schnitt]): z = schneiden(z, *c)
    P, N = z["p"] * np.array(scale), z["n"] / np.array(scale); N = N / np.linalg.norm(N, axis=1, keepdims=True); f = np.array([1, -1 if flip else 1, 1.]); P, N = P * f, N * f
    if neig: c, s = math.cos(math.radians(neig)), math.sin(math.radians(neig)); Q = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); P, N = P @ Q.T, N @ Q.T
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); np.savez(d + f"{group}@{name}.npz", p=P @ R.T + np.array(at, float), n=N @ R.T, uv=z["uv"])


def halb(folder, group, name, *a, **kw):
    """a mirrored group as two pieces, <name>r and <name>l: they share their texels, so the shade of something that stands on one side alone does not appear on the other (bau_ao.py keeps what both have)"""
    for n, s in (("r", 1), ("l", -1)): stellen(folder, group, name + n, *a, schnitt=((0, s, 0), 0), **kw)


def schneiden(z, n, d):
    """triangles cut at the plane p . n = d, what lies beyond it is kept"""
    A = np.concatenate([z["p"], z["n"], z["uv"]], 1).reshape(-1, 3, 8); n = np.array(n, float); out = []
    for t in A:
        h = t[:, :3] @ n - d; q = []
        for i in range(3):
            j = (i + 1) % 3
            if h[i] >= 0: q.append(t[i])
            if h[i] * h[j] < 0: q.append(t[i] + (t[j] - t[i]) * h[i] / (h[i] - h[j]))
        out += [np.array([q[0], q[i], q[i + 1]]) for i in range(1, len(q) - 1)]
    o = np.concatenate(out); return {"p": o[:, :3], "n": o[:, 3:6], "uv": o[:, 6:]}


def leib(k, pts, out, mat="black", share=.25, **kw):
    """the dark body behind armour plates: only seen through the joints, so it gets few texels"""
    f = k.fine; k.fine = share; face(k, pts, out, mat, **kw); k.fine = f


# ================================================================ chimneys
def lines(p0, p1, q0, q1):
    """L(b), R(b) from the left corner's foot and head and the right one's, all (a, b)"""
    f = lambda p, q: (lambda b: p[0] + (q[0] - p[0]) * (b - p[1]) / (q[1] - p[1])); return f(p0, p1), f(q0, q1)


def lage(k, F, L, R, b0, b1, mat="extra", h=(.30, .17), gap=.09, tab0=None, tab1=None, mitre=(1., 1.), bolts=(), oben=True):
    """one course of a chimney's side: from corner to corner (L(b), R(b): where the corners lie on height b), thicker at its foot as shingles lie; tab0, tab1 = (middle, half width at the joint, half width at its end, height): the notch in its foot and the tab on its head; oben False: its upper and lower edges, seen as dark joints anyway, are left out of the mesh"""
    g = gap / 2; lo, hi = b0 + g, b1 - g; q = [(L(lo), lo, -1)]
    if tab0: c, A, B_, T = tab0; q += [(c - A - g * .9, lo, 0), (c - B_ - g * .9, lo + T, 0), (c + B_ + g * .9, lo + T, 0), (c + A + g * .9, lo, 0)]
    q.append((R(lo), lo, 1)); r = len(q) - 1; q.append((R(hi), hi, 1))
    if tab1: c, A, B_, T = tab1; q += [(c + A - g * .9, hi, 0), (c + B_ - g * .9, hi + T, 0), (c - B_ + g * .9, hi + T, 0), (c - A + g * .9, hi, 0)]
    q.append((L(hi), hi, -1)); H = lambda b: h[0] + (h[1] - h[0]) * (b - lo) / (hi - lo); M = lambda s: mitre[0] if s < 0 else mitre[1]
    k.loft([[F(a, b, -.02) for a, b, s in q], [F(a + s * M(s) * H(b), b, H(b)) for a, b, s in q]], mat, cap0=False, hide=[x for x, m in ((r, mitre[1]), (len(q) - 1, mitre[0])) if m] + ([] if oben else list(range(r + 1, len(q) - 1)) + list(range(r))), wh=.05)
    for a, b in bolts: bolt(k, F, a, b, .085, H(b))


def seite(k, F, L, R, rows, style="A", red=(), mitre=(1., 1.), tab=(.52, .34, .52), h=(.30, .17)):
    """a chimney's side in courses: style A interlocks (one tab in the middle), B is two blocks a course with an upright joint; red: numbers of the red bands; tab: half widths as shares of half the side, height as a share of a course"""
    n = len(rows) - 1; mid = lambda b: (L(b) + R(b)) / 2; half = lambda b: (R(b) - L(b)) / 2; T = lambda b, d: (mid(b), half(b) * tab[0], half(b) * tab[1], d * tab[2]); g = .045
    for i in range(n):
        b0, b1 = rows[i], rows[i + 1]
        if i in red:      # a red band lies deeper; three plates (two in style B)
            m = (b0 + b1) / 2; x = half(m) * .30; J = [L, lambda b: mid(b) - x, lambda b: mid(b) + x, R] if style == "A" else [L, mid, R]; e = len(J) - 2; u = T(b0, b0 - rows[i - 1]) if style == "A" and i and i - 1 not in red else None; lo, hi = b0 + g, b1 - g
            for j in range(len(J) - 1):
                l_, r_ = (lambda b, l=J[j], j=j: l(b) + (g if j else 0)), (lambda b, r=J[j + 1], j=j: r(b) - (g if j < e else 0))
                if u:      # the tab from below cuts into the band: every plate loses what lies under it
                    c, A, B_, t = u; q = [(l_(lo), lo), (r_(lo), lo), (r_(hi), hi), (l_(hi), hi)]; at = lambda b, s: c + s * (A + (B_ - A) * min(1, (b - lo) / t) + .10)
                    if j == 1: q = cut(q, 1, lo + t + .08, None)
                    elif j == 0: q = [(l_(lo), lo), (at(lo, -1), lo), (at(lo + t, -1), lo + t), (r_(lo + t), lo + t + .08), (r_(hi), hi), (l_(hi), hi)]
                    else: q = [(at(lo, 1), lo), (r_(lo), lo), (r_(hi), hi), (l_(hi), hi), (l_(lo + t), lo + t + .08), (at(lo + t, 1), lo + t)]
                    H = .12; mm = lambda a, b: -mitre[0] if j == 0 and abs(a - L(b)) < .01 else mitre[1] if j == e and abs(a - R(b)) < .01 else 0
                    k.loft([[F(a, b, -.02) for a, b in q], [F(a + mm(a, b) * H, b, H) for a, b in q]], "red", cap0=False, wh=.04, hide=range(len(q)))
                else: lage(k, F, l_, r_, b0, b1, "red", h=(.13, .11), mitre=(mitre[0] if j == 0 else 0, mitre[1] if j == e else 0))
                if j == 0 and style == "A" and i + 1 < n:      # slats in the dark notch above the band
                    c, A, B_, t = T(b1, b1 - b0)
                    k.plate(F, [(c - A + .02, b1 + .02), (c + A - .02, b1 + .02), (c + B_ - .02, b1 + t - .02), (c - B_ + .02, b1 + t - .02)], .03, "hole", h0=.0, wh=.004)
                    for q in range(3): y = b1 + t * (.10 + .27 * q); w = A + (B_ - A) * (y - b1) / t - .06; k.rect(F, c - w, c + w, y, y + t * .16, .13, "steel", h0=-.02, wh=.03, low=False)
                if j in (0, e):
                    for b in (b0 + .42, b1 - .42): bolt(k, F, L(b) + .42 if j == 0 else R(b) - .42, b, .085, .12)
            continue
        if style == "A": lage(k, F, L, R, b0, b1, h=h, mitre=mitre, tab0=T(b0, b0 - rows[i - 1]) if i else None, tab1=T(b1, b1 - b0) if i + 1 < n else None, oben=False)
        else:
            for s in (-1, 1): e = (lambda b, s=s: mid(b) + s * .05); lage(k, F, L if s < 0 else e, e if s < 0 else R, b0, b1, h=h, mitre=(mitre[0], 0) if s < 0 else (0, mitre[1]), oben=False)


def mund(k, hx, hy, z, inside=.36, lip="gun"):
    """the mouth of a chimney whose head measures 2 hx by 2 hy at height z: heavy collar, soot-dark throat (the hot funnel of the original hangs in it, .7 lower)"""
    T = lambda z, d: [V((hx + d, -hy - d, z)), V((hx + d, hy + d, z)), V((-hx - d, hy + d, z)), V((-hx - d, -hy - d, z))]
    k.loft([T(z - .45, .10), T(z - .45, .34), T(z - .02, .34), T(z + .10, .22), T(z + .10, -inside + .12), T(z - .02, -inside)], lip, cap0=False, cap1=False, wh=.05); k.loft([T(z + .02, -inside + .02), T(z - 1.0, -inside - .06)], "hole", cap0=False, cap1=False, wh=.01); k.loft([T(z - 1.0, -inside - .16), T(z + .02, -inside - .08)], "hole", cap0=False, cap1=False, wh=.01, low=False)
    for s in (1, -1):
        for t in (-.7, 0, .7): bolt(k, Frame((t * hx, s * (hy + .34), z - .24), (1, 0, 0), UP, (0, s, 0)), 0, 0, .08, 0); bolt(k, Frame((s * (hx + .34), t * hy, z - .24), (0, 1, 0), UP, (s, 0, 0)), 0, 0, .08, 0)


# ================================================================ walls of the halls
def klammer(k, F, c, b0, b1, w, h=.52, mat="red", lamp=True):
    """the clasp that reaches down over the channel: broad head, narrow foot with a metal toe"""
    L = b1 - b0; half = [(.27, .0), (.36, .24), (.58, .46), (1., .60), (1., .90), (.88, 1.)]; q = [(c + x * w, b0 + y * L) for x, y in half] + [(c - x * w, b0 + y * L) for x, y in reversed(half)]; k.plate(F, q, h, mat, h0=-.03, wh=.05)
    k.plate(F, [(c - .34 * w, b0 - .06 * L), (c + .34 * w, b0 - .06 * L), (c + .34 * w, b0 + .05 * L), (c + .22 * w, b0 + .12 * L), (c - .22 * w, b0 + .12 * L), (c - .34 * w, b0 + .05 * L)], h + .10, "gun", h0=-.03, wh=.04); bolt(k, F, c, b0 + .02 * L, .08, h + .10)
    y = b0 + .80 * L; k.rect(F, c - .44 * w, c + .44 * w, y - .055 * L, y + .055 * L, h + .05, "gun", h0=h - .03, cut=.08, wh=.025, low=False); k.rect(F, c - .34 * w, c + .34 * w, y - .025 * L, y + .025 * L, h + .075, "lamp" if lamp else "hole", h0=h, wh=.012, low=False)
    for s in (1, -1): bolt(k, F, c + s * .80 * w, b0 + .69 * L, .08, h); bolt(k, F, c + s * .80 * w, b0 + .92 * L, .08, h)


def kanal(k, F, a0, a1, b0, b1, seed=0, schlau=True, tauch=None):
    """what lies open in the channel between a0 and a1: a thick pipe with collars, a hose that crosses over it; tauch: where (a) the pipe bends into the wall instead of running on under the next plate"""
    m, d = (b0 + b1) / 2, b1 - b0; P = lambda t, y, z: F(a0 + (a1 - a0) * t, m + y * d, z); s = 1 if seed % 2 == 0 else -1; k.rect(F, a0 - .3, a1 + .3, b0 + .03, b1 - .03, .02, "black", h0=-.02, wh=.004, hide=range(4))
    way = [P(-.04, .20 * s, .02), P(.30, .20 * s, .06), P(.46, -.14 * s, .08), P(1.04, -.14 * s, .02)]; ringe = ((0, .55), (2, .3), (2, .75))
    if tauch is not None:
        t = (tauch - a0) / (a1 - a0)
        if t > .5: way = way[:3] + [P(t, -.14 * s, .10), P(t, -.14 * s, -.35)]
        else: way = [P(t, .20 * s, -.35), P(t, .20 * s, .10)] + ([P(.30, .20 * s, .06)] if t < .12 else []) + [P(max(.46, t + .25), -.14 * s, .08), way[3]]; ringe = ((1, .5),)
    pipe(k, way, min(d * .18, .34), "gun", n=6, bend=.4, seg=1, cap=(False, False), rings=ringe)
    if schlau: pipe(k, [P(-.04, -.25 * s, .14), P(.40, -.25 * s, .16), P(.58, .26 * s, .18), P(1.04, .26 * s, .14)], d * .115, "steel", n=5, bend=.5, seg=1, cap=(False, False))


def halle(k, F, ai, h0, h1, H, s, c, w, rows, slot, sand_cuts=(), top_cuts=(), low_cuts=(), sand="extra", schlau=True):
    """one half (side s) of a hall's wall from a = ai to its corner: sand-coloured armour below, a red strip, the channel, red armour above. c: middles of the clasps, w: their half width, rows = (top of the sand, of the strip, of the channel), slot: how far the channel runs to both sides of a clasp"""
    r1, r2, r3 = rows; edge = lambda b: h0 + (h1 - h0) * b / H; S = lambda q: [(s * a, b) for a, b in q]; area = [(ai, 0), (h0, 0), (h1, H), (ai, H)]; cs = lambda l: [sorted(s * a for a in l)]
    courses(k, F, S(cut(area, 1, .55, r1)), cs(sand_cuts), [.55, r1], h=.24, mat=sand, gap=.045, bolts=.085, wh=.05); courses(k, F, S(cut(area, 1, r1, r2)), cs(low_cuts), [r1, r2], h=.17, bolts=0); courses(k, F, S(cut(area, 1, r3, H - .06)), cs(top_cuts), [r3, H - .06], h=.19, bolts=.085, bolt_in=.36)
    # the channel's course: red between the slots, their ends slanted
    d = (r3 - r2) * .45; ends = [-1e3]
    for m in c: ends += [m - slot, m + slot]
    ends.append(1e3)
    for x0, x1 in zip(ends[::2], ends[1::2]):
        if min(x1, edge(r2)) - max(x0, ai) < 1.3: continue      # too narrow for a plate, the slots run together
        q = cut([(max(x0, -99) + (d if x0 > -99 else 0), r2), (min(x1, 99), r2), (min(x1, 99) - (d if x1 < 99 else 0), r3), (max(x0, -99), r3)], 0, ai, None); q = [(min(a, edge(b)), b) for a, b in q]
        if max(p[0] for p in q) - min(p[0] for p in q) > .6 and min(q[1][0], q[-2][0]) > ai + .3: armour(k, F, S(q), h=.17, bolts=.08, bolt_in=.30)
    for i, m in enumerate(c):
        lo, hi = max(m - slot, ai) - .1, min(m + slot, edge((r2 + r3) / 2) - .1); x, y = sorted((s * lo, s * hi)); kanal(k, F, x, y, r2, r3, i, schlau); klammer(k, F, s * m, r1 + .12, H - .30, w)


def fuss(k, F, a0, a1, h=.55, t=.30):
    """the metal foot of a wall that leans back, along its frame's a axis: stands on the ground"""
    plinth(k, F(a0, 0), F(a1, 0), F.n, h=h, t=t)


def doppelrohr(k, F, c, b0, b1, r=.27, d=.40, out=.42):
    """two short thick exhaust bends side by side, coming out of the wall at b1 and going back in at b0"""
    for s in (1, -1): x = c + s * d; pipe(k, [F(x, b1, -.1), F(x, b1, out), F(x, b0, out), F(x, b0, -.1)], r, "gun", n=7, bend=.38, seg=1, cap=(False, False), rings=((1, .5),))


def tor(k, GX, half=3.40, top=4.62, w=.80, h=.18, deep=6.5, corner=.78, back=None, mat="gun"):
    """the gate, middle at y = 0, its face at x = GX: portal, a tube of red armour back to the leaning wall (back: how far), the way in with two ribs and lights"""
    G = Frame((GX, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); c = corner; door_frame(k, G, half, top, w=w, h=h, depth=1.0, corner=c, mat=mat); k.fine = .45; recess(k, G, half, top, deep, corner=c); k.fine = 1.
    o = c + w * .59; O = [(-half - w + .05, 0), (-half - w + .05, top + w - o), (-half - w + o, top + w - .05), (half + w - o, top + w - .05), (half + w - .05, top + w - o), (half + w - .05, 0)]; back = GX - 2.4 if back is None else back
    for a, b in zip(O, O[1:]): n = V((0, a[1] - b[1], b[0] - a[0])); n = n if n.dot(V((0, a[0] + b[0], a[1] + b[1] - top))) > 0 else -n; face(k, [(GX - .02, *a), (GX - .02, *b), (back, *b), (back, *a)], n, "red", t=.2)
    I = [(half, 0), (half, top - c), (half - c, top), (-half + c, top), (-half, top - c), (-half, 0)]; N = [(p[0] * .94, p[1] * (.965 if p[1] else 1)) for p in I]
    for d in (1.5, 3.2):
        for i in range(5): k.loft([[G(*I[i], -d), G(*N[i], -d), G(*N[i], -d - .4), G(*I[i], -d - .4)], [G(*I[i + 1], -d), G(*N[i + 1], -d), G(*N[i + 1], -d - .4), G(*I[i + 1], -d - .4)]], "gun", cap0=False, cap1=False, hide=(3,), wh=.03)
    for s in (1, -1): Q = Frame((GX - 2.5, s * half, 2.2), (1, 0, 0), UP, (0, -s, 0)); k.rect(Q, -.36, .36, -1.0, .8, .08, "gun", h0=-.02, wh=.02, low=False); k.rect(Q, -.15, .15, -.82, .62, .10, "lamp", h0=.05, wh=.02, low=False)


# ================================================================ pistons and hoods
def kolben(k, r, z0, z1, mat="red"):
    """a piston block (square, half width r, from z0 to z1): red armour between corner posts, a dark slot with a light down every side, slats on its head. Nothing stands out further than r"""
    q = .17; F4 = [Frame((0, 0, 0), (0, 1, 0), UP, (1, 0, 0)), Frame((0, 0, 0), (0, 1, 0), UP, (-1, 0, 0)), Frame((0, 0, 0), (1, 0, 0), UP, (0, 1, 0)), Frame((0, 0, 0), (1, 0, 0), UP, (0, -1, 0))]; R = lambda d, z: [V((x * (r - d), y * (r - d), z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    k.loft([R(q, z0), R(q, z1 - .1)], "black", cap0=False, wh=.02)
    for x in (1, -1):
        for y in (1, -1): p = .24 * r; k.loft([[V((x * a, y * b, z)) for a, b in ((r - p, r - p), (r, r - p), (r, r), (r - p, r))] for z in (z0, z1)], "gun", cap0=False, hide=(0, 3), wh=.05)
    for F in F4:
        G = Frame(F.o + F.n * (r - q), F.u, F.v, F.n); a = r * .74; w = r * .22; H = z1 - z0
        for s in (1, -1): x0, x1 = sorted((s * w, s * a)); k.rect(G, x0, x1, z0, z1 - .28, .14, mat, h0=-.02, wh=.04)
        k.rect(G, -w + .04, w - .04, z1 - .28 - H * .16, z1 - .28, .14, mat, h0=-.02, wh=.04); k.rect(G, -w * .42, w * .42, z0 + H * .30, z1 - .28 - H * .24, .06, "lamp", h0=-.02, wh=.015, low=False)
        k.rect(G, -a, a, z1 - .24, z1, .15, "gun", h0=-.02, wh=.03)
        for s in (1, -1): bolt(k, G, s * a * .62, z1 - .62, .075, .14); bolt(k, G, s * a * .62, z0 + H * .42, .075, .14)
    T = Frame((0, 0, z1 - .1), (1, 0, 0), (0, 1, 0), UP); e = r * .72; vents(k, T, -e, e, -e, e, n=5, h=.10, low=False, lean=.4)


def schacht(k, r, z, x=0., y=0., w=.30, h=.30):
    """the frame round a piston's shaft in the roof at height z"""
    T = Frame((x, y, z), (1, 0, 0), (0, 1, 0), UP); i = r + .07; k.rect(T, -i - .02, i + .02, -i - .02, i + .02, .155, "hole", h0=.02, wh=.004)
    for s in (1, -1): k.rect(T, -i - w, i + w, *sorted((s * i, s * (i + w))), h, "gun", h0=.0, wh=.04); k.rect(T, *sorted((s * i, s * (i + w))), -i, i, h, "gun", h0=.0, wh=.04)
    for a in (1, -1):
        for b in (1, -1): bolt(k, T, a * (i + w / 2), b * (i + w / 2), .07, h)


# ================================================================ hoses, long intakes
def schlauch(k, F, pts, r, mat="gun", n=8, rings=(), fein=2):
    """a hose laid over a wall through the points (a, b, height over the wall), smoothed; rings: numbers of the stations (fein stations a point) with a clamp"""
    c = lambda p, t: tuple(.5 * (2 * p[1][j] + (p[2][j] - p[0][j]) * t + (2 * p[0][j] - 5 * p[1][j] + 4 * p[2][j] - p[3][j]) * t * t + (3 * p[1][j] - p[0][j] - 3 * p[2][j] + p[3][j]) * t ** 3) for j in range(3)); E = [pts[0], *pts, pts[-1]]
    P = [F(*q) for q in [c(E[i:i + 4], t) for i in range(len(pts) - 1) for t in [u / fein for u in range(fein)]] + [pts[-1]]]; pipe(k, P, r, mat, n=n, cap=(False, False), wh=0)
    for i in rings: d = (P[i + 1] - P[i]).normalized(); k.tube(P[i] - d * .13, P[i] + d * .13, r + min(.09, r * .32), "steel", n=24, low=False, wh=.02)


def einlass(k, T, a0, a1, b, r, n=7):
    """a long intake with round ends, slats across"""
    P = lambda q, z: [T((a1 if math.cos(t) > 0 else a0) + math.cos(t) * q, b + math.sin(t) * q, z) for t in [math.pi * (2 * i + 1) / 12 for i in range(12)]]
    k.loft([P(r + .24, 0), P(r + .24, .26), P(r + .12, .38), P(r, .38), P(r, .02)], "gun", cap0=False, cap1=False, wh=.04); k.loft([P(r + .02, -.02), P(r + .02, .15)], "hole", cap0=False, wh=.004)
    for i in range(n): x = a0 - r * .6 + (a1 - a0 + r * 1.2) * (i + .5) / n; k.rect(T, x - .10, x + .10, b - r * .86, b + r * .86, .25, "steel", h0=.1, wh=.02, low=False)


# ================================================================ the great square chimney of the factories 3 and 5
def reihe(k, F, L, R, b0, b1, cuts=(), mat="red", h=.18, gap=.09, mitre=1., bolts=True, oben=True):
    """a course of plain plates from corner to corner, their outer ends mitred; cuts: upright joints (a)"""
    J = [L, *[(lambda b, x=x: x) for x in cuts], R]; g = gap / 2; n = len(J) - 1
    for j in range(n):
        l, r = (lambda b, f=J[j], j=j: f(b) + (g if j else 0)), (lambda b, f=J[j + 1], j=j: f(b) - (g if j < n - 1 else 0)); lage(k, F, l, r, b0, b1, mat, h=(h, h), gap=gap, mitre=(mitre if j == 0 else 0, mitre if j == n - 1 else 0), oben=oben)
        if bolts: [bolt(k, F, f(b) + d, b, .09, h) for f, d in ((l, .5), (r, -.5)) for b in (b0 + .45, b1 - .45)]


def gross_seite(k, h0, h1, z0, z1, z2, cap=None, clasp=2.5, ground=None):
    """one side of it, facing +x round the axis x = y = 0: half width h0 at z0, h1 at z1, upright from there to z2, then drawn in to cap = (half width, height); red below with a great clasp turned upwards over a channel of pipes, sand-coloured above"""
    P = lambda x, y, z: V((x, y, z)); q = [P(h0, -h0, z0), P(h0, h0, z0), P(h1, h1, z1), P(h1, -h1, z1)]; F, a0, a1, H = wall_frame(*q, (1, 0, .1)); leib(k, q, (1, 0, .1)); L, R = lines((-a0, 0), (-a1, H), (a0, 0), (a1, H)); e = R
    r1, r2, r3, r4 = H * .19, H * .50, H * .69, H * .84
    reihe(k, F, L, R, .0, r1, (-e(0) * .36, e(0) * .36), oben=False); reihe(k, F, L, R, r1, r2, (-e(r1) * .52, e(r1) * .52), oben=False); reihe(k, F, L, R, r3, r4, (-e(r3) * .30, e(r3) * .30)); reihe(k, F, L, R, r4, H, (-e(H) * .40, e(H) * .40), "extra", h=.24, oben=False)
    for s in (1, -1):      # the channel: open but for a red block at the corner
        x = e(r2) - 1.3; f = (lambda b, x=x: x - (b - r2) * .55); lage(k, F, f if s > 0 else L, R if s > 0 else (lambda b: -f(b)), r2, r3, "red", h=(.18, .18), mitre=(0, 1) if s > 0 else (1, 0)); a, b = sorted((s * .2, s * (x - .3))); kanal(k, F, a, b, r2, r3, s > 0, False, tauch=s * (x - (r3 - r2) * .37 - .62))
    U = Frame(F(0, H * .775), F.u, -F.v, F.n); klammer(k, U, 0, 0, H * .52, clasp, h=.56, lamp=False)
    # the upright head and the drawn-in top
    q = [P(h1, -h1, z1), P(h1, h1, z1), P(h1, h1, z2), P(h1, -h1, z2)]; leib(k, q, (1, 0, 0)); G, b0, b1, K = wall_frame(*q, (1, 0, 0)); L, R = (lambda b: -h1), (lambda b: h1); top = K - (.35 if cap is None else 0); m = h1 * .58
    reihe(k, G, L, R, .0, .55, (), "gun", h=.32, bolts=False); [bolt(k, G, a * h1, .28, .09, .32) for a in (-.85, -.5, -.17, .17, .5, .85)]
    for s in (1, -1): f = (lambda b: m); lage(k, G, f if s > 0 else L, R if s > 0 else (lambda b: -m), .55, top, "extra", h=(.24, .24), mitre=(0, 1) if s > 0 else (1, 0)); [bolt(k, G, s * (h1 - .5), b, .09, .24) for b in (1.0, top - .5)]
    armour(k, G, [(-m, .60), (m, .60), (m, top - .9), (m - .85, top - .05), (-m + .85, top - .05), (-m, top - .9)], h=.36, mat="extra", bolts=.09, bolt_in=.45)
    if cap:
        c, zc = cap; q = [P(h1, -h1, z2), P(h1, h1, z2), P(c, c, zc), P(c, -c, zc)]; leib(k, q, (1, 0, .5)); F, a0, a1, H = wall_frame(*q, (1, 0, .5)); reihe(k, F, *lines((-a0, 0), (-a1, H), (a0, 0), (a1, H)), .0, H - .25, (-m * .8, m * .8), "extra", h=.24, mitre=.8, oben=False)


def turm(k, h0, h1, z0, zt, rows, red, h=(.30, .17), style="A"):
    """one side of a square chimney, facing +x round its axis; rows: heights of the joints"""
    P = lambda x, y, z: V((x, y, z)); q = [P(h0, -h0, z0), P(h0, h0, z0), P(h1, h1, zt), P(h1, -h1, zt)]; F, a0, a1, H = wall_frame(*q, (1, 0, .1)); leib(k, q, (1, 0, .1)); f = H / (zt - z0); seite(k, F, *lines((-a0, 0), (-a1, H), (a0, 0), (a1, H)), [(z - z0) * f for z in rows], style, red=red, h=h)


# ================================================================ piston and hood of the factories 3 and 5, as modules
def kolben_seite(k, r, z0, z1, mat="red"):
    """one side of a piston block, facing +x (set four times): nothing stands out further than r"""
    q = .17; F = Frame((r - q, 0, 0), (0, 1, 0), UP, (1, 0, 0)); e = r - q; p = r * .74; w = r * .22; H = z1 - z0; leib(k, [(r - q, -e, z0), (r - q, e, z0), (r - q, e, z1), (r - q, -e, z1)], (1, 0, 0), share=1., t=.05)
    for s in (1, -1):
        lage(k, F, (lambda b: p) if s > 0 else (lambda b: -e), (lambda b: e) if s > 0 else (lambda b: -p), z0 - .04, z1 + .04, "gun", h=(q, q), mitre=(0, 1) if s > 0 else (1, 0)); x0, x1 = sorted((s * w, s * (p - .02))); k.rect(F, x0, x1, z0, z1 - .62, .125, mat, h0=-.02, wh=.045, low=False)
        for z in (z1 - 1.0, z0 + H * .42): bolt(k, F, s * p * .66, z, .085, .14)
        for z in (z1 - .3, z0 + H * .3): bolt(k, F, s * (p + e) / 2, z, .08, q)
    k.rect(F, -w + .04, w - .04, z1 - .62 - H * .16, z1 - .62, .125, mat, h0=-.02, wh=.045, low=False); k.rect(F, -w * .45, w * .45, z0 + H * .30, z1 - .75 - H * .20, .06, "lamp", h0=-.02, wh=.02, low=False); k.rect(F, -p + .02, p - .02, z1 - .56, z1, .125, "gun", h0=-.02, wh=.04, low=False)


def kolben_kopf(k, r, z1):
    """its head: slats in a frame"""
    T = Frame((0, 0, z1 - .1), (1, 0, 0), (0, 1, 0), UP); q = r - .02; k.loft([[V((x, y, z)) for x, y in ((-q, -q), (q, -q), (q, q), (-q, q))] for z in (z1 - .3, z1 - .1)], "black", cap0=False, hide=(0, 1, 2, 3), wh=.01); e = r * .70; k.rect(T, -e - .16, e + .16, -e - .16, e + .16, .02, "hole", h0=-.05, wh=.004)
    for i in range(6): y = -e + e / 3 * i; k.loft([[T(x, b, h - w) for x, b, h in ((-e, y + .03, .095), (e, y + .03, .095), (e, y + e / 3 * .7, .04), (-e, y + e / 3 * .7, .04))] for w in (.05, 0)], "steel", cap0=False, wh=.02, low=False)
    O = lambda d, z: [T(x * d, y * d, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; k.loft([O(q, -.2), O(q, .07), O(q - .03, .10), O(e + .17, .10), O(e + .17, -.02)], "gun", cap0=False, cap1=False, wh=.03, hide=range(12, 16))


def haube(k, z):
    """a hood over a piston, on a roof at height z: a leaning leg of sand-coloured armour at +x, an arm over the piston (x = 0), a red tip; built round y = 0"""
    w = 1.26; L = lambda pts, w, m, **kw: k.loft([[V((x, y, q)) for x, q in pts] for y in (-w, w)], m, wh=.07, **kw); xo = lambda q: 6.31 - 2.2 * (q - z) / 6.69; xi = 3.15; zt, zu = z + 6.69, z + 5.60
    for i, (a, b) in enumerate(((0, 1.81), (1.93, 3.61), (3.73, 5.41))): a, b = a + z, b + z; d = 0. if i else .10; L([(xi - d, a), (xo(a) + d, a), (xo(b) + d, b), (xi - d, b)], w + d, "extra" if i else "gun", hide=(0, 2))
    a, b = z + .05, z + 5.46; L([(xi + .12, a), (xo(a) - .14, a), (xo(b) - .14, b), (xi + .12, b)], w - .12, "black", hide=(0, 2)); L([(xi, z + 5.53), (xo(z + 5.53), z + 5.53), (xo(z + 6.11), z + 6.11), (3.76, zt), (2.35, zt), (2.35, zu), (xi, zu)], w, "extra")
    L([(2.23, zu - .06), (2.23, zt + .07), (1.83, zt + .07), (1.83, zu - .06)], w + .07, "gun"); L([(1.71, zu), (1.71, zt), (-.35, zt), (-.35, zu)], w, "extra"); L([(-.47, zu), (-.47, zt), (-1.95, zt), (-2.18, zt - .25), (-2.18, zu)], w, "red")
    E = Frame((-2.18, 0, z + 6.0), (0, 1, 0), UP, (-1, 0, 0)); k.rect(E, -.85, .85, -.16, .14, .03, "lamp", h0=-.02, wh=.012, low=False); n = V((6.69, 0, 2.2)).normalized()
    for y in (-.85, .85): [bolt(k, Frame((x, y, zt), (1, 0, 0), (0, 1, 0), UP), 0, 0, .08, 0) for x in (-1.6, -.8, 0, 1.35, 2.7)]; [bolt(k, Frame((xo(z + q), y, z + q), (0, 1, 0), V((-2.2, 0, 6.69)).normalized(), n), 0, 0, .08, 0) for q in (2.3, 3.2, 4.1, 5.0)]
