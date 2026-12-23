"""Military Factory 1, the roof of the hall (node fam1e, a texture of its own): the terrace, the pyramid with its intake, ridges and dark cap."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *
A0, A1, B0, B1 = (14.40, 5.785, 0), (13.04, 5.075, 4.06), (6.76, 8.555, 0), (6.15, 7.82, 4.06); C, T = (0, 0, 0), V((0, 0, 9.55)); P1, P2 = (11.16, 4.465, 4.06), (5.46, 6.92, 4.06)


def m(p, s): return V((p[0], p[1] * s, p[2]))


def build(k):
    k.group("dach", mirror=True)
    for s in (1, -1): face(k, [m(A1, s), m(B1, s), m(P2, s), m(P1, s)], (0, 0, 1)); face(k, [m(P1, s), m(P2, s), T], (.2, s * .5, .8)); k.fine = .3; face(k, [(0, 0, 4.06), m(P2, s), T], (-1, s * .8, 0)); k.fine = 1.
    face(k, [(13.04, -5.075, 4.06), (13.04, 5.075, 4.06), (11.16, 4.465, 4.06), (11.16, -4.465, 4.06)], (0, 0, 1)); face(k, [m(P1, -1), P1, T], (1, 0, 1))
    # ---- the edge of the terrace and the terrace itself
    for s in (1, -1):
        edge_beam(k, m(A1, s) + V((0, 0, .02)), m(B1, s) + V((0, 0, .02)), .17, "gun", out=(0, 0, 1)); Tm = lambda q, w_=1.: Frame((0, 0, 4.06), (1, 0, 0), (0, 1, 0), (0, 0, 1))
        armour(k, Tm(0), [(12.72, s * 4.85), (6.35, s * 7.42), (5.75, s * 6.86), (11.2, s * 4.52)], h=.12, gap=.05)
    edge_beam(k, (13.04, -5.075, 4.08), (13.04, 5.075, 4.08), .17, "gun"); armour(k, Frame((0, 0, 4.06), (1, 0, 0), (0, 1, 0), (0, 0, 1)), [(12.82, -4.75), (12.82, 4.75), (11.2, 4.4), (11.2, -4.4)], h=.12, gap=.05, bolts=.075)
    # ---- the pyramid: front face with a great calm plate, sides with two, a cap of dark metal
    F, h0, h1, H = wall_frame(m(P1, -1), P1, T + V((0, .01, 0)), T + V((0, -.01, 0)), (1, 0, 1)); cap = H * .73; W_ = lambda b: h0 * (1 - b / H); low = 3.05
    armour(k, F, [(-1.72, .12), (1.72, .12), (1.72, low), (-1.72, low)], h=.16, mat="black"); vents(k, F, -1.30, 1.30, .55, low - .42, n=5, h=.36)
    for s in (1, -1): armour(k, F, [(s * 1.72, .12), (s * W_(.12), .12), (s * W_(low), low), (s * 1.72, low)], h=.17, bolts=.08)
    armour(k, F, [(-W_(low), low), (W_(low), low), (W_(6.1), 6.1), (-W_(6.1), 6.1)], h=.17, bolts=.08); armour(k, F, [(-W_(6.1), 6.1), (W_(6.1), 6.1), (W_(cap), cap), (-W_(cap), cap)], h=.17)
    for s in (1, -1):
        F, q, H = wall(m(P1, s), m(P2, s), T + V((-.01, 0, 0)), T + V((.01, 0, 0)), (.2, s * .5, .8)); hb = H * .73
        courses(k, F, q, [[], []], [.1, 4.1, hb], h=.17, bolts=.08); ridge(k, m(P1, s), T, .73, (.6, s * .35, .6))
        ridge(k, m(P2, s), T, .73, (-.3, s * .6, .6))
    # the cap: a small steep pyramid of slats that stands on the plates
    base = [m(P1, 1).lerp(T, .73), m(P1, -1).lerp(T, .73), m(P2, -1).lerp(T, .73), V((.0, 0, 8.07)), m(P2, 1).lerp(T, .73)]; mid_ = V((1.7, 0, 8.07)); grow = lambda P, f, z: [mid_ + (p - mid_) * f + V((0, 0, z)) for p in P]
    top = [V((.62, .24, 9.79)), V((.62, -.24, 9.79)), V((.16, -.26, 9.79)), V((-.02, 0, 9.79)), V((.16, .26, 9.79))]
    k.loft([grow(base, 1.13, .02), grow(base, 1.13, .30), grow(base, 1.0, .42)], "gun", cap0=False, cap1=False, wh=.05); lo = grow(base, .97, .36); k.loft([lo, top], "black", cap0=False, wh=.05)
    for i in (0, 1, 4):
        j = (i + 1) % 5; F, q, H = wall(lo[i], lo[j], top[j], top[i], (lo[i] + lo[j]) / 2 - mid_ + V((0, 0, .8))); q = shrink(q, .14)
        for n in range(4): k.plate(F, cut(q, 1, H * (.10 + .20 * n), H * (.215 + .20 * n)), .13, "steel" if n < 3 else "gun", wh=.025, h0=0)



def ridge(k, a, b, share, out, r=.15):
    """a beam along a ridge of the pyramid, up to the cap"""
    a = V(a); edge_beam(k, a.lerp(b, .01) + V(out) * .05, a.lerp(b, share) + V(out) * .05, r, "gun", out=out, cap0=False, cap1=False)


main("military-factory-1-roof-hand", "bau-military-factory/dach", build)
