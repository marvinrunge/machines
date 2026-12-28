"""Beacon 1: the pyramid (node Hip) and its turning crown (node Turner, its own space, z from 12.57): hub, four arms with boxes, eight blades (one blade, seven twins)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_rest import *
Q = math.sqrt(2); w = lambda z: 1.92 * (16.56 - z) / 13.8      # half width of the upper pyramid


def build(k):
    k.group("hip")
    # the foot: one heavy block with a plate on each side
    S = trunk(k, 4, 2.24 * Q, 0, 1.94 * Q, 2.3, 45); edges(k, 4, 2.24 * Q, .02, 1.94 * Q, 2.24, .13, "gun", 45)
    for F, q, H in S: courses(k, F, q, [[], []], [.02, .52, H - .02], h=.13, mat=["gun", "red"], gap=.045, bolts=.075, bolt_in=.26)
    k.loft([ring(4, 1.94 * Q, 2.22, 45), ring(4, 1.94 * Q + .10, 2.30, 45), ring(4, 1.5 * Q, 2.36, 45)], "gun", cap0=False, cap1=False, wh=.04)
    k.loft([ring(4, 1.49 * Q, 2.25, 45), ring(4, 1.44 * Q, 2.80, 45)], "black", cap0=False, cap1=False, wh=.02)
    for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        F = Frame((x * 1.46, y * 1.46, 2.55), (-y, x, 0), (0, 0, 1), (x, y, 0)); [k.rect(F, a - .16, a + .16, -.20, .22, .20, "steel", wh=.03) for a in (-.75, .75)]
    # the pyramid: three courses of armour, a green band, a dark collar under the hub, a red spike through it
    z0, z1 = 2.76, 12.35; S = trunk(k, 4, w(z0) * Q, z0, w(z1) * Q, z1, 45); edges(k, 4, w(z0) * Q, z0 + .02, w(11.65) * Q, 11.65, .07, "gun", 45); c = S[0][2] / (z1 - z0); b = lambda z: (z - z0) * c
    k.loft([ring(4, 1.44 * Q, 2.74, 45), ring(4, (w(z0) + .10) * Q, 2.74, 45), ring(4, (w(2.98) + .10) * Q, 2.98, 45), ring(4, (w(2.98) - .1) * Q, 2.99, 45)], "steel", cap0=False, cap1=False, wh=.04)
    for i, (F, q, H) in enumerate(S):
        for lo, hi, cuts, mat, h in ((3.0, 6.05, [(-.55,), (.45,), (.6,), (-.4,)][i], "red", .11), (6.13, 7.32, (), "extra", .17), (7.40, 9.55, [(), (.1,), (), (-.1,)][i], "red", .11), (9.55, 11.62, (), "red", .11)):
            courses(k, F, q, [cuts], [b(lo), b(hi)], h=h, mat=mat, gap=.035, bolts=.065, bolt_in=.22)
        if i in (1, 3): a = (0, -.5, 0, .5)[i]; vents(k, Frame(F(0, 0, .10), F.u, F.v, F.n), a - .34, a + .34, b(4.25), b(5.15), n=4, h=.12, low=False)
        bolt(k, F, 0, b(11.9), .065, .10)
    k.loft([ring(4, (w(11.62) + .10) * Q, 11.62, 45), ring(4, (w(12.2) + .10) * Q, 12.2, 45), ring(4, (w(12.45) - .05) * Q, 12.45, 45)], "gun", cap0=False, wh=.05)
    k.loft([ring(4, w(12.3) * Q, 12.3, 45), ring(4, w(13.55) * Q, 13.55, 45)], "black", cap0=False, wh=.02)
    k.loft([ring(4, (w(13.45) + .05) * Q, 13.45, 45), ring(4, (w(13.6) + .06) * Q, 13.62, 45), ring(4, .02, 16.62, 45)], "red", cap0=False, wh=.03)
    # ------------------------------------------------ the crown
    k.group("nabe"); k.g["boden"] = -99; R = lambda r, z: ring(8, r, z, 22.5)
    k.loft([R(.62, -.04), R(.86, -.04), R(.96, .10), R(.96, .60), R(.86, .76), R(.56, .76)], "gun", cap0=False, cap1=False, wh=.05)
    for a in (45, 135, 225, 315): x, y = math.cos(math.radians(a)), math.sin(math.radians(a)); k.tube((x * .80, y * .80, .37), (x * 1.06, y * 1.06, .37), .17, "steel", n=8, cap0=False, wh=.03)
    k.group("arm", mirror=True); k.g["boden"] = -99
    k.tube((.80, 0, .37), (1.18, 0, .37), .30, "gun", n=8, cap0=False, wh=.04); k.tube((1.1, 0, .37), (3.25, 0, .37), .165, "black", n=8, cap0=False, cap1=False, wh=0); k.tube((2.80, 0, .37), (3.22, 0, .37), .27, "steel", n=8, cap1=False, wh=.03)
    for s in (1, -1): pipe(k, [(.78, s * .30, .55), (1.5, s * .34, .16), (2.4, s * .36, .10), (3.22, s * .52, .30)], .07, "rubber", n=5, bend=.5, seg=2, cap=(False, False), wh=0)
    prof = lambda c: ((3.18, -1.1 + c), (3.60 - c, -1.1 + c), (3.70 - c, -1.0 + c), (3.70 - c, 1.0 - c), (3.60 - c, 1.1 - c), (3.18, 1.1 - c))
    k.loft([[V((x, y, z)) for x, y in prof(c)] for z, c in ((-.46, .10), (-.36, 0), (1.18, 0), (1.28, .10))], "extra", wh=.03)
    F = Frame((3.70, 0, .41), (0, 1, 0), (0, 0, 1), (1, 0, 0)); [bolt(k, F, a, e, .06, 0) for a in (-.82, .82) for e in (-.62, .62)]; lamp_strip(k, F, -.42, .42, -.09, .09, h=.07, low=False, w=.10)
    for s in (1, -1): k.rect(Frame((3.42, 0, .41 + s * .87), (1, 0, 0), (0, 1, 0), (0, 0, s)), -.15, .15, -.46, .46, .32, "gun", h0=-.1, wh=.03)
    k.rect(Frame((3.18, 0, .41), (0, 1, 0), (0, 0, 1), (-1, 0, 0)), -.8, .8, -.6, .6, .06, "gun", low=False, wh=.02)
    k.group("klinge", mirror=True); out = lambda z: 3.67 - (z - 1.62) * .1419 if z < 4.65 else 3.24 - (z - 4.65) * .335; inn = lambda z: 3.27 - (z - 1.62) * .089 if z < 4.65 else 3.0 - (z - 4.65) * .266
    P = lambda y, z: ((out(z), y, z), (inn(z), y, z)); blade(k, [P(-1.09, 1.62), P(-.82, 4.65), P(0, 7.58), P(.82, 4.65), P(1.09, 1.62)], [P(-.74, 1.98), P(-.52, 4.65), P(0, 6.55), P(.52, 4.65), P(.74, 1.98)], core="rubber")
    for s in (1, -1): bolt(k, Frame((out(1.8), 0, 1.8), (0, 1, 0), (-.14, 0, 1), (1, 0, .14)), s * .8, 0, .055, 0)


main("beacon-1-tower-hand", "bau-beacon-1/turm", build)
FLIP = lambda R: tuple(tuple(v * (-1 if i == 2 else 1) for i, v in enumerate(r)) for r in R)
for a in (0, 90, 180, 270):
    if a: twin("bau-beacon-1/turm", "arm", str(a), rot(a)); twin("bau-beacon-1/turm", "klinge", str(a), rot(a))
    twin("bau-beacon-1/turm", "klinge", f"u{a}", FLIP(rot(a)), mid=(0, 0, .46))
# Beacon 3's tail fin: the same blade made upright, its width along x
z = np.load(W + "bau-beacon-1/turm/bau/klinge.npz"); p, n = z["p"].copy(), z["n"]; mitte = np.interp(p[:, 2], [1.62, 4.65, 7.58], [3.47, 3.12, 2.27]); p[:, 0] -= mitte; T = np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1.]])      # the blade made upright, then turned: its width along x
np.savez(W + "bau-beacon-1/turm/bau/klinge@heck.npz", p=p @ T.T + [-5.06, 0, -.70], n=n @ T.T, uv=z["uv"])
