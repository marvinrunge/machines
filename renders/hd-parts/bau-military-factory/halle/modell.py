"""Military Factory 1, the lower half of the hall (node fam1e): walls of armour plates, a portal one can look into, guide horns before it, ventilators at the sides, a ribbed spine behind."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *
A0, A1, B0, B1 = (14.40, 5.785, 0), (13.04, 5.075, 4.06), (6.76, 8.555, 0), (6.15, 7.82, 4.06); C, T = (0, 0, 0), V((0, 0, 9.55)); P1, P2 = (11.16, 4.465, 4.06), (5.46, 6.92, 4.06)
HALF, TOP, GX, DEEP = 2.55, 3.15, 14.62, 6.5      # the gate: half width, height, where its face stands, how deep one sees


def m(p, s): return V((p[0], p[1] * s, p[2]))


def build(k):
    k.group("halle", mirror=True); k.stripe = ((.001, 1, 1), .62)
    # ---- the body: walls open behind, the front one with the gate cut out
    fx = lambda z: 14.40 - 1.36 * z / 4.06; w = HALF + .12; zt = TOP + .12
    for s in (1, -1):
        face(k, [m(A0, s), m(B0, s), m(B1, s), m(A1, s)], (.3, s, .2)); face(k, [(fx(0), s * w, 0), m(A0, s), m(A1, s), (fx(4.06), s * w, 4.06)], (1, 0, .3))
        k.fine = .3; face(k, [m(B0, s), C, (0, 0, 4.06), m(P2, s), m(B1, s)], (-1, s * .8, 0)); k.fine = 1.
    face(k, [(fx(zt), -w, zt), (fx(zt), w, zt), (fx(4.06), w, 4.06), (fx(4.06), -w, 4.06)], (1, 0, .3))
    # ---- the gate
    G = Frame((GX, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); c = .62
    door_frame(k, G, HALF, TOP, w=.62, h=.16, depth=1.0, corner=c); k.fine = .45; recess(k, G, HALF, TOP, DEEP, corner=c); k.fine = 1.
    O = [(-HALF - .56, 0), (-HALF - .56, TOP - .02), (-HALF + c - .26, TOP + .56), (HALF - c + .26, TOP + .56), (HALF + .56, TOP - .02), (HALF + .56, 0)]
    for a, b in zip(O, O[1:]): n = V((0, (a[1] - b[1]), (b[0] - a[0]))); n = n if n.dot(V((0, a[0] + b[0], a[1] + b[1] - 2.6))) > 0 else -n; face(k, [(GX - .02, *a), (GX - .02, *b), (12.7, *b), (12.7, *a)], n, "red", t=.2)
    for d in (1.5, 3.0):      # two ribs and a light in the way in
        I = [(HALF, 0), (HALF, TOP - c), (HALF - c, TOP), (-HALF + c, TOP), (-HALF, TOP - c), (-HALF, 0)]; N = [(p[0] * .93, p[1] * (.955 if p[1] else 1)) for p in I]
        for i in range(5): k.loft([[G(*I[i], -d), G(*N[i], -d), G(*N[i], -d - .35), G(*I[i], -d - .35)], [G(*I[i + 1], -d), G(*N[i + 1], -d), G(*N[i + 1], -d - .35), G(*I[i + 1], -d - .35)]], "gun", cap0=False, cap1=False, hide=(3,), wh=.03)
    for s in (1, -1): Q = Frame((GX - 2.35, s * HALF, 1.7), (1, 0, 0), (0, 0, 1), (0, -s, 0)); k.rect(Q, -.32, .32, -.8, .55, .08, "gun", h0=-.02, wh=.02, low=False); k.rect(Q, -.13, .13, -.65, .4, .10, "lamp", h0=.05, wh=.02, low=False)
    # ---- front wall beside and above the gate
    for s in (1, -1):
        F, q, H = wall((fx(0), s * 3.13, 0), m(A0, s), m(A1, s), (fx(4.06), s * 3.13, 4.06), (1, 0, .3)); courses(k, F, q, [[], []], [.62, 2.55, H - .05], h=.17, bolts=.075)
        plinth(k, (fx(0), s * 3.13, 0), m(A0, s), (1, 0, 0), h=.66, t=.26); lamp_strip(k, F, -.62, .30, 3.05, 3.33, h=.27)
    face(k, [(fx(3.7) + .15, -3.1, 3.72), (fx(3.7) + .15, 3.1, 3.72), (fx(4.06) + .12, 3.1, 4.06), (fx(4.06) + .12, -3.1, 4.06)], (1, 0, .3), "red")
    # ---- side walls: an upper course of plates, below it ventilators and pipes
    for s in (1, -1):
        F, q, H = wall(m(B0, s), m(A0, s), m(A1, s), m(B1, s), (.3, s, .2))
        courses(k, F, q, [[-1.15, 1.9], [.2, 2.45]], [.62, 2.35, H - .05], h=.17, bolts=.075); plinth(k, m(B0, s), m(A0, s), (.3, s, 0), h=.66, t=.26, blocks=0)
        for a in (-2.35, -.05, 2.25): porthole(k, F, a, 1.95, .58, h=.26, mat="gun", on=.17)
        z0 = .95; pipe(k, [F(3.55, z0, -.1), F(3.55, z0, .46), F(-3.62, z0, .46), F(-3.62, 3.75, .46), F(-3.62, 3.75, -.2)], .19, "gun", n=10, bend=.42, rings=((1, .22), (1, .5), (1, .78), (2, .45)), cap=(False, False))
    # ---- guide horns before the gate: heavy wedges with a striped nose
    for s in (1, -1):
        y0, y1 = s * 3.25, s * 4.62; yi, yo = y0 + s * .22, y1 - s * .22; Q = lambda x, z, y: V((x, y, z)); prof = [(13.7, 0), (17.62, 0), (17.62, .22), (16.45, 1.06), (13.95, 1.62), (13.7, 1.62)]
        k.loft([[Q(x, z, y0) for x, z in prof], [Q(x, z if z < .3 else z - .0, y1) for x, z in prof]], "gun", wh=.07, hide=(0, 5)); F = Frame(((17.62 + 16.45) / 2, (y0 + y1) / 2, .64), (0, 1, 0), V((-1.17, 0, .84)).normalized(), (1, 0, 1)); k.rect(F, -.52, .52, -.52, .50, .06, "stripe", h0=-.03, wh=.02, low=False)
        F = Frame((15.2, (y0 + y1) / 2, 1.34), (0, 1, 0), V((-2.5, 0, .56)).normalized(), (0, 0, 1)); armour(k, F, [(-.55, -1.05), (.55, -1.05), (.55, 1.05), (-.55, 1.05)], h=.10, gap=0, bolts=.07, bolt_in=.17)
    # ---- the spine behind, between the chimneys: four red shells over a dark core, a box with upright slats at its foot
    prof = [(-.10, 8.75, .86), (-.62, 6.8, .98), (-1.02, 4.75, 1.09), (-1.25, 3.05, 1.18)]
    R = lambda x, z, w_, d=0.: [V((.9, -w_ - d, z)), V((x + .45, -w_ - d, z)), V((x - d, -w_ * .52, z)), V((x - d, w_ * .52, z)), V((x + .45, w_ + d, z)), V((.9, w_ + d, z))]
    k.loft([R(*p) for p in prof], "black", hide=(5, 11, 17), cap0=False, cap1=False, wh=.02)
    for (x0, z0, w0), (x1, z1, w1) in zip(prof, prof[1:]):
        for t0, t1 in ((.04, .46), (.54, .96)): L = lambda a, b, t: a + (b - a) * t; k.loft([R(L(x0, x1, t0), L(z0, z1, t0), L(w0, w1, t0), .13), R(L(x0, x1, t1), L(z0, z1, t1), L(w0, w1, t1), .17)], "red", hide=(5,), wh=.04)
    box = lambda x, z, w_: [V((.9, -w_, z)), V((x, -w_, z)), V((x, w_, z)), V((.9, w_, z))]; k.loft([box(-1.72, 0, 1.62), box(-1.55, 2.75, 1.42), box(-1.25, 3.10, 1.22)], "red", hide=(3, 7), cap0=False, wh=.06)
    F, h0, h1, H = wall_frame((-1.72, -1.62, 0), (-1.72, 1.62, 0), (-1.55, 1.42, 2.75), (-1.55, -1.42, 2.75), (-1, 0, .1)); vents(k, F, -1.0, 1.0, .45, 2.25, n=6, h=.22, upright=True)
    # two sagging hoses a side from the spine to the chimney, over the fin (points worked out in the hall's space, the chimney's node is turned by 37 degrees)
    for s in (1, -1):
        for d, r in ((0., .16), (.42, .12)): pipe(k, [V((x, s * y, z + d)) for x, y, z in ((-.35, .55, 6.2), (-.72 - d * .2, 1.65, 5.45), (-.62 - d * .2, 2.95, 5.60), (.40, 3.98, 6.45))], r, "gun", n=8, bend=.9, seg=3, rings=((0, .55), (2, .55)), cap=(False, False))


main("military-factory-1-hall-hand", "bau-military-factory/halle", build)
