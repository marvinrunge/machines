"""The tracks of the four heavy Grunts, in the Grunt 3's size (setzen.py scales them): the right track's skirt, and the Sarge's two armour covers, smooth and ribbed. Outside is y+. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-sarge")
from skit import *
G = [(1.79, -.35), (1.49, -.74), (-1.57, -.74), (-1.79, -.34), (-1.35, .58), (-.91, .74)]; c0 = V((-.55, -.20, 0)); O = [(1.79, -.35), (-.91, .75), (-1.35, .59), (-1.79, -.34)]


def R(d, y):
    o = []
    for i, (x, z) in enumerate(G):
        a, b, c = V((*G[i - 1], 0)), V((x, z, 0)), V((*G[(i + 1) % 6], 0)); e, f = (b - a).normalized(), (c - b).normalized(); n, m = V((-e.y, e.x, 0)), V((-f.y, f.x, 0)); w = n + m; w = w / w.dot(n)
        if (c0 - b).dot(w) < 0: w = -w
        o.append(V((b.x + w.x * d, y, b.y + w.y * d)))
    return o


def path(d, f, b):
    """the belt's upper outline d outside it, from the share f of the front slope to the share b of the back one"""
    n = []
    for (x0, z0), (x1, z1) in zip(O, O[1:]): l = math.hypot(x1 - x0, z1 - z0); n.append(V(((z1 - z0) / l, 0, -(x1 - x0) / l)))
    q = [V((x, 0, z)) for x, z in O]; m = lambda i: (n[i - 1] + n[i]) / (1 + n[i - 1].dot(n[i]))
    return [q[0].lerp(q[1], f) + n[0] * d, q[1] + m(1) * d, q[2] + m(2) * d, q[2].lerp(q[3], b) + n[2] * d]


def strip(k, d, f, b, y0, y1, h, mat, c0_=0., c1_=1., **kw):
    """a plate folded along the cover from the share c0_ to c1_ of the front slope; with c1_ = 1 it runs on over the top and down behind"""
    p = path(d, f, b); q = [p[0].lerp(p[1], c0_)] + (p[1:] if c1_ == 1 else [p[0].lerp(p[1], c1_)]); y = lambda v, t: v + V((0, t, 0)); mid = k.mid; k.mid = V((-.6, 0, -.6))
    k.skin([[y(a, y0), y(b_, y0), y(b_, y1), y(a, y1)] for a, b_ in zip(q, q[1:])], h, mat, **{"inset": .012, "wh": .012, **kw}); k.mid = mid


def cover(k, f, b):
    a, c, g = path(.055, f, b), path(.105, f, b), path(-.05, f, b); y = lambda l, t: [v + V((0, t, 0)) for v in l]; e = [path(d, f, b) for d in (.112, -.045, -.070, .060)]
    k.loft([y(a, t) + y(c, t)[::-1] for t in (-.79, .95)], "black", wh=.012)
    k.loft([[e[0][i] + V((0, .94, 0)), e[1][i] + V((0, 1.05, 0)), e[2][i] + V((0, 1.01, 0)), e[3][i] + V((0, .92, 0))] for i in range(4)], "red", wh=.012)      # the lip over the outside
    k.loft([y(a, t) + y(g, t)[::-1] for t in (-.79, -.755)], "black", wh=.006)      # inside a plain flange
    p = path(0, f, b); u = (p[1] - p[0]).normalized(); n = V((-u.z, 0, u.x)); n = n if n.z > 0 else -n
    for t in (.12, .82):      # brackets down to the skirt, beside the belt
        q = p[0].lerp(p[1], t)
        for y0, y1 in ((.77, .93), (-.80, -.745)): k.loft([[q + u * s * .07 + n * h + V((0, yy, 0)) for s, h in ((-1, -.20), (1, -.20), (1, .07), (-1, .07))] for yy in (y0, y1)], "gun", wh=.010)


def cbolts(k, d, f, b, places, r=.030):
    """bolts on the cover: (segment, share along it, y)"""
    p = path(d, f, b)
    for s, t, y in places: u = (p[s + 1] - p[s]).normalized(); F = B.Frame(p[s].lerp(p[s + 1], t) + V((0, y, 0)), u, (0, 1, 0), (0, 0, 1) if s < 2 else (-1, 0, .4)); k.bolts(F, [(0, 0)], r=r, h=.020)


