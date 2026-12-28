"""Parts of the mines and smelters (group "bergbau"): on top of bau_teile.py.   from teile_bergbau import *"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *
P3 = lambda x, y, z: V((x, y, z)); UP = (0, 0, 1)
_vents = vents


def vents(k, F, a0, a1, b0, b1, n=6, h=.20, on=None, **kw):
    """as in bau_teile, but on: the thickness of the plate the field lies on, or that plate's paint shows between the slats (a field .25 high or more is taken to lie on one of .16)"""
    on = (.155 if h >= .25 else 0) if on is None else on; _vents(k, Frame(F(0, 0, on), F.u, F.v, F.n) if on else F, a0, a1, b0, b1, n=n, h=max(.08, h - on), **kw)

DREH = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float)      # a building's x, y, z into the space of MINE_1's nodes, whose y points up: (-y, z, -x)


def haupt(name, folder, build, dreh=None, kopien=None, boden=(), **kw):
    """main(), then the pieces moved into the node's own space where that is not the space they were built in (the paint stays in the latter, so that its runs fall down).
    dreh: a matrix for all pieces, or {"<group>": (matrix, shift)}; kopien: {"<new group>": ("<group>", matrix, shift)}, twins with the same texels; boden: groups cut flat at the ground, where a slanted beam's end dips under it"""
    main(name, folder, build, **kw); D = W + folder + "/bau/"
    for g in boden: z = np.load(D + g + ".npz"); q = {k: z[k] for k in z.files}; z.close(); q["p"][..., 2] = np.maximum(q["p"][..., 2], 0); np.savez(D + g + ".npz", **q)

    def fort(von, nach, M, d):
        z = np.load(D + von + ".npz"); q = {k: z[k] for k in z.files}; z.close(); M = np.array(M, float); q["p"] = q["p"] @ M.T + np.array(d, float); q["n"] = q["n"] @ M.T; np.savez(D + nach + ".npz", **q)
    for neu, (g, M, d) in (kopien or {}).items(): fort(g, neu, M, d)
    if isinstance(dreh, dict):
        for g, (M, d) in dreh.items(): fort(g, g, M, d)
    elif dreh is not None:
        for q in os.listdir(D):
            if q.endswith(".npz") and "karten" not in q: fort(q[:-4], q[:-4], dreh, (0, 0, 0))


def ebene(x=0., y=0., z=0.): return Frame((x, y, z), (1, 0, 0), (0, 1, 0), UP)


def seite(x0, x1, y0, y1, z, wo):
    """frame of a box's side wo ("vorn" +x, "hinten", "rechts" +y, "links") at the foot z, its middle; and half its width"""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return {"vorn": (Frame((x1, my, z), (0, 1, 0), UP, (1, 0, 0)), (y1 - y0) / 2), "hinten": (Frame((x0, my, z), (0, 1, 0), UP, (-1, 0, 0)), (y1 - y0) / 2),
            "rechts": (Frame((mx, y1, z), (1, 0, 0), UP, (0, 1, 0)), (x1 - x0) / 2), "links": (Frame((mx, y0, z), (1, 0, 0), UP, (0, -1, 0)), (x1 - x0) / 2)}[wo]


ALLE = ("vorn", "hinten", "rechts", "links")


def kern(k, x0, x1, y0, y1, z0, z1, mat="black", wand=ALLE, deckel=True):
    """the dark body of a box, only the walls named; few texels, the armour covers it"""
    alt = k.fine; k.fine = alt * .4
    for w in wand: F, h = seite(x0, x1, y0, y1, 0, w); face(k, [F(-h, z0), F(h, z0), F(h, z1), F(-h, z1)], F.n, mat)
    if deckel: face(k, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], UP, mat)
    k.fine = alt


