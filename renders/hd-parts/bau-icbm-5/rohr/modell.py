"""ICBM silo 5, the launch barrel (node Barrel) and the leaves of its mouth (Flap09, Flap10). Drawn lying along +x and mirrored; the twin "rohr@y" lies along the node's +y."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_rest import *
L, Y, HI = 11.97, 1.87, 1.87


def build(k):
    k.group("rohr", mirror=True); k.g["boden"] = -99; prof = [(-L, .5), (-10.3, -HI), (L, -HI), (L, HI), (-L, HI)]; k.loft([[V((x, y, z)) for x, z in prof] for y in (-Y, Y)], "black", hide=(2,), wh=.02)
    S = Frame((0, Y, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)); T = Frame((0, 0, HI), (1, 0, 0), (0, 1, 0), (0, 0, 1)); U = Frame((0, 0, -HI), (1, 0, 0), (0, 1, 0), (0, 0, -1)); joints = [-L, -9.7, -7.7, -5.7, -1.6, 2.6, 6.2, 8.2, 10.2, L]; lean = lambda x: 0 if abs(x) > 11 else .42 if x > 0 else -.42
    for i, (a, b) in enumerate(zip(joints, joints[1:])):
        grey = i < 3 or i > 5; h, mat = (.15, "extra") if grey else (.10, "red"); la, lb = lean(a), lean(b); q = [(a - la, -HI), (b - lb, -HI), (b + lb, HI), (a + la, HI)]
        if i == 0: q = [(-L, .5), (-10.3, -HI), (b - lb, -HI), (b + lb, HI), (-L, HI)]
        armour(k, S, q, h=h, mat=mat, bolts=.075, bolt_in=.32); armour(k, T, [(a + la, -Y), (b + lb, -Y), (b + lb, Y), (a + la, Y)], h=h, mat=mat, bolts=.075, bolt_in=.32)
        a_, b_ = max(a - la, -10.3), b - lb; armour(k, U, [(a_, -Y), (b_, -Y), (b_, Y), (a_, Y)], h=h * .8, mat=mat)
    F, q, H = wall((-10.3, -Y, -HI), (-10.3, Y, -HI), (-L, Y, .5), (-L, -Y, .5), (-1, 0, -.6)); armour(k, F, q, h=.10, mat="extra"); F = Frame((-L, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); armour(k, F, [(-Y, .5), (Y, .5), (Y, HI), (-Y, HI)], h=.10, mat="gun"); vents(k, Frame(F(0, 0, .08), F.u, F.v, F.n), -1.1, 1.1, .82, 1.6, n=3, h=.10, low=False)
    G = Frame(S(0, 0, .10), S.u, S.v, S.n); lamp_strip(k, G, 3.6, 5.0, -.13, .13, h=.08, low=False); vents(k, G, -4.9, -2.9, -.75, .75, n=5, h=.12, low=False)
    k.tube((0, Y - .1, 0), (0, 2.62, 0), .78, "steel", n=12, cap0=False, wh=.04); k.tube((0, Y, 0), (0, Y + .30, 0), 1.25, "gun", n=12, cap0=False, wh=.05)
    pipe(k, [(-8.6, 2.12, -1.42), (9.4, 2.12, -1.42)], .13, "gun", n=6, rings=[(0, t) for t in (.03, .27, .6, .97)], cap=(True, True), wh=0)
    # the mouth: a thick frame, a funnel, the dark tube
    sq = lambda r, x: [V((x, r, r)), V((x, -r, r)), V((x, -r, -r)), V((x, r, -r))]; rd = lambda r, x: [V((x, r * math.cos(math.tau * i / 16), r * math.sin(math.tau * i / 16))) for i in range(16)]
    k.loft([sq(2.03, 11.55), sq(2.03, L - .10), sq(1.95, L - .02), sq(1.66, L - .02), sq(1.52, 11.0)], "gun", cap0=False, cap1=False, wh=.04); face(k, sq(1.54, 11.02), (1, 0, 0), "yellow")
    k.loft([rd(1.42, 11.0), rd(1.42, 11.18), rd(1.2, 11.18), rd(1.2, 11.0)], "steel", cap0=False, cap1=False, wh=.03); k.tube((11.0, 0, 0), (11.06, 0, 0), 1.2, "hole", n=16, cap0=False, wh=0)
    # a leaf of the mouth: hinge along z at y = 0, x its thickness
    k.group("tor"); k.g["boden"] = -99; k.loft([[V((x, y, z)) for y, z in ((.02, -1.9), (1.94, -1.9), (1.94, 1.9), (.02, 1.9))] for x in (-.05, .05)], "gun", wh=.02)
    for s in (1, -1): F = Frame((s * .05, 0, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0)); armour(k, F, [(.02, -1.9), (1.94, -1.9), (1.94, 1.9), (.02, 1.9)], h=.06, mat="extra", gap=.09, bolts=.07, bolt_in=.25, low=False)
    k.tube((0, 0, -1.9), (0, 0, 1.9), .12, "steel", n=6, wh=.02)


main("icbm-5-barrel-hand", "bau-icbm-5/rohr", build); twin("bau-icbm-5/rohr", "rohr", "y", ((0, 1, 0), (1, 0, 0), (0, 0, 1)))
