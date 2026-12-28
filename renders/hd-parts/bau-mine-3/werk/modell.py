"""Mine 3, what moves (nodes mn_arm, mn_piston, each built with its length along x and turned into the node afterwards) and the middle works with their pipes (node mn3e)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_bergbau import *
NX = lambda z: 12.32 - 1.76 * (-3.13 - z) / 3.46 if z < -3.13 else 12.32 if z < 2.67 else 12.32 - 1.85 * (z - 2.67) / 3.53      # the head's front edge


def build(k):
    k.group("arm", mirror=True); H = 1.36; Z0, Z1 = -1.16, .93      # x along the beam, y across: at most 1.50, or it scrapes along the frame
    k.fine = .35; k.loft([[P3(x, y, z) for y, z in ((-H, Z0), (H, Z0), (H, Z1), (-H, Z1))] for x in (-12.36, 9.4)], "black", cap1=False, wh=.03); k.fine = 1.; O, U = Frame((0, 0, Z1), (1, 0, 0), (0, 1, 0), UP), Frame((0, 0, Z0), (1, 0, 0), (0, 1, 0), (0, 0, -1))
    plan = ((-12.40, -8.75, "red"), (-8.75, -5.05, "red"), (-2.05, .6, "red"), (.6, 5.0, "extra"), (5.0, 9.15, "extra"))
    for a, b, m in plan:
        armour(k, O, [(a, -1.30), (b, -1.30), (b, 1.30), (a, 1.30)], h=.11, mat=m, bolts=.075 if not -3 < a < 1 else 0, wh=.04); k.fine = .5; armour(k, U, [(a, -1.30), (b, -1.30), (b, 1.30), (a, 1.30)], h=.11, mat=m); k.fine = 1.
        for s in (1, -1): F = Frame((0, s * H, 0), (1, 0, 0), UP, (0, s, 0)); armour(k, F, [(a, Z0 + .06), (b, Z0 + .06), (b, Z1 - .04), (a, Z1 - .04)], h=.12, mat=m, bolts=.075 if not -3 < a < 1 else 0, wh=.04)
    k.rect(O, -5.0, -2.1, -1.28, 1.28, .11, "gun", h0=-.03, wh=.04)
    for i in range(5): k.rect(O, -4.72 + i * .52, -4.46 + i * .52, -.95, .95, .10, "hole", h0=.03, cut=.08, wh=.01, low=False)
    for s in (1, -1):
        F = Frame((0, s * H, 0), (1, 0, 0), UP, (0, s, 0)); vents(k, F, -4.85, -2.22, Z0 + .24, Z1 - .22, n=4, h=.13, mat="red", lean=.3)
        for z in (Z0, Z1): edge_beam(k, (-12.42, s * (H + .03), z), (9.3, s * (H + .03), z), .09, "gun", out=(0, 0, 1 if z > 0 else -1), cap0=False, cap1=False)
        k.rect(F, 1.9, 4.1, -.62, .28, .135, "gun", h0=.05, cut=.18, wh=.03, low=False)
        for i in range(5): k.rect(F, 2.12 + i * .38, 2.35 + i * .38, -.48, .14, .15, "hole", h0=.05, cut=.05, wh=.01, low=False)
    E = Frame((-12.36, 0, 0), (0, 1, 0), UP, (-1, 0, 0)); armour(k, E, [(-1.30, Z0 + .05), (1.30, Z0 + .05), (1.30, Z1 - .05), (-1.30, Z1 - .05)], h=.12, mat="gun", bolts=.08)
    # ---- the horse head: the first mine's, grown to full width
    lo = [-6.45, -3.13, 2.67, 6.05]; k.fine = .35; k.loft([[P3(x, y, z) for x, y in ((9.30, -1.40), (NX(z) - .12, -1.40), (NX(z) - .12, 1.40), (9.30, 1.40))] for z in lo], "black", wh=.02); k.fine = 1.
    for a, b in ((-6.59, -3.20), (-3.08, -.10), (.02, 2.62), (2.74, 6.20)):
        k.loft([[P3(x, y, z) for x, y in ((9.21, -1.50), (NX(z) - .42, -1.50), (NX(z) - .42, 1.50), (9.21, 1.50))] for z in (a, b)], "extra", wh=.06)
        for s in (1, -1):
            for z in (a + .42, b - .42):
                for x in (9.62, NX(z) - .85): bolt(k, Frame((0, s * 1.5, z), (1, 0, 0), UP, (0, s, 0)), x, 0, .08, 0)
    k.loft([[P3(x, y, z) for x, y in ((NX(z) - .48, -1.54), (NX(z) - .06, -1.54), (NX(z), -1.40), (NX(z), 1.40), (NX(z) - .06, 1.54), (NX(z) - .48, 1.54))] for z in (-6.61, -3.13, 2.67, 6.22)], "gun", wh=.06)
    for z in (-5.2, -1.6, 1.3, 4.5): k.rect(Frame((NX(z), 0, z), (0, 1, 0), V((NX(z + .1) - NX(z - .1), 0, .2)).normalized(), (1, 0, .001)), -1.25, 1.25, -.16, .16, .05, "steel", h0=-.03, wh=.03, low=False)
    for s in (1, -1):      # cables along the rear half, short of the frame
        for z, d in ((-.35, 0), (.05, .4)): pipe(k, [P3(-8.35 + d, s * 1.40, z), P3(-8.35 + d, s * 1.68, z), P3(-7.4, s * 1.68, z), P3(-6.6, s * 1.68, z - .35), P3(-5.4, s * 1.68, z - .35), P3(-5.4, s * 1.40, z - .35)], .09, "rubber", n=6, bend=.15, seg=1, cap=(False, False))
    # ---- the pump's rod with the fork the beam lies in
    k.group("kolben", mirror=True); k.tube((0, 0, -4.69), (0, 0, 5.80), .80, "steel", n=20, cap0=False, cap1=False, wh=.03)
    for z in (5.35,): k.tube((0, 0, z), (0, 0, 5.80), 1.02, "gun", n=20, cap1=False, wh=.05)
    k.loft([[P3(x, y, z) for x, y in ((-1.64, -2.13), (1.47, -2.13), (1.47, 2.13), (-1.64, 2.13))] for z in (5.74, 6.42)], "gun", wh=.07)
    for s in (1, -1):
        k.loft([[P3(x, s * y, z) for x, z in ((-1.64, 6.3), (1.47, 6.3), (1.47, 8.45), (1.22, 8.70), (-1.39, 8.70), (-1.64, 8.45))] for y in (1.72, 2.07)], "gun", wh=.07); F = Frame((-.085, s * 2.07, 7.35), (1, 0, 0), UP, (0, s, 0)); armour(k, F, [(-1.36, -1.42), (1.36, -1.42), (1.36, 1.16), (-1.36, 1.16)], h=.10, mat="steel", bolts=.10, bolt_in=.32, gap=.0); nabe(k, Frame(F(0, 0, .10), F.u, F.v, F.n), .52, .16)
        k.tube((-.085, s * 1.45, 7.35 + .75), (-.085, s * 1.75, 7.35 + .75), .4, "steel", n=12, cap0=False, cap1=False)
    # ---- the middle works between the blocks
    k.group("mitte", mirror=True); a, b, zt, ye = -4.07, .58, 3.06, 4.22
    for x, n in ((a, -1), (b, 1)):
        k.fine = .35; face(k, [(x, -ye, 0), (x, ye, 0), (x, ye, zt), (x, -ye, zt)], (n, 0, 0)); k.fine = .85; F = Frame((x, 0, 0), (0, 1, 0), UP, (n, 0, 0)); plinth(k, (x, -ye, 0), (x, ye, 0), (n, 0, 0), h=.45, t=.18); courses(k, F, [(-ye, .45), (ye, .45), (ye, zt - .02), (-ye, zt - .02)], [[-1.45, 1.45], []], [.45, 2.15, zt - .02], h=.12)
        edge_beam(k, (x, -ye, zt), (x, ye, zt), .13, "gun", out=UP, cap0=False, cap1=False)
    F = Frame((a, 0, 0), (0, 1, 0), UP, (-1, 0, 0)); vents(k, F, -1.05, 1.05, .75, 1.85, n=4, h=.22); k.fine = .35; face(k, [(a, -ye, zt), (b, -ye, zt), (b, ye, zt), (a, ye, zt)], UP); k.fine = .85; T = ebene(0, 0, zt)
    for s in (1, -1): armour(k, T, [(a + .1, s * 2.3), (b - .1, s * 2.3), (b - .1, s * 4.15), (a + .1, s * 4.15)], h=.12, bolts=.075)
    vents(k, T, -3.55, .08, -2.0, 2.0, n=10, h=.22, upright=True)
    # ---- the pipes between the tall house and the blocks
    k.group("rohre"); k.fine = .85
    for x, z, r in ((2.15, .62, .42), (2.25, 1.62, .42), (2.15, 2.62, .36)): pipe(k, [P3(x, .45, z), P3(x, 4.25, z)], r, "gun", n=12, rings=((0, .12), (0, .5), (0, .88)), cap=(False, False), ring="steel")
    pipe(k, [P3(4.15, -3.0, 3.15), P3(4.15, -4.85, 3.15), P3(2.45, -4.85, 3.15)], .46, "gun", n=12, bend=.95, seg=3, rings=((0, .28), (1, .62)), cap=(False, False))
    k.loft([[P3(.55, y, z) for y, z in ((-2.7, 0), (.1, 0), (.1, 2.5), (-2.7, 2.5))], [P3(1.55, y, z) for y, z in ((-2.7, 0), (.1, 0), (.1, 2.5), (-2.7, 2.5))]], "black", cap0=False, cap1=False, hide=(0,), wh=.04)


M = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]
haupt("mine-3-beam-hand", "bau-mine-3/werk", build, dreh={"arm": (M, (.03, 0, 0)), "kolben": (M, (-.08, 0, 0))})
