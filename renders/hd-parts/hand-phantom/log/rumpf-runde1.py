"""The Phantom by hand, after renders/concepts/endgame/phantom/phantom-g.png: hood round the eye box, torso, shoulders with the gun mounts (group kopf, node head), pelvis (group becken, node hip).
Written in the machine's own metres (z from the ground), each group moved into its node. The mounts' faces stand where HeroSeat puts a weapon's inner side: x .924, z 4.50, y 2.38.   -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
sys.path.insert(0, W + "hand-thresher"); from tteile import rimmed
HEAD, HIP = V((0, 0, 4.44)), V((0, 0, 3.504)); O = [V((0, 0, 0))]
# the hood's stations from the opening to the tail: ridge, brow, cheek, jaw, chin (y > 0)
ST = [[(1.18, 0, 7.72), (1.22, .56, 7.48), (1.30, 1.06, 6.72), (1.32, .80, 5.86), (1.32, .30, 5.46)],
      [(.52, 0, 8.14), (.50, .64, 7.80), (.48, 1.22, 6.78), (.46, 1.02, 5.96), (.46, .46, 5.62)],
      [(-.32, 0, 8.50), (-.36, .60, 8.04), (-.40, 1.20, 6.86), (-.42, 1.06, 6.08), (-.42, .52, 5.76)],
      [(-1.10, 0, 8.74), (-1.10, .38, 8.18), (-1.12, .90, 6.98), (-1.06, .90, 6.20), (-1.02, .46, 5.86)],
      [(-1.86, 0, 8.80), (-1.74, .15, 8.28), (-1.52, .44, 7.14), (-1.38, .52, 6.36), (-1.28, .32, 6.00)]]


def cat(p, t):
    """a smooth line through the points p, t from 0 to len - 1"""
    i = max(0, min(int(t), len(p) - 2)); f = t - i; a = [V(q) for q in p]; g = lambda j: a[j] if 0 <= j < len(a) else (a[0] * 2 - a[1] if j < 0 else a[-1] * 2 - a[-2]); q0, q1, q2, q3 = (g(i + d) for d in (-1, 0, 1, 2))
    return (q1 * 2 + (q2 - q0) * f + (q0 * 2 - q1 * 5 + q2 * 4 - q3) * f * f + (q1 * 3 - q0 - q2 * 3 + q3) * f ** 3) * .5


def H(r, c): return cat([cat(s, c) for s in ST], r)


CZ = 6.62


def ring9(r, f=1., dx=0.):
    P = [V(p) for p in ST[r]] if isinstance(r, int) else [H(r, i) for i in range(5)]; Q = P + [V((p.x, -p.y, p.z)) for p in P[:0:-1]]; return [V((p.x + dx, p.y * f, CZ + (p.z - CZ) * f)) for p in Q]


def okt(hx, hy, c, z, x=0.): return [V((x + a, b, z)) for a, b in ((hx, hy - c), (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c), (-hx + c, -hy), (hx - c, -hy), (hx, -hy + c))]


def hood(k):
    k.mid = V((-.2, 0, 6.9)); inn = lambda f, x: [V((x, p.y * f, CZ + (p.z - CZ) * f)) for p in ring9(0)]
    k.loft([ring9(r, .945) for r in (4, 3, 2, 1)] + [ring9(.14, .945), ring9(.14, .84), inn(.82, .22)], "black", wh=.03, fold=0)      # the dark shell under the plates, hollow in front
    k.loft([ring9(.02, .80), inn(.76, .27)], "hole", cap0=False, wh=.01, fold=0)      # the dark round the face
    k.loft([ring9(.16, .96), ring9(.02, 1.0), ring9(0, .98, .05), ring9(0, .905, .05), ring9(0, .875, .0), ring9(.14, .84)], "gun", cap0=False, cap1=False, wh=.018, fold=0)      # the rim of the opening
    k.hull([V((x, y, z)) for x, h, z0, z1 in ((.15, .42, 6.25, 7.1), (.46, .36, 6.3, 6.95)) for y in (-h, h) for z in (z0, z1)], "black", wh=.02)      # what the eye box is held by
    out = lambda p: V(p) - V((-.2, 0, 6.8)); L = lambda r, c: H(r, c)
    # each side: the long upper plate from the ridge to the cheek and, let in under it, the jaw's plate with the vent
    f = rimmed(k, [[L(r, c) for c in (.16, .55, 1.0, 1.45, 1.86)] for r in (.05, .7, 1.4, 2.2, 3., 3.92)], out, rim=.075, h=.050, th=.13, soft=True, back=False, wh=.018)
    g = rimmed(k, [[L(r, c) for c in (1.94, 2.5, 3.0, 3.55)] for r in (.05, 1., 2., 3., 3.85)], out, rim=.065, h=.030, th=.12, soft=True, back=False, wh=.016)
    for r, c in ((.12, .25), (.12, 3.7), (1.5, 3.75), (3., 3.75), (4.7, 3.5), (4.7, .4), (2., .2), (3.4, .2)): k.bolts(f(r, c), [(0, 0)], r=.040, h=.032)
    for r, c in ((.15, .3), (.15, 2.7), (3.75, .35), (3.75, 2.7), (2.4, 2.75)): k.bolts(g(r, c), [(0, 0)], r=.036, h=.030)
    T.slats(k, g(1.45, .56), -.14, .14, -.24, .24, 6, h=.055, mat="gun", low=False, frame="steel", w=.045)
    G = f(1.05, 2.7); k.rect(G, -.135, .135, -.235, .235, .012, "hole", h0=-.01, cut=.03, low=False, wh=.004); [k.rect(G, x - .035, x + .035, -.20, .20, .030, "yellow", h0=-.01, cut=.02, low=False, wh=.005) for x in (-.07, .07)]
    for r0, r1, m, n in ((.05, .80, "yellow", 2), (.88, 3.88, "gun", 5)):      # the ridge between the plates, yellow in front
        q = [[H(r0 + (r1 - r0) * i / (n - 1), 0) + V((0, y * .11, .045 - abs(y) * .075)) for y in (-1, 0, 1)] for i in range(n)]
        k.skin([[q[i][j], q[i][j + 1], q[i + 1][j + 1], q[i + 1][j]] for i in range(n - 1) for j in (0, 1)], .045, m, inset=.005, h0=-.14, wh=.014)
    P = ring9(4, .97); k.loft([P, [V((p.x - .22 + (p.z - 7) * -.03, p.y * .72, 7.4 + (p.z - 7.4) * .95 + .10)) for p in P]], "gun", cap0=False, wh=.03, fold=0)      # the dark tail
    F, h = slope((-1.58, 6.51), (-1.744, 7.25), (-1, 0, 0)); T.slats(k, F, -.19, .19, -.32, .32, 6, h=.075, mat="steel", low=False)


RT = [okt(.34, .60, .18, 5.84, -.22), okt(.74, .94, .34, 5.44, .06), okt(.88, 1.00, .36, 5.10, .10), okt(.68, .66, .24, 4.34, .04), okt(.56, .52, .20, 4.10, .02)]


def torso(k):
    R = RT; k.loft(R, "black", cap0=True, wh=.03); k.mid = V((0, 0, 5.0)); t, a, b, c, d = R; w = lambda i, s, r: [r[i % 8], r[(i + 1) % 8], s[(i + 1) % 8], s[i % 8]]; lo = 6, 7, 8
    k.skin([w(i, at(a, t, .30), a) for i in lo] + [w(i, a, b) for i in lo] + [w(i, b, at(c, b, .06)) for i in lo], .07, "red", inset=.025, wh=.022, fold=1.)      # the chest: one plate folded over the front
    F, h = slope((.72, 4.34), (.98, 5.10), (1, 0, 0)); k.plate(F, [(-.24, -h + .06), (.24, -h + .06), (.40, h - .10), (.34, h - .02), (-.34, h - .02), (-.40, h - .10)], .115, "red", h0=.05, wh=.018); T.lamp(k, B.Frame(F(0, -.10, .105), F.u, F.v, F.n), -.17, .17, -.05, .05, h=.035, frame="gun", w=.045)
    k.bolts(F, [(s * .31, h - .13) for s in (-1, 1)] + [(s * .19, -h + .14) for s in (-1, 1)], r=.032, h=.14)
    G = lambda s: B.Frame((at(c, b, .55)[0 if s > 0 else 6] + at(c, b, .55)[1 if s > 0 else 7]) / 2, (at(c, b, .55)[0 if s > 0 else 6] - at(c, b, .55)[1 if s > 0 else 7]).normalized(), (0, 0, 1), (1, s, 0))
    for s in (-1, 1): Q = G(s); T.slats(k, B.Frame(Q(0, .05, .05), Q.u, Q.v, Q.n), -.13, .13, -.16, .16, 5, h=.075, mat="steel", low=False)
    wrap(k, at(c, b, .06), at(c, b, .94), (1, 5), .05, "gun", inset=.05, wh=.016, low=False); wrap(k, at(b, a, .06), at(b, a, .95), (1, 2, 3, 4, 5), .05, "gun", inset=.04, wh=.016)
    wrap(k, at(c, b, .05), at(c, b, .95), (2,), .06, "red", inset=.03, wh=.018); wrap(k, at(c, b, .05), at(c, b, .95), (4,), .06, "red", inset=.03, wh=.018)
    for i in range(6): z = 4.34 + i * .27; x = (-.66, -.72, -.78, -.83, -.80, -.68)[i]; k.loft([[V((x + p, y, z + q)) for p, q in ((.14, -.09), (-.11, -.07), (-.14, .06), (.14, .09))] for y in (-.22, .22)], "steel", wh=.02, low=i % 2 == 0)      # the ribbed spine
    k.loft([ [V((p.x * .60 - .36, p.y * .66, z)) for p in R[1]] for z in (5.40, 6.05)], "gun", cap0=False, wh=.02)      # the neck


def pad(k):
    k.mid = V((.1, 1.3, 5.7)); f = rimmed(k, [[V(p) for p in r] for r in (((-.92, .98, 5.62), (-.92, 1.50, 5.66), (-.86, 1.92, 5.50), (-.72, 2.08, 5.36)), ((-.62, .92, 6.06), (-.60, 1.52, 6.12), (-.56, 1.98, 5.94), (-.52, 2.16, 5.58)),
        ((.66, 1.02, 6.06), (.68, 1.54, 6.12), (.68, 1.98, 5.94), (.66, 2.16, 5.58)), ((1.00, 1.12, 5.58), (1.04, 1.54, 5.64), (1.02, 1.92, 5.52), (.96, 2.08, 5.32)))], lambda p: V(p) - V((.1, 1.4, 5.2)), rim=.075, h=.045, th=.14, back=True, wh=.02)
    for r, c in ((.35, .3), (.35, 2.6), (2.65, .3), (2.65, 2.6), (1.12, 2.7), (1.88, 2.7)): k.bolts(f(r, c), [(0, 0)], r=.038, h=.034)
    G = f(1.5, 1.5); k.rect(G, -.175, .175, -.235, .235, .012, "hole", h0=-.01, cut=.03, low=False, wh=.004)
    for a in (-.10, .10): k.rect(G, a - .04, a + .04, -.20, .20, .030, "yellow", h0=-.01, cut=.02, low=False, wh=.006)
    k.hull([V((x, y, z)) for x, y, z in ((-.52, .60, 5.90), (.60, .60, 5.90), (-.50, 1.72, 5.92), (.60, 1.72, 5.92), (-.44, 1.86, 5.50), (.60, 1.86, 5.50), (-.40, .60, 5.20), (.50, .60, 5.20))], "black", wh=.03, fold=0)
    # the arm: from under the pad forwards and down into the drum, a red plate on it, the round joint outside
    o = lambda c, u, hx, hy: [V(c) + V(u) * a + V((0, b, 0)) for a, b in ((hx, hy - .1), (hx - .1, hy), (-hx + .1, hy), (-hx, hy - .1), (-hx, -hy + .1), (-hx + .1, -hy), (hx - .1, -hy), (hx, -hy + .1))]; u = V((.86, 0, .51))
    r0, r1 = o((.08, 1.42, 5.62), u, .34, .30), o((.74, 1.42, 4.66), u, .30, .27); k.loft([r0, r1], "black", cap0=False, wh=.024); wrap(k, at(r0, r1, .18), at(r0, r1, .74), (6, 7, 8), .05, "red", inset=.02, wh=.016); wrap(k, at(r0, r1, .18), at(r0, r1, .74), (2, 3, 4), .05, "red", inset=.02, wh=.016, low=False)
    c = at(r0, r1, .36); m = sum(c, V((0, 0, 0))) / 8; J = B.Frame((m.x, 1.70, m.z), (1, 0, 0), (0, 0, 1), (0, 1, 0)); disc(k, J, 0, 0, .27, .12, "gun", h0=-.03, n=12, high=False); disc(k, J, 0, 0, .27, .12, "gun", h0=-.03, n=32, low=False, wh=.014); disc(k, J, 0, 0, .15, .15, "steel", h0=.1, n=24, low=False, wh=.008); hoop(k, J, 0, 0, .19, .225, .135, "yellow", h0=.1, n=32, low=False, wh=.004)


def mount(k):
    """the arm's end: an eight-cornered drum across the machine; its outer face is the seat for any weapon and closed without one"""
    X, Z = .924, 4.50; k.mid = V((X, 1.7, Z)); C = lambda r, y: cross(r, r, y, X, Z); c = lambda r, y, n=32: [V((X + math.cos(2 * math.pi * i / n) * r, y, Z + math.sin(2 * math.pi * i / n) * r)) for i in range(n)]
    r0, r1 = C(.60, 1.50), C(.64, 1.90); k.loft([C(.42, 1.06), C(.58, 1.16), C(.60, 1.24), r1], "black", cap1=False, wh=.024, fold=0); r0 = C(.605, 1.27); wrap(k, r0, at(r0, r1, .95), (0, 1, 2), .03, "red", inset=.014, wh=.016, low=False); wrap(k, r0, at(r0, r1, .95), (3, 4, 5, 6, 7), .03, "gun", inset=.014, wh=.016, low=False)
    T.slats(k, B.Frame((X + .64, 1.57, Z), (0, 1, 0), (0, 0, 1), (1, 0, 0)), -.17, .17, -.15, .15, 4, h=.075, mat="steel", low=False)
    k.loft([C(.42, 1.10), C(.42, 1.02)], "steel", cap0=False, wh=.012, fold=0); k.bolts(B.Frame((X, 1.02, Z), (1, 0, 0), (0, 0, 1), (0, -1, 0)), [(math.cos(math.pi / 3 * i) * .30, math.sin(math.pi / 3 * i) * .30) for i in range(6)], r=.045, h=.03)      # the inner face
    k.loft([C(.64, 1.88), C(.715, 1.91), C(.715, 2.07), C(.66, 2.10)], "yellow", cap0=False, cap1=False, wh=.018, fold=0)      # the yellow ring
    k.loft([C(.62, 2.08), C(.68, 2.13), C(.68, 2.27), C(.63, 2.33), C(.52, 2.33), C(.50, 2.25)], "steel", cap0=False, cap1=False, wh=.016, fold=0)      # the collar's rim
    k.loft([C(.53, 2.20), C(.53, 2.265)], "black", cap0=False, wh=.006, fold=0)
    F = B.Frame((X, 2.265, Z), (1, 0, 0), (0, 0, 1), (0, 1, 0)); hoop(k, F, 0, 0, .30, .49, .035, "gun", n=32, low=False, wh=.008); k.loft([c(.29, 2.25, 12), c(.29, 2.40, 12), c(.235, 2.44, 12), c(.235, 2.61, 12), c(.19, 2.65, 12)], "steel", cap0=False, high=False)
    k.loft([c(.29, 2.25), c(.29, 2.40), c(.235, 2.44), c(.235, 2.47)], "steel", cap0=False, cap1=False, low=False, wh=.012); k.loft([c(.235, 2.47), c(.215, 2.48), c(.215, 2.54), c(.235, 2.55)], "black", cap0=False, cap1=False, low=False, wh=.006); k.loft([c(.235, 2.55), c(.235, 2.61), c(.19, 2.65)], "steel", cap0=False, low=False, wh=.012)
    k.bolts(F, [(math.cos(math.pi / 4 * i) * .40, math.sin(math.pi / 4 * i) * .40) for i in range(8)], r=.045, h=.070)
    k.rect(B.Frame(F(0, 0, .385), F.u, F.v, F.n), -.12, .12, -.03, .03, .010, "hole", h0=-.01, cut=.02, low=False, wh=.004)      # the lock's slot in the cap


