"""The Phantom by hand, after renders/concepts/endgame/phantom/phantom-g.png: hood round the eye box, torso, shoulders with the gun mounts (group kopf, node head), pelvis (group becken, node hip).
Written in the machine's own metres (z from the ground), each group moved into its node. The mounts' faces stand where HeroSeat puts a weapon's inner side: x .924, z 4.50, y 2.4 to 2.6.   -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
sys.path.insert(0, W + "hand-thresher"); from tteile import rimmed
HEAD, HIP = V((0, 0, 4.44)), V((0, 0, 3.504)); O = [V((0, 0, 0))]
# the hood's stations from the opening to the tail: ridge, brow, cheek, jaw, chin (y > 0)
ST = [[(1.18, 0, 7.74), (1.22, .54, 7.48), (1.30, 1.04, 6.74), (1.34, .74, 5.86), (1.36, .22, 5.34)],
      [(.52, 0, 8.24), (.50, .62, 7.86), (.48, 1.18, 6.82), (.48, .98, 5.98), (.50, .42, 5.56)],
      [(-.32, 0, 8.68), (-.36, .62, 8.12), (-.40, 1.14, 6.94), (-.42, 1.02, 6.16), (-.42, .50, 5.78)],
      [(-1.22, 0, 8.94), (-1.20, .50, 8.26), (-1.12, .88, 7.06), (-1.04, .88, 6.36), (-1.00, .46, 6.02)],
      [(-2.24, 0, 8.86), (-2.04, .32, 8.26), (-1.62, .52, 7.20), (-1.36, .54, 6.52), (-1.24, .32, 6.22)]]
ST = [[(x * .74 + .12, y * .75, (z - 6.62) * .73 + 7.15) for x, y, z in s] for s in ST]      # the hood's size and place: a neck's length over the shoulders


def cat(p, t):
    """a smooth line through the points p, t from 0 to len - 1"""
    i = max(0, min(int(t), len(p) - 2)); f = t - i; a = [V(q) for q in p]; g = lambda j: a[j] if 0 <= j < len(a) else (a[0] * 2 - a[1] if j < 0 else a[-1] * 2 - a[-2]); q0, q1, q2, q3 = (g(i + d) for d in (-1, 0, 1, 2))
    return (q1 * 2 + (q2 - q0) * f + (q0 * 2 - q1 * 5 + q2 * 4 - q3) * f * f + (q1 * 3 - q0 - q2 * 3 + q3) * f ** 3) * .5


def H(r, c): return cat([cat(s, c) for s in ST], r)


CZ = 7.15


def ring9(r, f=1., dx=0.):
    P = [V(p) for p in ST[r]] if isinstance(r, int) else [H(r, i) for i in range(5)]; Q = P + [V((p.x, -p.y, p.z)) for p in P[:0:-1]]; return [V((p.x + dx, p.y * f, CZ + (p.z - CZ) * f)) for p in Q]


def okt(hx, hy, c, z, x=0.): return [V((x + a, b, z)) for a, b in ((hx, hy - c), (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c), (-hx + c, -hy), (hx - c, -hy), (hx, -hy + c))]


def slits(k, G, w, l, d):
    """two yellow bars in a dark frame, all of it real geometry, so that the edges stay straight on a curved plate"""
    k.rect(G, -w, w, -l, l, .022, "hole", h0=-.07, wh=.004)
    for a in (-d, d): k.rect(G, a - .3 * w, a + .3 * w, -l * .86, l * .86, .040, "yellow", h0=-.02, wh=.005)


def hood(k):
    k.mid = V((-.03, 0, 7.35)); inn = lambda f, x: [V((x, p.y * f, CZ + (p.z - CZ) * f)) for p in ring9(0)]
    k.loft([ring9(r, .945) for r in (4, 3, 2, 1)] + [ring9(.14, .945), ring9(.14, .84), inn(.82, .28)], "black", wh=.024, fold=0)      # the dark shell under the plates, hollow in front
    k.loft([ring9(.02, .80), inn(.76, .32)], "hole", cap0=False, wh=.01, fold=0)      # the dark round the face
    k.loft([ring9(.16, .96), ring9(.02, 1.0), ring9(0, .98, .04), ring9(0, .905, .04), ring9(0, .875, .0), ring9(.14, .84)], "gun", cap0=False, cap1=False, wh=.014, fold=0)      # the rim of the opening
    k.hull([V((x, y, z)) for x, h, z0, z1 in ((.23, .31, 6.90, 7.50), (.46, .27, 6.94, 7.40)) for y in (-h, h) for z in (z0, z1)], "black", wh=.02)      # what the eye box is held by
    out = lambda p: V(p) - V((-.03, 0, 7.28)); L = lambda r, c: H(r, c)
    # each side: the long upper plate from the ridge to the cheek and, let in under it, the jaw's plate with the vent
    f = rimmed(k, [[L(r, c) for c in (.16, .55, 1.0, 1.45, 1.86)] for r in (.05, .7, 1.4, 2.2, 3., 3.92)], out, rim=.058, h=.040, th=.10, soft=True, back=False, wh=.014)
    g = rimmed(k, [[L(r, c) for c in (1.94, 2.5, 3.0, 3.55)] for r in (.05, 1., 2., 3., 3.85)], out, rim=.050, h=.026, th=.09, soft=True, back=False, wh=.012)
    for r, c in ((.12, .25), (.12, 3.7), (1.5, 3.75), (3., 3.75), (4.7, 3.5), (4.7, .4), (2., .2), (3.4, .2)): k.bolts(f(r, c), [(0, 0)], r=.032, h=.028)
    for r, c in ((.15, .3), (.15, 2.7), (3.75, .35), (3.75, 2.7), (2.4, 2.75)): k.bolts(g(r, c), [(0, 0)], r=.029, h=.026)
    T.slats(k, g(1.45, .56), -.105, .105, -.18, .18, 5, h=.045, mat="gun", low=False, frame="steel", w=.036); slits(k, f(1.5, 2.55), .10, .15, .052)
    for r0, r1, m, n in ((.05, .80, "yellow", 2), (.88, 3.88, "gun", 5)):      # the ridge between the plates, yellow in front
        q = [[H(r0 + (r1 - r0) * i / (n - 1), 0) + V((0, y * .085, .035 - abs(y) * .058)) for y in (-1, 0, 1)] for i in range(n)]
        k.skin([[q[i][j], q[i][j + 1], q[i + 1][j + 1], q[i + 1][j]] for i in range(n - 1) for j in (0, 1)], .036, m, inset=.005, h0=-.11, wh=.012)
    P = ring9(4, .97); k.loft([P, [V((p.x - .17, p.y * .74, 7.9 + (p.z - 7.9) * .92 + .02)) for p in P]], "gun", cap0=False, wh=.024, fold=0)      # the blunt dark tail
    F, h = slope((-1.07, 7.10), (-1.25, 7.60), (-1, 0, 0)); T.slats(k, F, -.15, .15, -.24, .24, 5, h=.06, mat="steel", low=False)


RT = [okt(.34, .42, .14, 6.34, -.12), okt(.66, .78, .30, 6.02, .06), okt(.80, .80, .32, 5.50, .10), okt(.58, .54, .20, 4.50, .06), okt(.50, .46, .18, 4.22, .04)]


def torso(k):
    R = RT; k.loft(R, "black", cap0=True, wh=.03); k.mid = V((0, 0, 5.2)); t, a, b, c, d = R; w = lambda i, s, r: [r[i % 8], r[(i + 1) % 8], s[(i + 1) % 8], s[i % 8]]; lo = 6, 7, 8
    k.skin([w(i, at(a, t, .55), a) for i in lo] + [w(i, a, b) for i in lo] + [w(i, b, at(c, b, .06)) for i in lo], .07, "red", inset=.025, wh=.022, fold=1.)      # the chest: one plate folded over the front
    F, h = slope((.64, 4.50), (.90, 5.50), (1, 0, 0)); k.plate(F, [(-.22, -h + .08), (.22, -h + .08), (.38, h - .12), (.31, h - .02), (-.31, h - .02), (-.38, h - .12)], .125, "red", h0=.05, wh=.018); T.lamp(k, B.Frame(F(0, -.12, .115), F.u, F.v, F.n), -.17, .17, -.055, .055, h=.035, frame="gun", w=.045)
    k.bolts(F, [(s * .28, h - .13) for s in (-1, 1)] + [(s * .16, -h + .16) for s in (-1, 1)], r=.032, h=.15)
    G = lambda s: B.Frame((at(c, b, .62)[0 if s > 0 else 6] + at(c, b, .62)[1 if s > 0 else 7]) / 2, (at(c, b, .62)[0 if s > 0 else 6] - at(c, b, .62)[1 if s > 0 else 7]).normalized(), (0, 0, 1), (1, s, 0))
    for s in (-1, 1): Q = G(s); T.slats(k, B.Frame(Q(0, .05, .05), Q.u, Q.v, Q.n), -.12, .12, -.17, .17, 5, h=.075, mat="steel", low=False)
    wrap(k, at(b, a, .06), at(b, a, .95), (1, 2, 3, 4, 5), .05, "gun", inset=.04, wh=.016); wrap(k, at(c, b, .05), at(c, b, .95), (1, 2, 3, 4, 5), .05, "gun", inset=.04, wh=.016, low=False)
    k.loft([okt(.80, .84, .32, z, .03) for z in (5.54, 5.70)], "gun", cap0=False, cap1=False, wh=.016)      # the collar the cloak hangs on
    N = lambda f, z: okt(.36 * f, .38 * f, .14 * f, z, -.10); k.loft([N(1, 6.15), N(1, 6.75)], "black", cap0=False, wh=.02)
    for z in (6.36, 6.47): k.loft([N(1.05, z), N(1.13, z + .02), N(1.13, z + .06), N(1.05, z + .08)], "steel", cap0=False, cap1=False, wh=.012, low=z < 6.4)      # the neck's rings


ANT = [(-.62, .78, 6.32), (-.64, 1.20, 6.34), (-.60, 1.62, 6.28)]      # the antennas' roots, as in setzen.py


def pad(k):
    k.mid = V((.1, 1.3, 6.0)); f = rimmed(k, [[V(p) for p in r] for r in (((-.84, .72, 5.98), (-.86, 1.34, 6.04), (-.80, 1.82, 5.94), (-.70, 2.02, 5.68)), ((-.52, .68, 6.32), (-.50, 1.36, 6.44), (-.48, 1.88, 6.30), (-.46, 2.12, 5.74)),
        ((.54, .74, 6.32), (.56, 1.38, 6.44), (.56, 1.88, 6.30), (.54, 2.12, 5.74)), ((.94, .84, 5.90), (.98, 1.38, 5.96), (.96, 1.82, 5.88), (.86, 2.02, 5.66)))], lambda p: V(p) - V((.05, 1.3, 5.6)), rim=.070, h=.042, th=.11, back=True, wh=.02)
    for r, c in ((.35, .3), (.35, 2.6), (2.65, .3), (2.65, 2.6), (1.12, 2.75), (1.88, 2.75)): k.bolts(f(r, c), [(0, 0)], r=.036, h=.034)
    slits(k, f(1.5, 1.5), .15, .19, .08)
    k.hull([V((x, y, z)) for x, y, z in ((-.44, .50, 6.18), (.50, .50, 6.18), (-.42, 1.72, 6.26), (.48, 1.72, 6.26), (-.38, 1.88, 5.84), (.46, 1.88, 5.84), (-.34, .50, 5.66), (.42, .50, 5.66), (-.30, 1.70, 5.66), (.40, 1.70, 5.66))], "black", wh=.03, fold=0)
    for x, y, z in ANT: k.loft([[V((x + p, y + q, z + h)) for p, q in ((w, w * .6), (-w, w * .6), (-w, -w * .6), (w, -w * .6))] for w, h in ((.13, -.24), (.12, .02), (.07, .07))], "steel", cap0=False, wh=.014)      # the antennas' sockets
    # the arm: from under the pad forwards and down into the drum, a red plate on it, the round joint outside
    o = lambda c, u, hx, hy: [V(c) + V(u) * a + V((0, b, 0)) for a, b in ((hx, hy - .09), (hx - .09, hy), (-hx + .09, hy), (-hx, hy - .09), (-hx, -hy + .09), (-hx + .09, -hy), (hx - .09, -hy), (hx, -hy + .09))]; u = V((.865, 0, .50)); Y = 1.60
    r0, r1 = o((.06, Y, 5.98), u, .30, .25), o((.80, Y, 4.70), u, .28, .24); k.loft([r0, r1], "black", cap0=False, wh=.024); wrap(k, at(r0, r1, .26), at(r0, r1, .74), (6, 7, 8), .05, "red", inset=.02, wh=.016); wrap(k, at(r0, r1, .26), at(r0, r1, .74), (2, 3, 4), .05, "red", inset=.02, wh=.016, low=False)
    c = at(r0, r1, .34); m = sum(c, V((0, 0, 0))) / 8; J = B.Frame((m.x, Y + .24, m.z), (1, 0, 0), (0, 0, 1), (0, 1, 0)); disc(k, J, 0, 0, .25, .12, "gun", h0=-.03, n=12, high=False); disc(k, J, 0, 0, .25, .12, "gun", h0=-.03, n=32, low=False, wh=.014); disc(k, J, 0, 0, .14, .15, "steel", h0=.1, n=24, low=False, wh=.008); hoop(k, J, 0, 0, .175, .21, .135, "yellow", h0=.1, n=32, low=False, wh=.004)


def mount(k):
    """the arm's end: an eight-cornered drum across the machine; on its outer face a round plate stands out, the seat for any weapon, wide enough to touch narrow and high ones (heavy bolter) as well, and closed without one"""
    X, Z = .924, 4.50; k.mid = V((X, 1.7, Z)); C = lambda r, y: cross(r, r, y, X, Z); c = lambda r, y, n=32: [V((X + math.cos(2 * math.pi * i / n) * r, y, Z + math.sin(2 * math.pi * i / n) * r)) for i in range(n)]
    r1 = C(.64, 1.90); k.loft([C(.42, 1.36), C(.58, 1.45), C(.60, 1.51), r1], "black", cap1=False, wh=.024, fold=0); r0 = C(.605, 1.54); wrap(k, r0, at(r0, r1, .95), (0, 1, 2), .03, "red", inset=.014, wh=.016, low=False); wrap(k, r0, at(r0, r1, .95), (3, 4, 5, 6, 7), .03, "gun", inset=.014, wh=.016, low=False)
    T.slats(k, B.Frame((X + .625, 1.715, Z), (0, 1, 0), (0, 0, 1), (1, 0, 0)), -.115, .115, -.15, .15, 4, h=.075, mat="steel", low=False)
    k.bolts(B.Frame((X, 1.36, Z), (1, 0, 0), (0, 0, 1), (0, -1, 0)), [(math.cos(math.pi / 3 * i) * .28, math.sin(math.pi / 3 * i) * .28) for i in range(6)], r=.045, h=.03)      # the inner face
    k.loft([C(.64, 1.88), C(.715, 1.91), C(.715, 2.07), C(.66, 2.10)], "yellow", cap0=False, cap1=False, wh=.018, fold=0)      # the yellow ring
    k.loft([C(.62, 2.08), C(.68, 2.13), C(.68, 2.22), C(.62, 2.27)], "steel", cap0=False, wh=.016, fold=0)      # the collar's rim
    # the housing: an armoured box bolted on the collar; every weapon's inner side sinks into it, so that small ones do not hang beside the arm (user 2026-12-23)
    box = lambda x, z0, z1, c, y: [V((X + p, y, q)) for p, q in ((x, z1 - c), (x - c, z1), (-x + c, z1), (-x, z1 - c), (-x, z0 + c), (-x + c, z0), (x - c, z0), (x, z0 + c))]
    r2, r3, r4, r5 = box(.50, 4.00, 5.06, .13, 2.20), box(.56, 3.95, 5.12, .14, 2.27), box(.56, 3.95, 5.12, .14, 2.64), box(.51, 4.00, 5.07, .12, 2.72); k.mid = V((X, 2.45, 4.53)); k.loft([r2, r3, r4, r5], "gun", cap0=False, wh=.020, fold=0)
    wrap(k, at(r3, r4, .10), at(r3, r4, .90), (0, 1, 2), .028, "red", inset=.022, wh=.012); wrap(k, at(r3, r4, .10), at(r3, r4, .90), (4, 5, 6), .028, "red", inset=.022, wh=.012, low=False)
    for x in (1, -1): F = B.Frame((X + x * .56, 2.455, 4.53), (0, 1, 0), (0, 0, 1), (x, 0, 0)); T.slats(k, F, -.115, .115, -.33, .33, 7, h=.07, mat="steel", low=False)
    F = B.Frame((X, 2.72, 4.53), (1, 0, 0), (0, 0, 1), (0, 1, 0)); k.plate(F, [(-.40, -.42), (.40, -.42), (.43, -.39), (.43, .39), (.40, .42), (-.40, .42), (-.43, .39), (-.43, -.39)], .012, "steel", h0=-.02, low=False, wh=.008)
    hoop(k, F, 0, 0, .245, .285, .024, "yellow", h0=.0, n=40, low=False, wh=.004); disc(k, F, 0, 0, .23, .028, "gun", h0=0, n=40, low=False, wh=.010); k.rect(B.Frame(F(0, 0, .028), F.u, F.v, F.n), -.13, .13, -.032, .032, .010, "hole", h0=-.01, low=False, wh=.004)      # closed with a lock when no weapon is on it
    k.bolts(F, [(x * .345, z * .335) for x in (-1, 1) for z in (-1, 1)], r=.044, h=.032)


