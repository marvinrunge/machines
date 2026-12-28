"""Military Lab 3 (node ml1e): the front wall with its heavy portal, the back wall with two finned generators and the exhausts above them."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-lab3"); from masse import *
HALF, TOP, C = 3.23, 4.55, .42


def build(k):
    k.stripe = ((.001, 1, 1), .62); k.group("vorn", mirror=True); X = 8.40; S = "extra"; G = Frame((X, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); Y = 6.0
    lab_door(k, 7.82, 9.05, 6.30, HALF, TOP, C, pocket=6.90); D = Frame((9.08, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); door_frame(k, D, HALF, TOP, w=.80, h=.16, depth=.3, corner=C)
    O = [(HALF + .74, 0), (HALF + .74, TOP + .12), (HALF - C + .33, TOP + .74), (-HALF + C - .33, TOP + .74)]; face(k, [(9.06, -O[2][0], O[2][1]), (9.06, O[2][0], O[2][1]), (8.3, O[2][0], O[2][1]), (8.3, -O[2][0], O[2][1])], (0, 0, 1), "gun", t=.2)
    for s in (1, -1):
        for a, b, n in ((O[0], O[1], (0, s, 0)), (O[1], O[2], (0, s, 1))): face(k, [(9.06, s * a[0], a[1]), (9.06, s * b[0], b[1]), (8.3, s * b[0], b[1]), (8.3, s * a[0], a[1])], n, "gun", t=.2)
        face(k, [G(s * 3.5, 0), G(s * Y, 0), G(s * Y, ZB), G(s * 3.5, ZB)], (1, 0, 0)); o = lambda q: [(s * a, b) for a, b in q]; armour(k, G, o([(4.02, .62), (Y - .02, .62), (Y - .02, 3.3), (4.02, 3.3)]), h=.17, mat=S, bolts=.08); armour(k, G, o([(4.02, 3.3), (Y - .02, 3.3), (Y - .02, ZB - .2), (4.02, ZB - .2)]), h=.17, mat=S, bolts=.08); plinth(k, G(s * 4.0, 0), G(s * Y, 0), (1, 0, 0), h=.62, t=.28); lamp_strip(k, G, *sorted((s * 4.45, s * 5.5)), 4.55, 4.85, h=.27)
    face(k, [G(-3.5, 4.6), G(3.5, 4.6), G(3.5, ZB), G(-3.5, ZB)], (1, 0, 0)); armour(k, G, [(-4.0, 5.32), (4.0, 5.32), (4.0, ZB - .2), (-4.0, ZB - .2)], h=.17, mat=S, bolts=.08); k.rect(G, -2.0, 2.0, 5.62, 6.12, .20, "stripe", h0=.1, wh=.02, low=False)
    # ---- the back
    k.group("heck", mirror=True); X = -8.09; G = Frame((X, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); face(k, [G(-Y, 0), G(Y, 0), G(Y, ZB), G(-Y, ZB)], (-1, 0, 0)); armour(k, G, [(-.46, .6), (.46, .6), (.46, 5.2), (-.46, 5.2)], h=.15, mat=S, bolts=.07, bolt_in=.22); armour(k, G, [(-2.4, 5.3), (2.4, 5.3), (2.4, ZB - .2), (-2.4, ZB - .2)], h=.17, mat=S, bolts=.08)
    for s in (1, -1):
        o = lambda q: [(s * a, b) for a, b in q]; armour(k, G, o([(4.95, .6), (Y - .02, .6), (Y - .02, 5.2), (4.95, 5.2)]), h=.15, mat=S, bolts=.07, bolt_in=.22); armour(k, G, o([(2.4, 5.3), (Y - .02, 5.3), (Y - .02, ZB - .2), (2.4, ZB - .2)]), h=.17, mat=S, bolts=.08); m = s * 2.70
        # the generator: a dark core, five grey ribs folded round it, a red plate down its back
        xo, w1, w0, z1, z0 = -10.30, 1.02, 2.12, 5.10, 2.50; ring = lambda z, e: [P(X, m - w0 - e, z), P(xo - e, m - w1 - e * .6, z), P(xo - e, m + w1 + e * .6, z), P(X, m + w0 + e, z)]; core = [P(X, m - w0, z1), P(xo, m - w1, z0), P(xo, m + w1, z0), P(X, m + w0, z1)]
        k.loft([ring(0, 0), core], "black", cap0=False, wh=.03, hide=(3,)); zz = lambda x: z0 + (z1 - z0) * (x - xo) / (X - xo)
        for i in range(5):
            a, b = .04 + .50 * i, .04 + .50 * i + .36
            for t in (1, -1): n = V((-(w0 - w1), t * (X - xo), 0)).normalized(); q = [P(X, m + t * w0, 0), P(xo, m + t * w1, 0), P(xo, m + t * .52, 0)]; e = [n, (n + V((-1, 0, 0))).normalized() * 1.12, V((-1, 0, 0))]; k.loft([[p + v * d + P(0, 0, z) for d, z in ((-.05, a), (.24, a), (.14, b), (-.05, b))] for p, v in zip(q, e)], "gun", cap0=False, wh=.03, hide=(3, 7))
        F, q, H = wall(core[1], core[2], core[3], core[0], (-1, 0, 1)); armour(k, F, [(-.50, .02), (.50, .02), (.50, H - .06), (-.50, H - .06)], h=.24, gap=.02, bolts=.075, bolt_in=.25)
        for t in (1, -1):
            for b0, b1 in ((.10, .85), (1.0, 1.75), (1.9, 2.65), (2.8, 3.4)): f = lambda b: w1 + (w0 - w1) * b / H; k.plate(F, [(t * .56, b0), (t * (f(b0) - .02), b0), (t * (f(b1) - .02), b1), (t * .56, b1)], .16, "gun", h0=-.03, wh=.035)
        k.rect(Frame(P(xo, m, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)), -.50, .50, .02, z0 - .02, .24, "red", h0=-.03, wh=.045); Q = Frame(P(xo - .24, m, 1.35), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); lamp_strip(k, Q, -.20, .20, -.55, .55, h=.08, low=False, frame="black")
        # the exhaust above it, on the roof between two fins
        y = s * 3.36; box = lambda d, z, x0=-7.9, x1=-5.15: [P(x1, y - .70 + d, z), P(x0 + d, y - .70 + d, z), P(x0 + d, y + .70 - d, z), P(x1, y + .70 - d, z)]; k.loft([box(0, ZB), box(0, 7.0), box(.10, 7.2), box(.10, 9.15, -7.35), box(.26, 9.45, -7.2)], "gun", cap0=False, wh=.05, hide=(3, 7, 11, 15))
        E, q, H = wall(P(-7.80, y - .6, 7.2), P(-7.80, y + .6, 7.2), P(-7.25, y + .6, 9.15), P(-7.25, y - .6, 9.15), (-1, 0, .2)); vents(k, E, -.40, .40, .22, H - .25, n=5, h=.14)


main("military-lab-3-front-hand", FO + "vorn", build)
turned(FO + "vorn", "vorn", "vorn0", 0, (0, .04, 0)); turned(FO + "vorn", "heck", "heck0", 0, (0, .16, 0))
