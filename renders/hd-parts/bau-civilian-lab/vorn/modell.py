"""Civilian Lab 1, the front block (node lac1e): entrance, red armour over the front half, a dark band of machinery behind it, the screen on the roof.
The green field under the screen's grating stays the original's part (scrn1), the game scrolls it while the lab works. The doors (l_d, r_d) are the piece "tuer"."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *
XF, XB, Y, Z, BAND = 9.12, -2.45, 7.0, 6.27, 2.75      # front, back, half width, height, where the red begins
HALF, TOP, C = 3.43, 4.60, .42


def build(k):
    k.group("vorn", mirror=True); k.stripe = ((.001, 1, 1), .74)
    zb = lambda z: .34 - .71 * z / 3.59 if z < 3.59 else -.37 - 2.03 * (z - 3.59) / 3.04      # where the rear block's front lies
    for s in (1, -1):
        face(k, [(XF, s * (HALF + .3), 0), (XF, s * Y, 0), (XF, s * Y, Z), (XF, s * (HALF + .3), Z)], (1, 0, 0)); face(k, [(XF, s * Y, 0), (zb(0) - .4, s * Y, 0), (XB, s * Y, Z), (XF, s * Y, Z)], (0, s, 0))
        k.fine = .15; face(k, [(6.42, s * (HALF - .02), 0), (6.42, s * 6.97, 0), (6.42, s * 6.97, TOP), (6.42, s * (HALF - .02), TOP)], (1, 0, 0), "hole"); face(k, [(6.42, s * 6.97, 0), (7.42, s * 6.97, 0), (7.42, s * 6.97, TOP), (6.42, s * 6.97, TOP)], (0, -s, 0), "hole", t=.02); k.fine = 1.      # the pocket the door slides into, dark, or one looks through the wall
        for x0, x1 in ((XF, 7.36), (6.48, 5.80)): k.fine = .8; face(k, [(x0, s * HALF, 0), (x1, s * HALF, 0), (x1, s * HALF, TOP - C), (x0, s * HALF, TOP - C)], (0, -s, 0), "gun"); k.fine = 1.
        k.fine = .6; face(k, [(XF, s * HALF, TOP - C), (5.8, s * HALF, TOP - C), (5.8, s * (HALF - C), TOP), (XF, s * (HALF - C), TOP)], (0, -s, -1), "gun"); k.fine = 1.
        Q = Frame((8.25, s * HALF, 0), (1, 0, 0), (0, 0, 1), (0, -s, 0)); k.rect(Q, -.55, .55, .5, 3.7, .10, "red", cut=.14, wh=.03); k.rect(Q, -.16, .16, 1.3, 2.9, .16, "gun", h0=.05, wh=.02, low=False); k.rect(Q, -.07, .07, 1.42, 2.78, .18, "lamp", h0=.1, wh=.015, low=False)
    face(k, [(XF, -HALF - .3, TOP + .3), (XF, HALF + .3, TOP + .3), (XF, HALF + .3, Z), (XF, -HALF - .3, Z)], (1, 0, 0)); face(k, [(XB, -Y, Z), (XF, -Y, Z), (XF, Y, Z), (XB, Y, Z)], (0, 0, 1))
    k.fine = .5; face(k, [(XF, -HALF + C, TOP), (XF, HALF - C, TOP), (5.8, HALF - C, TOP), (5.8, -HALF + C, TOP)], (0, 0, -1), "gun"); k.fine = .25; face(k, [(5.8, -HALF, 0), (5.8, HALF, 0), (5.8, HALF, TOP), (5.8, -HALF, TOP)], (1, 0, 0), "hole"); k.fine = 1.
    # ---- the front: portal, piers with plates and slats, a lintel plate
    G = Frame((XF, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); door_frame(k, G, HALF, TOP, w=.60, h=.42, depth=.3, corner=C)
    armour(k, G, [(-4.0, TOP + .62), (4.0, TOP + .62), (4.0, Z - .12), (-4.0, Z - .12)], h=.20, bolts=.08, bolt_in=.28)
    for s in (1, -1):
        a = lambda x: s * x; q = [(a(4.04), 0), (a(Y), 0), (a(Y), Z - .12), (a(4.04), Z - .12)]; courses(k, G, q, [[]], [3.05, Z - .12], h=.20, bolts=.08)
        armour(k, G, [(a(4.04), .72), (a(4.5), .72), (a(4.5), 3.05), (a(4.04), 3.05)], h=.20); armour(k, G, [(a(6.32), .72), (a(Y), .72), (a(Y), 3.05), (a(6.32), 3.05)], h=.20); b0, b1 = sorted((a(4.68), a(6.14))); vents(k, G, b0, b1, .92, 2.86, n=5, h=.30)
        plinth(k, (XF, s * 4.0, 0), (XF, s * Y, 0), (1, 0, 0), h=.74, t=.28)
        for z in (5.62, 5.14, 4.66): F = Frame((XF + .20, s * 6.42, z), (0, 1, 0), (0, 0, 1), (1, 0, 0)); ring = lambda r, h: [F(math.cos(math.pi * i / 8) * r, math.sin(math.pi * i / 8) * r, h) for i in range(16)]; k.loft([ring(.23, -.05), ring(.23, .05), ring(.17, .08)], "gun", cap0=False, wh=.012, low=False); k.loft([ring(.145, 0), ring(.145, .09), ring(.11, .115)], "lamp", cap0=False, wh=.012, low=False)
    # ---- the sides: red plates in front, the dark band with its pipes behind
    for s in (1, -1):
        F = Frame((0, s * Y, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); courses(k, F, [(BAND, 0), (XF, 0), (XF, Z - .12), (BAND, Z - .12)], [[6.75], [5.0]], [.72, 3.55, Z - .12], h=.20, bolts=.08); plinth(k, (BAND + .1, s * Y, 0), (XF, s * Y, 0), (0, s, 0), h=.74, t=.28)
        q = [(zb(0) + .1, 0), (BAND - .1, 0), (BAND - .1, Z - .12), (zb(Z) + .3, Z - .12), (zb(3.59) + .15, 3.59)]; armour(k, F, cut(q, 1, .1, 1.72), h=.13, mat="gun", gap=.04); armour(k, F, cut(q, 1, 1.72, 4.05), h=.09, mat="black", gap=.04); armour(k, F, cut(q, 1, 4.05, Z - .12), h=.13, mat="gun", gap=.04, bolts=.07, bolt_in=.26)
        vents(k, F, .62, 1.62, 1.98, 3.80, n=6, h=.26); lamp_strip(k, F, .10, 1.55, 4.70, 5.02, h=.24)
        pipe(k, [(2.28, s * (Y + .34), 0), (2.28, s * (Y + .34), Z + .36), (2.28, s * 5.55, Z + .36), (2.28, s * 5.55, Z - .1)], .20, "gun", n=10, bend=.55, rings=((0, .12), (0, .48), (0, .82), (1, .6)), cap=(False, False)); bracket(k, (2.28, s * (Y + .34), 1.9), (0, -s, 0), (0, 0, 1), r=.20)
    # ---- the roof
    R = Frame((0, 0, Z), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for s in (1, -1):
        q = lambda x0, x1, y0, y1: [(x0, s * y0), (x1, s * y0), (x1, s * y1), (x0, s * y1)]
        armour(k, R, q(BAND, 7.12, 4.02, Y - .12), h=.14, bolts=.08); armour(k, R, q(7.12, XF - .12, 0 if s > 0 else 0, Y - .12), h=.14, bolts=.08)
        armour(k, R, q(-1.9, .82, 0, 3.0), h=.08, mat="black", gap=.04); armour(k, R, q(-1.9, BAND - .06, 4.02, Y - .12), h=.10, mat="black", gap=.04, bolts=.07); armour(k, R, q(-1.9, .82, 3.0, 4.02), h=.14, mat="gun", gap=.04)
        # a box of switchgear with a lit field, slats beside it
        k.loft([[R(x, s * y, z) for x, y in ((-.95 + d, 4.62 + d), (1.35 - d, 4.62 + d), (1.35 - d, 6.35 - d), (-.95 + d, 6.35 - d))] for z, d in ((0, 0), (.34, 0), (.48, .14))], "gun", cap0=False, wh=.04); U = Frame((.2, s * 5.48, Z + .48), (1, 0, 0), (0, 1, 0), (0, 0, 1)); lamp_strip(k, U, -.82, -.18, -.42, .42, h=.06, low=False, frame="black"); vents(k, U, .18, .86, -.50, .50, n=5, h=.10, low=False)
        edge_beam(k, (BAND, s * (Y - .02), Z + .02), (XF + .02, s * (Y - .02), Z + .02), .19, "gun", out=(0, 0, 1)); edge_beam(k, (-2.2, s * (Y - .02), Z), (BAND - .1, s * (Y - .02), Z), .14, "gun")
    edge_beam(k, (XF + .0, -Y - .02, Z + .02), (XF + .0, Y + .02, Z + .02), .19, "gun")
    # ---- the screen: a heavy red bezel, in it a grating over the green field
    x0, x1, yw = .90, 6.99, 3.90; r = lambda d, z: [V((x0 + d, -yw + d * 1.15, z)), V((x1 - d, -yw + d * 1.15, z)), V((x1 - d, yw - d * 1.15, z)), V((x0 + d, yw - d * 1.15, z))]
    k.loft([r(-.02, Z), r(-.02, Z + .16), r(.56, Z + .72), r(.72, Z + .74), r(.78, Z + .70), r(.78, Z + .46)], "red", cap0=False, cap1=False, wh=.04); S = Frame((0, 0, Z + .46), (1, 0, 0), (0, 1, 0), (0, 0, 1)); a0, a1, b1 = x0 + .74, x1 - .74, yw - .86; n = 8; p = (a1 - a0) / n
    for i in range(1, n): k.rect(S, a0 + p * i - .062, a0 + p * i + .062, -b1, b1, .13, "black", h0=.045, wh=.018)
    cuts = [(.35, 1.3, 2.2), (.8, 1.55), (.0, .95, 2.45), (.55, 1.9), (1.25, 1.75, 2.6), (.4, 1.05, 2.1), (.0, 1.5, 2.3), (.7, 1.95)]
    for i, l in enumerate(cuts):
        for y in l:
            for s in (1, -1):
                if y or s > 0: k.rect(S, a0 + p * i + .05, a0 + p * (i + 1) - .05, s * y - .062, s * y + .062, .12, "black", h0=.045, wh=.018)
    for s in (1, -1):
        for x in (1.35, 3.95, 6.55): F = Frame((x, s * (yw - .33), Z + .455), (1, 0, 0), (0, -s * .667, .56), (0, s, 1)); bolt(k, F, 0, 0, .085, .0)


main("civilian-lab-1-front-hand", "bau-civilian-lab/vorn", build)