def pelvis(k):
    R = [okt(.50, .46, .18, 4.46, .04), okt(.66, .52, .20, 4.18, .06), okt(.58, .42, .16, 3.52, .10), okt(.34, .22, .08, 2.90, .14)]; k.loft(R, "black", wh=.03, fold=0); k.mid = V((0, 0, 3.6)); a, b, c, d = R; w = lambda i, s, r: [r[i % 8], r[(i + 1) % 8], s[(i + 1) % 8], s[i % 8]]
    k.skin([w(i, b, c) for i in (6, 7, 8)] + [w(i, c, at(d, c, .10)) for i in (6, 7, 8)], .07, "red", inset=.025, wh=.02, fold=1.); wrap(k, at(c, b, .05), at(c, b, .95), (2, 3, 4), .06, "red", inset=.03, wh=.018); wrap(k, at(d, c, .1), at(d, c, .9), (3,), .05, "gun", inset=.04, wh=.014, low=False)
    F, h = slope((.68, 3.52), (.72, 4.18), (1, 0, 0)); T.slats(k, B.Frame(F(0, 0, .05), F.u, F.v, F.n), -.17, .17, -.22, .22, 6, h=.06, mat="steel", low=False, frame="gun", w=.045)
    G, g = slope((.48, 2.90), (.68, 3.52), (1, 0, 0)); T.slats(k, B.Frame(G(0, .06, .05), G.u, G.v, G.n), -.13, .13, -.18, .18, 5, h=.06, mat="steel", low=False, frame="gun", w=.04)
    k.loft([okt(.74, .60, .24, z, .06) for z in (4.12, 4.28)], "gun", wh=.02); k.tube((.05, -.80, 3.72), (.05, .80, 3.72), .26, "gun", n=10, wh=.02)      # the belt, and what the thrusters hang on


def build(k):
    s = k.solid; k.solid = lambda pts, *a, **kw: s([V(p) - O[0] for p in pts], *a, **kw)
    k.stripe = ((1, 0, 1), .30); O[0] = HEAD; k.group("kopf", mirror=True); hood(k); torso(k); pad(k); mount(k); O[0] = HIP; k.group("becken", mirror=True); pelvis(k)


main("spy-locator-6-hand", "hand-phantom/rumpf", build, edge=.034, ao=.36)