def reifen(k, rings, mat, hide=(), **kw):
    """a closed ring: outlines of equally many points one after another, the last joined to the first; hide: the bands (0 = first to second outline ...) the game's mesh leaves out"""
    m, n = len(rings), len(rings[0]); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) % m * n + (j + 1) % n, (i + 1) % m * n + j) for i in range(m) for j in range(n)]
    k.solid([p for r in rings for p in r], F, mat, hide=[i * n + j for i in hide for j in range(n)], soft=lambda i, j: i % n == j % n or i // n == j // n, **kw)


def geblaese(k, F, r, kreuz=True, mat="gun"):
    """the round grille in the lid of a machine house on frame F, a cross of red bars over it"""
    porthole(k, F, 0, 0, r, bars=7, h=.22, mat=mat)
    if kreuz:
        for d in (1, -1): c = V((1, d, 0)).normalized(); G = Frame(F(0, 0), F.u * c.x + F.v * c.y, F.v * c.x - F.u * c.y, F.n); k.rect(G, -r - .06, r + .06, -.11, .11, .19, "red", h0=.0, wh=.03)


def kiste(k, x0, x1, y0, y1, zk, zo, licht="vorn", gitter=("hinten",), wand=ALLE, klammern=0, r=None, sockel=.42, streifen=None, lueften=True):
    """a machine house of the mines: plinth, armour, a thick collar at zk = (low, high), an upper box with a fan in its lid at zo; klammern: that many grey clasps on every corner"""
    kern(k, x0, x1, y0, y1, 0, zo - .08, wand=wand); a, b = zk; g = .25
    for w in wand:
        F, h = seite(x0, x1, y0, y1, 0, w); plinth(k, F(-h - .1, 0), F(h + .1, 0), F.n, h=sockel, t=.16, lean=.08)
        poly = [(-h, sockel), (h, sockel), (h, a), (-h, a)]; hoch = a - sockel
        if streifen: k.rect(F, -h + .05, h - .05, sockel + .02, sockel + streifen, .13, "stripe", h0=-.02, wh=.03); poly = cut(poly, 1, sockel + streifen)
        if w in gitter and hoch > 1.2:
            m = h - .42 - (.35 if klammern else 0); armour(k, F, poly, h=.12, bolts=0, gap=.05); o = min(a - .28, sockel + (streifen or 0) + 2.1); vents(k, F, -m, m, o - min(1.35, hoch * .62), o, n=5, h=.24, on=.115)
        else: armour(k, F, poly, h=.12, bolts=0 if klammern else .07, bolt_in=.26, gap=.05)
        armour(k, F, [(-h, b), (h, b), (h, zo - .05), (-h, zo - .05)], h=.12, bolts=.06 if zo - b > .9 and not klammern else 0, bolt_in=.24, gap=.05)
        if w == licht: lamp_strip(k, F, -.42, .42, (b + zo) / 2 - .13, (b + zo) / 2 + .13, h=.18, w=.09)
        n0 = max(1, round(klammern * .62))
        for i in range(klammern):      # grey clasps folded round the corners, as the drawing of the second mine has them
            (u0, u1, m) = (sockel + (streifen or 0), a, n0) if i < n0 else (b, zo - .05, klammern - n0); j = i if i < n0 else i - n0; s = (u1 - u0) / m; c0, c1 = u0 + s * j + .09, u0 + s * (j + 1) - .09
            for e in (-1, 1): k.plate(F, [(e * (h + .20), c0), (e * (h - .50), c0 + .06), (e * (h - .72), c1 - .06), (e * (h + .20), c1)], .20, "extra", h0=-.02, wh=.04)
    R = lambda d, z: [P3(x0 - d, y0 - d, z), P3(x1 + d, y0 - d, z), P3(x1 + d, y1 + d, z), P3(x0 - d, y1 + d, z)]
    k.loft([R(.0, a - .06), R(g, a + .04), R(g, b - .06), R(.02, b + .04)], "gun", cap0=False, cap1=False, wh=.05)
    m = min(x1 - x0, y1 - y0) / 2; r = r or m - .42; T = ebene((x0 + x1) / 2, (y0 + y1) / 2, zo - .08); hx, hy = (x1 - x0) / 2 + .10, (y1 - y0) / 2 + .10; k.rect(T, -hx, hx, -hy, hy, .14, "red", h0=-.10, cut=.22, wh=.05)
    if lueften: geblaese(k, Frame(T(0, 0, .13), T.u, T.v, T.n), r)
    for s in (1, -1):
        for t in (1, -1): bolt(k, T, s * (hx - .28), t * (hy - .28), .07, .14)


def stab(k, a, b, u, v, w0, w1, mat="extra", **kw):
    """a square beam from a to b: half widths (along u, along v) w0 at a, w1 at b; the ends lie flat across u and v"""
    a, b, u, v = V(a), V(b), V(u), V(v); k.loft([[p + u * (s * w[0]) + v * (t * w[1]) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, w in ((a, w0), (b, w1))], mat, **{"wh": .05, **kw})


def bein(k, fuss, kopf, w0, w1, teilung=(.03, .36, .69, .98), schuh=.55, mat="extra", bolzen=True):
    """a leg of a drilling rig: armour in lengths over a dark core, clamps between them, a heavy shoe. fuss, kopf: its middle line; w0, w1: half widths (along x, along y) below and above"""
    a, b = V(fuss), V(kopf); at = lambda t: a.lerp(b, t); wi = lambda t, d=0.: (w0[0] + (w1[0] - w0[0]) * t + d, w0[1] + (w1[1] - w0[1]) * t + d); X, Y = (1, 0, 0), (0, 1, 0); L = b.z - a.z
    stab(k, a, b, X, Y, wi(0, -.06), wi(1, -.06), "black", cap0=False, cap1=False, wh=.02)
    for t0, t1 in zip(teilung, teilung[1:]):
        e = .16 / L; u = t0 + (e if t0 > .1 else 0); stab(k, at(u), at(t1 - e), X, Y, wi(u), wi(t1 - e), mat, wh=.06)
        if bolzen:
            for s in (1, -1):
                for t in (t0 + e + (.42 if t0 > .1 else .75) / L, t1 - e - .42 / L):
                    c = at(t); w = wi(t); d = (b - a).normalized(); F = Frame(c + V((0, s * w[1], 0)), X, d, (0, s, 0)); bolt(k, F, 0, 0, .075, 0); F = Frame(c + V((s * w[0], 0, 0)), Y, d, (s, 0, 0)); bolt(k, F, 0, 0, .075, 0)
    for t in teilung[1:-1]: e = .15 / L; stab(k, at(t - e), at(t + e), X, Y, wi(t, .07), wi(t, .07), "gun", wh=.05)
    if schuh: stab(k, a - V((0, 0, .03)), at(schuh / L), X, Y, wi(0, .24), wi(0, .10), "gun", cap0=False, wh=.06)


def nabe(k, F, r, h, mat="steel", n=16):
    """the hub of a bearing on a frame: a stepped disc with a ring of bolts"""
    k.tube(F(0, 0, -.05), F(0, 0, h * .6), r, "gun", n=n, cap0=False, wh=.04); k.tube(F(0, 0, 0), F(0, 0, h), r * .55, mat, n=12, cap0=False, wh=.04)
    for i in range(8): a = math.pi * 2 * (i + .5) / 8; bolt(k, F, math.cos(a) * r * .77, math.sin(a) * r * .77, .05, h * .6)


def schmelze(k, mitte, rand, n=(7, 10), ringe=((.46, .66), (.74, .97)), seed=3, umriss=None):
    """the melt in a smelter's mouth: a glowing face (id lamp; give the piece "eigen": true) with slabs of dark crust drifting on it, maps only; rand(angle): its half width that way; umriss: the face's own corners. Keep it in a group of its own, a mirrored one would halve it"""
    F = ebene(*mitte); m = 16; p = lambda a, q: (math.cos(a) * rand(a) * q, math.sin(a) * rand(a) * q); rnd = np.random.default_rng(seed)
    face(k, [F(*q) for q in umriss] if umriss else [F(*p(math.tau * (i + .5) / m, 1.)) for i in range(m)], UP, "lamp")
    for (r0, r1), anz in zip(ringe, n):
        a0 = rnd.random() * 6; w = rnd.uniform(.75, 1.25, anz); w = np.cumsum(w) / w.sum() * math.tau
        for u, v in zip([0, *w], w):
            d = .24 / r1 / rand(0); u, v = a0 + u + d / 2, a0 + v - d / 2; j = rnd.uniform(-.05, .05, 4); k.plate(F, [p(u, r0 + j[0]), p(u, r1 + j[1] / 2), p((u + v) / 2, r1), p(v, r1 + j[2] / 2), p(v, r0 + j[3])], .07, "black", h0=-.02, wh=.03, low=False)
