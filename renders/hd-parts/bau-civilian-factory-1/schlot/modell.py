"""Civilian Factory 1, the chimneys: the great one beside the hall (node Chim1) and the twins on the roof (node Chim2, two wall modules set eight times)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-1/schlot"; ZT = 25.09; W0, W1 = 6.57, 2.12      # the great one's head; half its length along the hall at the ground and at the head
ZS = [0, 2.65, 5.30, 7.96, 10.55, 13.05, 15.45, 17.80, 20.15, 22.45, ZT - .30]


def build(k):
    # ---- the great one: x outwards (the building's y), y along the hall
    k.group("aussen", mirror=True); P = lambda x, y, z: V((x, y, z)); wy = lambda z: W0 + (W1 - W0) * z / ZT; xo = lambda z: 18.46 - 2.77 * z / ZT; xi = lambda z: 27.48 - xo(z)
    F, h0, h1, H = wall_frame(P(18.46, -W0, 0), P(18.46, W0, 0), P(15.69, W1, ZT), P(15.69, -W1, ZT), (1, 0, .1)); leib(k, [P(18.46, -W0, 0), P(18.46, W0, 0), P(15.69, W1, ZT), P(15.69, -W1, ZT)], (1, 0, .1)); f = H / ZT; seite(k, F, *lines((-h0, 0), (-h1, H), (h0, 0), (h1, H)), [z * f for z in ZS], "B", red=(1, 7))
    z0 = 7.96      # the wall towards the roof is the outer one once more, turned round (group gross, node side)
    k.group("gross", mirror=True); v = V((0, W1 - W0, ZT)).normalized(); F = Frame((14, W0, 0), (1, 0, 0), v, (0, 1, .1)); f = 1 / v.z; low = lambda b: 13.62 - 2.42 * b / f / 7.96 - 14; lb = ZS[3] * f; L = lambda b: low(b) if b < lb - .01 else xi(b / f) - 14; R = lambda b: xo(b / f) - 14
    leib(k, [P(13.62, W0, 0), P(18.46, W0, 0), P(xo(z0), wy(z0), z0), P(11.20, wy(z0), z0)], (0, 1, .1)); leib(k, [P(xi(z0), wy(z0), z0), P(xo(z0), wy(z0), z0), P(15.69, W1, ZT), P(11.79, W1, ZT)], (0, 1, .1)); seite(k, F, L, R, [z * f for z in ZS], "A", red=(1, 7))
    k.group("mund1", mirror=True); mund(k, 1.95, W1, ZT)
    # ---- the twins: a square chimney from its foot on the roof, side module A for the front and back, B for the flanks
    zt = 23.81; f = (zt - z0); rows = [0, 1.05, 2.85, 4.60, 6.35, 8.10, 9.80, 11.45, 13.05, 14.55, f - .30]
    for g, st in (("schmalA", "A"), ("schmalB", "B")):
        k.group(g, mirror=True); q = [P(2.5, -2.5, z0), P(2.5, 2.5, z0), P(1.425, 1.425, zt), P(1.425, -1.425, zt)]; F, h0, h1, H = wall_frame(*q, (1, 0, .1)); leib(k, q, (1, 0, .1)); seite(k, F, *lines((-h0, 0), (-h1, H), (h0, 0), (h1, H)), [b * H / f for b in rows], st, red=(1, 7), h=(.24, .14))
    k.group("mund2", mirror=True); mund(k, 1.425, 1.425, zt, inside=.29)


main("civilian-factory-1-chimney-hand", D, build)
stellen(D, "gross", "s", 90, (-1.85, 0, 0)); stellen(D, "aussen", "a", 90, (-1.85, 0, 0)); stellen(D, "aussen", "i", -90, (-1.85, 27.48, 0), ab=8.4); stellen(D, "mund1", "s", 90, (-1.85, 13.74, 0))
for i, x in enumerate((-6.24, -1.12)):
    for a, g in ((0, "schmalA"), (180, "schmalA"), (90, "schmalB"), (-90, "schmalB")): stellen(D, g, f"{i}{a}", a, (x, -5.645, 0))
    stellen(D, "mund2", str(i), 0, (x, -5.645, 0))