def build(k):
    k.group("skirt"); k.loft([R(.075, -.80), R(.075, .76), R(.115, .83)], "black", wh=.018); F = B.Frame((0, .83, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)); at_ = lambda d: [(v.x, v.y if 0 else v.z) for v in R(d, 0)]
    P = at_(.155); top = lambda x: .74 + (x + .91) * (-1.09 / 2.70); W_ = (-.82, -.12)
    k.plate(F, [P[1], (.10, P[1][1]), (.16, -.53), (1.36, -.53), P[0]], .05, "red", taper=.010, wh=.014); k.plate(F, [(-.02, top(-.02) - .165), P[0], (1.40, -.45), (.10, .08)], .05, "red", taper=.010, wh=.014)
    hoop(k, F, *W_, .41, .50, .06, "red", n=16, high=False); hoop(k, F, *W_, .41, .50, .06, "red", n=32, wh=.012, low=False); disc(k, F, *W_, .385, .045, "yellow", n=12, high=False); disc(k, F, *W_, .385, .045, "yellow", n=32, wh=.012, low=False); disc(k, F, *W_, .26, .075, "gun", n=12, high=False)
    hoop(k, F, *W_, .20, .26, .075, "gun", n=32, wh=.010, low=False); disc(k, F, *W_, .19, .085, "extra", n=32, r1=.17, wh=.012, low=False); disc(k, F, *W_, .065, .11, "steel", n=12, wh=.010, low=False)
    k.bolts(F, [(-.82 + .455 * math.cos(t * math.pi / 4 + .39), -.12 + .455 * math.sin(t * math.pi / 4 + .39)) for t in range(8)], r=.024, h=.074); k.bolts(F, [(.30, -.557), (1.25, -.557), (.10, .125), (1.40, -.405)], r=.022, h=.064)
    k.plate(F, [(.15, -.49), (1.34, -.49), (.14, .02)], .012, "hole", low=False, wh=.003)
    for i in range(7): x = .19 + i * .155; z1 = .02 - (x - .14) / 1.20 * .51 + .02; k.plate(F, [(x, -.50), (x + .075, -.50), (x + .055, max(z1 - .03, -.47)), (x - .02, max(z1, -.46))], .048, "extra", taper=.004, wh=.010)
    F = B.Frame((0, -.80, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)); P = at_(.17); k.plate(F, P, .03, "red", taper=.010, wh=.012); k.bolts(F, [(v[0] * .93 - .03, v[1] * .85 - .03) for v in P], r=.022, h=.044)
    # early Sarge: two plain plates, one down the slope, one folded over the wheel; the front of the belt is free
    k.group("deckela"); f, b = .40, .42; cover(k, f, b); strip(k, .105, f, b, -.79, .93, .045, "red", 0, .70); strip(k, .105, f, b, -.79, .93, .045, "red", .715, 1)
    cbolts(k, .150, f, b, [(0, t, y) for t in (.07, .35, .63, .79) for y in (-.68, .82)] + [(2, .60, y) for y in (-.68, .82)])
    # Sarge: longer, in three plates, a stepped rib from end to end
    k.group("deckelc"); f, b = .27, .56; cover(k, f, b); y = lambda l, t: [v + V((0, t, 0)) for v in l]
    for c in ((0, .36), (.375, .74), (.755, 1)): strip(k, .105, f, b, -.79, .93, .045, "red", *c)
    for d0, d1, y0, y1, m, q in ((.13, .205, -.40, .54, "black", .05), (.19, .275, -.20, .34, "gun", .10)): a, c = path(d0, f + q, b - q), path(d1, f + q, b - q); k.loft([y(a, t) + y(c, t)[::-1] for t in (y0, y1)], m, wh=.014)
    for y0, y1 in ((-.40, -.21), (.35, .54)): strip(k, .205, f + .05, b - .05, y0, y1, .022, "red", inset=.014, wh=.008)
    strip(k, .275, f + .10, b - .10, -.20, .34, .025, "red", inset=.030, wh=.010)
    cbolts(k, .150, f, b, [(0, t, y) for t in (.06, .30, .43, .68, .81) for y in (-.62, .76)] + [(2, .60, y) for y in (-.62, .76)] + [(1, .5, y) for y in (-.62, .76)])

    # the Sarge's armoured box under each shoulder drum, in the gun node's axes: small weapons and the bolter's foot sit in it, big ones cover it (user 2026-12-23: "bei kleineren Waffen gerne einen extra Kasten")
    k.group("kasten"); X = -.06; bx = lambda x, y, c, z: [V((X + a, b, z)) for a, b in ((x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c), (-x + c, -y), (x - c, -y), (x, -y + c))]; k.mid = V((X, 0, -.70))
    k.loft([bx(.47, .335, .09, -.55), bx(.47, .335, .09, -.875), bx(.40, .265, .07, -.975)], "gun", cap0=False, wh=.014, fold=0)
    for s in (-1, 1):
        F = B.Frame((X, s * .335, -.775), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.plate(F, [(-.35, -.075), (.35, -.075), (.35, .13), (-.35, .13)], .030, "red", taper=.008, wh=.010); k.bolts(F, [(x * .30, -.035) for x in (-1, 1)], r=.022, h=.042)
        for i in range(4): x = -.165 + i * .11; k.plate(F, [(x - .022, -.045), (x + .022, -.045), (x + .022, .06), (x - .022, .06)], .034, "hole", h0=.02, low=False, wh=.003)
    for s in (-1, 1): F = B.Frame((X + s * .47, 0, -.775), (0, 1, 0), (0, 0, 1), (s, 0, 0)); k.plate(F, [(-.22, -.075), (.22, -.075), (.22, .13), (-.22, .13)], .028, "yellow", taper=.008, low=False, wh=.010); k.bolts(F, [(y * .17, -.035) for y in (-1, 1)], r=.022, h=.040)


main("aggressor-4-grunt-tracks-hand", "hand-sarge/kette", build, edge=.028, ao=.32)