def pelvis(k):
    R = [okt(.56, .52, .20, 4.36, .02), okt(.74, .62, .24, 4.10, .04), okt(.68, .52, .22, 3.50, .08), okt(.40, .28, .12, 2.92, .14)]; k.loft(R, "black", wh=.03, fold=0); k.mid = V((0, 0, 3.6)); a, b, c, d = R; w = lambda i, s, r: [r[i % 8], r[(i + 1) % 8], s[(i + 1) % 8], s[i % 8]]
    k.skin([w(i, b, c) for i in (6, 7, 8)] + [w(i, c, at(d, c, .10)) for i in (6, 7, 8)], .07, "red", inset=.025, wh=.02, fold=1.); wrap(k, at(c, b, .05), at(c, b, .95), (2, 3, 4), .06, "red", inset=.03, wh=.018); wrap(k, at(d, c, .1), at(d, c, .9), (3,), .05, "gun", inset=.04, wh=.014, low=False)
    F, h = slope((.76, 3.50), (.78, 4.10), (1, 0, 0)); T.slats(k, B.Frame(F(0, 0, .05), F.u, F.v, F.n), -.17, .17, -.22, .22, 6, h=.06, mat="steel", low=False, frame="gun", w=.045)
    G, g = slope((.54, 2.92), (.76, 3.50), (1, 0, 0)); T.slats(k, B.Frame(G(0, .06, .05), G.u, G.v, G.n), -.13, .13, -.18, .18, 5, h=.06, mat="steel", low=False, frame="gun", w=.04)
    k.loft([okt(.84, .72, .28, z, .04) for z in (4.02, 4.18)], "gun", wh=.02); k.tube((.05, -1.0, 3.72), (.05, 1.0, 3.72), .26, "gun", n=10, wh=.02)      # the belt, and what the thrusters hang on


def build(k):
    s = k.solid; k.solid = lambda pts, *a, **kw: s([V(p) - O[0] for p in pts], *a, **kw)
    k.stripe = ((1, 0, 1), .30); O[0] = HEAD; k.group("kopf", mirror=True); hood(k); torso(k); pad(k); mount(k); O[0] = HIP; k.group("becken", mirror=True); pelvis(k)


main("spy-locator-6-hand", "hand-phantom/rumpf", build, edge=.034, ao=.36)
