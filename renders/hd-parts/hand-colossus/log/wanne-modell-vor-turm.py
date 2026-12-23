"""The Colossus's lower body after colossus-g.png: a fat rounded shell that bulges over both tracks, a great round lamp in each front corner, louvred windows in the flanks, two hoses over the bow, the keel with its ribs;
the two shoulders that carry the side launchers; and a track's skirt (its own node's space). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-colossus")
from ckit import *
S = Body([plan(2.50, 7.30, -4.70, 4.85), plan(2.80, 7.76, -5.10, 5.24), plan(3.62, 7.95, -5.32, 5.38), plan(4.42, 7.48, -4.98, 4.96), plan(4.98, 6.65, -4.55, 4.28), plan(5.16, 6.00, -4.35, 3.95)], (1.4, 0, 3.4))


def shell(k):
    k.group("wanne", mirror=True); X = (1, -1); k.loft(S.R, "black", wh=.06); k.mid = S.mid
    # red all round the bulge in few big plates; a dark foot below, a dark ledge above
    S.plate(k, (0, 1, 2), 1.04, 3.96, .12, "red", .03, .02, inset=.03, wh=.045, fold=2.0); S.plate(k, (5, 6), 1.04, 3.96, .085, "red", .03, .03, inset=.03, wh=.045, fold=2.0, low=False); S.plate(k, (4,), 1.04, 3.96, .09, "gun", .03, .03, inset=.03, wh=.035, fold=1.8, low=False)
    k.mid = S.mid; k.skin(S.sheet(15, .02, .98, 1.04, 3.96), .16, "red", inset=.03, wh=.045, fold=2.0)
    for js in ((0, 1, 2), (3,), (4, 5, 6), (15,), (7,)): S.plate(k, js, 4.06, 4.94, .06, "gun", .02, .02, inset=.02, wh=.025, low=False); S.plate(k, js, .08, .94, .05, "gun", .02, .02, inset=.02, wh=.025, low=False)
    S.bolts(k, 0, [(.10, 1.2), (.10, 2.9), (.10, 3.8)], r=.075, h=.165); S.bolts(k, 2, [(.86, 1.2), (.86, 2.12), (.86, 3.8)], r=.075, h=.165); S.bolts(k, 5, [(.16, 1.2), (.16, 2.9), (.16, 3.8)], r=.075, h=.125); S.bolts(k, 6, [(.86, 1.2), (.86, 3.8)], r=.075, h=.125)
    # the flanks: two red plates side by side, a louvred window in each, tabs that hang down over the skirt
    for i, (u0, u1) in enumerate(((.02, .485), (.515, .98))):
        for sd in X:
            k.mid = S.mid; k.skin(S.cells(3, sd, u0, u1, 1.04, 3.96), .085, "red", inset=.03, wh=.045, fold=2.0, low=False); F = S.F(3, sd, (u0 + u1) / 2, 2.5); vent(k, F, -.95, .95, -.29, .27, 5, h=.17, mat="steel", w=.12)
            F = S.F(3, sd, (u0 + u1) / 2, 1.5); k.rect(F, -.90, .90, -.25, .23, .100, "gun", h0=.05, cut=.06, wh=.015, low=False); rost(k, B.Frame(F.o + F.n * .094, F.u, F.v, F.n), -.80, .80, -.17, .15, 3, h=.032)
            a, b = S.at(3, sd, u0 + .06, 1.), S.at(3, sd, u1 - .06, 1.); y = sd * 5.27; e = .16 if a.x > b.x else -.16
            k.loft([[V((x, yy, z)) for x, z in ((a.x, 3.0), (b.x, 3.0), (b.x, 2.55), (b.x + e * 1.5, 2.05), (a.x - e * 1.5, 2.05), (a.x, 2.55))] for yy in (y - sd * .04, y + sd * .10)], "red", wh=.03); k.bolts(B.Frame((0, y + sd * .10, 2.24), (1, 0, 0), (0, 0, 1), (0, sd, 0)), [(a.x - e * 2.6, 0), (b.x + e * 2.6, 0)], r=.06, h=.035)
        S.bolts(k, 3, [(u, v) for u in (u0 + .04, u1 - .04) for v in (1.16, 3.0, 3.84)], r=.070, h=.125)
    # the great lamps in the front corners: a red cowl growing out of the shell, a steel mouth, light behind dark bars
    for sd in X:
        c = V((0, sd * 3.70, 3.76)); d = (1, 0, 0); drum(k, c, d, [(5.2, 1.30), (7.10, 1.18), (7.80, 1.04)], "red", n=14, wh=.045); drum(k, c, d, [(7.68, .98), (8.28, .98), (8.36, .92), (8.36, .78), (8.28, .72), (7.86, .70)], "steel", n=14, wh=.025, coarse=[(7.68, .98), (8.30, .98), (8.36, .92), (8.36, .75), (7.86, .70)])
        G = drum(k, c, d, [(7.84, .74), (7.92, .74)], "hole", n=14, cap1=True, wh=.004); G = B.Frame(c + V((7.92, 0, 0)), (0, 1, 0), (0, 0, 1), (1, 0, 0)); disc(k, G, 0, 0, .56, .05, "lamp", n=40, low=False, wh=.01)
        for b in (-.36, -.12, .12, .36): w = math.sqrt(.70 ** 2 - b * b); k.rect(G, -w, w, b - .055, b + .055, .125, "gun", h0=.03, wh=.02, low=False)
        k.bolts(B.Frame(c + V((8.36, 0, 0)), (0, 1, 0), (0, 0, 1), (1, 0, 0)), [(.85 * math.cos(t), .85 * math.sin(t)) for t in (i * math.pi / 4 + .39 for i in range(8))], r=.040, h=.03)
    # the bow: the seat of the eye box, a hose on each side of it from the ledge down to the bow's edge
    k.loft([[V((x, y, z)) for y, z in ((-h, z0 + .14), (-h, z1 - .14), (-h + .14, z1), (h - .14, z1), (h, z1 - .14), (h, z0 + .14), (h - .14, z0), (-h + .14, z0))] for x, h, z0, z1 in ((7.7, .80, 3.06, 4.02), (8.22, .80, 3.06, 4.02), (8.28, .73, 3.13, 3.95))], "gun", cap0=False, wh=.03); k.bolts(B.Frame((8.28, 0, 3.54), (0, 1, 0), (0, 0, 1), (1, 0, 0)), [(s * .62, z) for s in X for z in (-.26, .26)], r=.045, h=.03)
    for sd in X:
        y = sd * 1.28; hose(k, [(6.65, y, 4.86), (7.55, y, 5.20), (8.52, y, 4.30), (7.84, y, 2.98)], .160, .190, 20, "gun", n=6, m=7, nh=24)
        for p, q in (((6.52, 4.74), (6.92, 5.06)), ((8.08, 3.28), (7.76, 2.90))): k.tube((p[0], y, p[1]), (q[0], y, q[1]), .25, "steel", n=8, cap0=False, high=False); k.tube((p[0], y, p[1]), (q[0], y, q[1]), .25, "steel", n=24, low=False, wh=.03)
    # hoses from the ledge into the plinth
        p = [(5.10, sd * 4.20, 5.00), (4.60, sd * 5.05, 5.75), (3.30, sd * 5.00, 5.95), (2.70, sd * 3.62, 5.42)]; hose(k, p, .160, .190, 20, "gun", n=6, m=8, nh=24); k.tube((5.20, sd * 4.05, 4.80), (5.02, sd * 4.36, 5.16), .25, "steel", n=8, cap0=False, high=False); k.tube((5.20, sd * 4.05, 4.80), (5.02, sd * 4.36, 5.16), .25, "steel", n=24, low=False, wh=.03)
    # behind: a wide cooler, yellow bars, red lights
    F = S.fr(7, .5, 1.62); vent(k, F, -1.45, 1.45, -.34, .38, 5, h=.17, mat="steel", w=.12); F = S.fr(7, .5, 2.5); k.rect(F, -1.70, 1.70, -.36, .36, .08, "gun", wh=.03); [k.rect(F, -1.5, 1.5, b - .085, b + .085, .13, "yellow", wh=.02, low=False) for b in (-.15, .15)]; k.panel(S.sheet(7, .03, .97, 3.05, 3.95)[0], "red", inset=.02, h=.10, wh=.035)
    # the keel between the tracks: a red bow plate with raised ribs, dark behind
    P = [(7.55, 2.70), (7.62, 2.30), (6.85, .95), (6.35, .80), (-4.15, .80), (-4.95, 1.55), (-4.95, 2.70)]; k.loft([[V((x, y, z)) for x, z in P] for y in (-1.27, 1.27)], "black", wh=.05); f = B.Frame((7.235, 0, 1.625), (0, 1, 0), V((.77, 0, 1.35)).normalized(), (1, 0, -.5)); k.rect(f, -1.20, 1.20, -.72, .72, .08, "red", wh=.03)
    for a in (-.88, -.44, 0, .44, .88): k.plate(f, [(a - .13, -.62), (a + .07, -.62), (a + .15, .30), (a - .05, .30)], .125, "steel", taper=.02, wh=.03, low=False)
    k.bolts(f, [(s * 1.06, b) for s in X for b in (-.58, .58)] + [(s * .4, .56) for s in X], r=.055, h=.12); f = B.Frame((-4.95, 0, 2.1), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); vent(k, f, -.85, .85, -.36, .36, 4, h=.12, mat="steel", w=.10)
    # the shoulders: thick straight stumps along the side launchers' own axes (they point straight ahead, user 2026-12-23), dark with red armour; on top the turntable and the armoured box every weapon stands in
    for sd in X:
        o = V((1.35, sd * 6.69, 6.12)); d = V((0, sd * .7071, .7071)); w = V((0, sd * .7071, -.7071)); u = w.cross(d).normalized(); O = lambda t, r: circ(o - d * t, u, w, r, 8, .5); ub = u * (1 if u.x > 0 else -1); r = [[V((1.35, sd * 4.25, 4.22)) + V((1, 0, .02)) * ((p - o + d * 1.7).dot(ub) * 1.42) + V((0, sd * .56, -.83)) * ((p - o + d * 1.7).dot(w) * .74) for p in O(1.7, 1.34)], O(1.7, 1.34), O(.42, 1.22), O(.26, 1.10)]; r.insert(1, at(r[0], r[1], .5)); k.loft(r, "black", cap0=False, wh=.05)
        k.mid = o - d * 2; c = [i for i in range(8) if (r[2][i] + r[2][(i + 1) % 8] - (o - d * 1.7) * 2).dot(V((.55, sd * .75, -.1))) > .8]; [wrap(k, at(r[a], r[a + 1], e), at(r[a], r[a + 1], f), (i,), .045 if i in c else .04, "red" if i in c else "gun", inset=.04, wh=.03, low=False) for i in range(8) for a, e, f in ((1, .08, .94), (2, .03, .62))]
        wrap(k, at(r[2], r[3], .68), at(r[2], r[3], .97), range(8), .07, "yellow", inset=.01, wh=.025, low=False); drum(k, o - d * .30, d, [(0, 1.08), (.24, 1.08), (.30, 1.02), (.30, .84), (.24, .80)], "steel", n=14, wh=.02, coarse=[(0, 1.08), (.30, 1.05), (.30, .80)])
        # the box: eight corners, up into the underside of the twin launcher; bolted plates round it, a closed lock on its lid
        ex, oc = V((1, 0, 0)), lambda t, a, c: [o + d * t + V((1, 0, 0)) * p + w * q for p, q in ((a, c - a), (a, a - c), (a - c, a), (c - a, a), (-a, a - c), (-a, c - a), (c - a, -a), (a - c, -a))]; k.mid = o + d * .3; k.loft([oc(-.10, .86, .26), oc(.46, .86, .26), oc(.86, .68, .20)], "gun", cap0=False, wh=.03)
        for n, a in ((ex, w), (-ex, w), (w, ex), (-w, ex)):
            m = "red" if abs(n.x) > .5 else "yellow"; F = B.Frame(o + n * .86, a, d, n); k.plate(F, [(-.54, .06), (.54, .06), (.54, .40), (-.54, .40)], .045, m, taper=.012, wh=.014, low=False); k.bolts(F, [(p, .23) for p in (-.45, .45)], r=.035, h=.065)
            if m == "red": [k.rect(F, p - .035, p + .035, .12, .34, .050, "hole", h0=.02, wh=.005, low=False) for p in (-.24, -.08, .08, .24)]
        F = B.Frame(o + d * .86, ex, w, d); k.rect(F, -.56, .56, -.56, .56, .025, "steel", cut=.12, wh=.014, low=False); hoop(k, F, 0, 0, .32, .40, .045, "yellow", n=40, low=False, wh=.006); disc(k, F, 0, 0, .29, .06, "gun", n=40, low=False, wh=.012); k.rect(F, -.17, .17, -.04, .04, .072, "hole", h0=.04, wh=.004, low=False); k.bolts(F, [(p * .44, q * .44) for p in (1, -1) for q in (1, -1)], r=.045, h=.05)
    k.mid = S.mid


def skirt(k):
    """both faces alike and drawn in all round, so that the belt shows; the node stands at (0.21, 3.26, 3.13)"""
    k.group("skirt", mirror=True); D = V((-.21, 0, -3.13)); O = [(-4.05, .52), (6.60, .52), (7.52, 1.12), (7.40, 1.98), (6.85, 2.32), (-3.95, 2.32), (-4.55, 1.90), (-4.68, 1.10)]; c = (1.4, 1.4)
    r = lambda i, y: [V((x + (i if x < c[0] else -i), y, z + (i if z < c[1] else -i))) + D for x, z in O]
    core = [(-4.22, .26), (-4.95, .75), (-5.02, 1.35), (-4.80, 2.18), (-4.35, 2.52), (6.72, 2.52), (7.78, 2.05), (8.05, 1.45), (7.75, .78), (6.55, .26)]      # it fills the belt: no gap to look through
    k.loft([[V((x, y, z)) + D for x, z in core] for y in (-1.62, 1.62)], "black", hide=range(10), wh=.03)
    for s in (1, -1):
        k.loft([r(0, s * 1.5), r(0, s * 1.86), r(.08, s * 1.94)], "black", cap0=False, wh=.04); F = B.Frame(V((0, s * 1.94, 0)) + D, (1, 0, 0), (0, 0, 1), (0, s, 0))
        k.plate(F, [(-3.90, 1.32), (4.20, 1.32), (4.20, 2.20), (-3.85, 2.20), (-4.36, 1.84), (-4.42, 1.50)], .08, "red", taper=.03, wh=.03, low=False); k.plate(F, [(4.34, .78), (6.42, .78), (7.24, 1.28), (7.14, 1.88), (6.72, 2.20), (4.34, 2.20)], .08, "red", taper=.03, wh=.03, low=False)
        k.plate(F, [(-3.86, .66), (4.20, .66), (4.20, 1.22), (-4.28, 1.22), (-4.30, 1.06)], .05, "gun", taper=.02, wh=.025, low=False); k.plate(F, [(4.52, .92), (4.86, .92), (4.86, 2.06), (4.52, 2.06)], .11, "yellow", h0=.03, wh=.02, low=False)
        k.bolts(F, [(x, z) for x in (-3.7, -1.1, 1.5, 4.02) for z in (1.44, 2.08)] + [(6.36, .94), (6.62, 2.06), (5.02, 2.06), (5.02, .94)], r=.055, h=.12)
        for x in (-2.6, .2, 3.0): hoop(k, F, x, .94, .10, .20, .09, "steel", n=20, low=False, wh=.012)


def build(k): shell(k); skirt(k)


run("aggressor-5-ballista-hand", "wanne", build)
