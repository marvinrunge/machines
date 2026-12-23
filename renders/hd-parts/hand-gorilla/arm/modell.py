"""The Gorilla's arm by hand, right side (y outwards, the left is its mirror): shoulder block (red with the glowing oval, and the left one plain in the second colour), forearm, hand, two finger joints, two thumb joints. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-gorilla")
from gteile import *
fx = lambda p: V((-p.x, p.y, p.z))


def block(k, name, mat, lit):
    k.group(name); k.mid = V((0, 1.8, -.9))
    c0, b0, a0, a1, U, L = (V(p) for p in ((.55, -.38, 1.92), (1.98, -.36, .95), (2.42, -.15, -2.07), (2.42, 1.95, -2.95), (1.28, 2.95, .34), (1.42, 4.22, -2.52))); half = [c0, b0, a0, a1, U, L]
    k.hull(half + [fx(p) for p in half], "black", mid=k.mid, wh=.05, fold=1.4); lift = lambda p, q, f: p.lerp(q, f)
    A0, A1, L1 = lift(a0, b0, .13), lift(a1, U, .11), lift(L, U, .08)
    # the roof, one plate folded over three faces; in front and behind one plate each round the corner
    k.skin([[c0, U, fx(U), fx(c0)], [c0, b0, U], [fx(c0), fx(U), fx(b0)]], .10, mat, inset=.045, wh=.03)
    for f in (lambda p: p, fx): k.skin([[f(b0), f(A0), f(A1)], [f(b0), f(A1), f(U)], [f(U), f(A1), f(L1)]], .10, mat, inset=.045, wh=.03)
    F = dome(k, (fx(L1), L1, U, fx(U)), .16, .10, mat, inset=.045, n=(4, 4), fine=(np.linspace(0, 1, 33), np.linspace(0, 1, 33)), wh=.03)
    if lit: oval(k, B.Frame(F.o + F.n * .095, F.u, F.v, F.n), 0, 0, .98, 1.14, 3, h=.10)
    else: T.slats(k, F, -.50, .50, -.95, -.55, 4, h=.12, mat="gun", low=False)
    for x in (-1, 1): k.bolts(F, [(x * 1.12, -1.28), (x * 1.02, 1.28)], r=.060, h=.09 if lit else .10)
    Up = B.Frame((c0 + fx(c0) + U + fx(U)) / 4, (1, 0, 0), (U - c0 + fx(U) - fx(c0)).normalized(), (0, .4, 1)); k.bolts(Up, [(x * .95, y) for x in (-1, 1) for y in (1.45,)] + [(x * .5, -1.45) for x in (-1, 1)], r=.060, h=.14)
    k.tube((0, -1.0, 0), (0, -.28, 0), 1.35, "gun", n=16, wh=.03)      # the shoulder's plug, stays in the trunk's side at every angle


def forearm(k):
    k.group("unterarm"); k.mid = V((0, .6, -2.2)); r = [six(.42, .60, .40, -.40, -.60, -.45, 0, .50), six(-.42, 1.52, .85, -.85, -1.48, -.78, .30, 1.62), six(-1.18, 2.28, 1.22, -1.22, -2.18, -1.22, .48, 2.58), six(-4.02, 1.52, .98, -.98, -1.45, -.52, .36, 1.22), six(-4.58, 1.18, .76, -.76, -1.12, -.36, .34, .92)]
    k.loft(r, "black", cap0=False, wh=.045, fold=1.4); q = at(r[2], r[3], .96); p = at(r[2], r[3], .02)
    wrap(k, at(r[1], r[2], .02), at(r[1], r[2], .97), [5, 0, 1, 2, 3], .07, "gun", inset=.03, wh=.03)
    wrap(k, p, q, [5, 0], .14, "red", inset=.045, wh=.03); wrap(k, p, q, [2, 3], .14, "red", inset=.045, wh=.03)
    F = dome(k, (q[2], q[1], p[1], p[2]), .10, .09, "red", inset=.045, n=(3, 4), out=(0, 1, -.3), fine=(np.linspace(0, 1, 25), np.linspace(0, 1, 33)), wh=.03); oval(k, B.Frame(F.o + F.n * .085, F.u, F.v, F.n), 0, .12, .86, 1.22, 4, h=.09, lean=.10)
    k.bolts(F, [(s * .78, -1.36) for s in (1, -1)], r=.055, h=.13)
    for i in (5, 3): G, w0, w1, h = face(p, q, i); k.bolts(G, [(0, -h * .86), (0, h * .86)], r=.055, h=.18)
    G, w0, w1, h = face(p, q, 4); vent(k, G, -.55, .55, -.75, .75, 6, h=.05, w=.09, low=False)
    a, b = at(r[3], r[4], .30), at(r[3], r[4], .75); wrap(k, a, b, range(6), .06, "gun", inset=0, wh=.02, low=False)
    k.tube((0, -.86, 0), (0, .95, 0), .66, "steel", n=14, wh=.03)      # the elbow, half in the block


def hand(k):
    k.group("hand"); k.mid = V((0, .05, -.9)); r = [six(.52, .70, .45, -.45, -.70, -.26, 0, .34), six(.02, 1.22, .75, -.82, -1.22, -.46, .02, .72), six(-1.52, 2.10, 1.72, -1.66, -2.02, -.90, .02, 1.10), six(-2.02, 2.02, 1.66, -1.60, -1.95, -.76, .02, .92)]
    k.loft(r, "black", cap0=False, wh=.04, fold=1.4); p, q = at(r[1], r[2], .03), at(r[1], r[2], .99)
    wrap(k, p, q, [5, 0], .14, "red", inset=.035, wh=.025); wrap(k, p, q, [2, 3], .14, "red", inset=.035, wh=.025)
    F = dome(k, (q[2], q[1], p[1], p[2]), .06, .08, "red", inset=.035, n=(3, 3), out=(0, 1, 0), fine=(np.linspace(0, 1, 25), np.linspace(0, 1, 25)), wh=.025); oval(k, B.Frame(F.o + F.n * .075, F.u, F.v, F.n), 0, -.02, .95, .64, 3, h=.08, lean=-.16)
    a, b = at(r[2], r[3], .30), at(r[2], r[3], .92); wrap(k, a, b, range(6), .06, "gun", inset=0, wh=.018, low=False)
    G, *_ = face(p, q, 4); vent(k, G, -.60, .60, -.30, .30, 4, h=.05, w=.08, low=False)


def joint(k, name, axis, prof, bands, n=9):
    """a finger's joint along axis: prof (way, radius) of the coarse mesh; bands (from, to, material, radius's surplus) of the fine one"""
    k.group(name); d = V(axis).normalized(); e = V((1, 0, 0)); e = (e - d * e.dot(d)).normalized(); f = d.cross(e); g = lambda t, q: [d * t + (e * math.cos(2 * math.pi * (i + .5) / n) + f * math.sin(2 * math.pi * (i + .5) / n)) * q for i in range(n)]
    N = 20; rad = lambda t: float(np.interp(t, [a for a, _ in prof], [b for _, b in prof])); G = lambda t, q: [d * t + (e * math.cos(2 * math.pi * (i + 1) / N) + f * math.sin(2 * math.pi * (i + 1) / N)) * q for i in range(N)]
    k.loft([g(t, q) for t, q in prof], "gun", high=False); k.loft([G(t, q - .015) for t, q in prof], "gun", low=False, wh=.02)
    for a, b, mat, u in bands: ts = [a] + [t for t, _ in prof if a + .02 < t < b - .02] + [b]; k.loft([G(t, rad(t) + u) for t in ts], mat, low=False, wh=.018)


def build(k):
    block(k, "block", "red", True); block(k, "blockgelb", "yellow", False); forearm(k); hand(k)
    joint(k, "finger1", (0, 0, -1), [(-.26, .24), (-.02, .52), (1.30, .52)], [(.10, .60, "red", .012), (.72, .92, "red", .012), (1.04, 1.24, "steel", .02)])
    joint(k, "finger2", (0, 0, -1), [(-.24, .26), (.04, .48), (.34, .48), (1.37, .045)], [(.10, .40, "red", .012), (.52, .84, "red", .012)])
    joint(k, "daumen1", (1.18, -.47, -.79), [(-.24, .26), (.06, .50), (1.44, .47)], [(.16, .74, "red", .012), (.88, 1.12, "red", .012), (1.22, 1.36, "steel", .015)], 8)
    joint(k, "daumen2", (.90, -.40, -.80), [(-.24, .24), (.06, .46), (.42, .47), (1.42, .05)], [(.12, .48, "red", .012), (.60, .92, "red", .012)], 8)


main("aggressor-5-ninja-arm-hand", "hand-gorilla/arm", build, edge=.050, ao=.45)
