"""Smelter 1, the furnace hall (node interior): a long hall over a channel under gratings, padded foot walls, leaning windows, two machine niches, the light trays over the ceiling's gratings, the gate's end wall. Sheet interior-smelter-1-hand; the furnace, its ribbed walls and the floor of the gate come from the kit.
Origin: x of the furnace's wall, middle of the hall; it runs to x = 17.13 (the gate's wall)."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/innen"]; from zimmer import *
P = lambda x, y, z: V((x, y, z)); L, G, B, W, ZL, ZD, ZT, ZK = 17.13, 3.55, 5.88, 6.86, 2.72, 7.40, 8.75, -1.72      # length; half widths: gratings, floor, widest; heights: ledge, ceiling, over the ceiling's grating, channel
NA, NB = 6.72, 10.83      # the niche


def seite(k):
    k.group("seite", mirror=True); k.g["boden"] = -99; r = lambda a0, a1, b0, b1: [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    # the floor's and the ceiling's side strips
    F = Frame((0, 0, 0), X, Y, UP); flach(k, F, r(-.02, L, G, B)); D = Frame((0, 0, ZD), X, Y, DOWN); flach(k, D, r(-.02, L, G, B)); c = [-.02 + (L + .02) * i / 7 for i in range(8)]
    for e in (F, D): platten(k, e, r(-.02, L, G + .32, B - .06), c, [G + .32, B - .06], [["extra"]], h=.06, bolts=.05); k.rect(e, -.02, L, G, G + .28, .07, "gun", h0=-.02, hide=(1, 3), wh=.03)
    # padded foot wall
    v = V((0, W - B, ZL)).normalized(); S = Frame((0, B, 0), X, v, (0, -1, .3)); h = math.hypot(W - B, ZL); flach(k, S, r(-.02, L, 0, h)); m = 8
    for i in range(m): a, b = L * i / m, L * (i + 1) / m; k.rect(S, a + .10, b - .10, .34, h - .42, .16, "extra", cut=.16, wh=.07) if i % 2 == 0 else k.rect(S, a + .10, b - .10, .34, h - .42, .10, "extra", cut=.16, low=False, wh=.06)
    k.rect(S, -.02, L, h - .32, h + .02, .12, "gun", h0=-.02, hide=(1, 3), wh=.04); k.rect(S, -.02, L, -.0, .24, .08, "gun", h0=-.02, hide=(1, 3), wh=.03)
    # leaning wall with its windows, before and behind the niche
    v = V((0, B - W, ZD - ZL)).normalized(); U = Frame((0, W, ZL), X, v, (0, -1, -.2)); h = math.hypot(W - B, ZD - ZL)
    for a, b in ((-.02, NA), (NB, L)):
        flach(k, U, r(a, b, 0, h), "gun"); n = 2; d = (b - a) / n
        for i in range(n):
            p, q = a + d * i + .32, a + d * (i + 1) - .32; k.rect(U, p - .2, q + .2, .35, h - .35, .08, "gun", cut=.2, low=False, wh=.04); rahmen(k, U, p, q, .55, h - .55, .16, .16, "gun", h0=-.02, tief=.02, wh=.04, low=i == 0); k.rect(U, p, q, .55, h - .55, .10, "rubber", low=False, wh=.03); k.rect(U, p, q, 2.15, 2.42, .13, "gun", low=False, wh=.04); k.rect(U, p, q, 3.55, 3.68, .12, "gun", low=False, wh=.03)
    # the niche: a tank in its rack, three yellow lights
    M = Frame((0, W, 0), X, UP, -Y); flach(k, M, r(NA, NB, ZL, ZD), "gun"); c = (NA + NB) / 2; H = lambda s, e: [(c - s, ZL + .35), (c + s, ZL + .35), (c + s, 6.2 + e - .5), (c + s - .45, 6.75 + e), (c - s + .45, 6.75 + e), (c - s, 6.2 + e - .5)]
    k.plate(M, H(1.55, .35), .10, "black", low=False, wh=.03); k.plate(M, H(1.05, .12), .34, "extra", wh=.16); k.rect(M, c - 1.15, c + 1.15, ZL + .28, ZL + 1.25, .42, "gun", cut=.10, wh=.04); k.rect(M, c - .95, c + .95, ZL + 1.33, ZL + 1.85, .38, "black", low=False, wh=.03, h0=.3)
    for i in (-1, 0, 1): k.rect(M, c + i * .58 - .2, c + i * .58 + .2, ZL + 1.40, ZL + 1.76, .44, "yellow", cut=.10, low=False, wh=.05, h0=.35)
    for i in range(5): k.rect(M, c - .85 + i * .36, c - .65 + i * .36, ZL + .45, ZL + 1.1, .45, "black", low=False, wh=.02, h0=.4)
    for s in (-1, 1): pipe(k, [M(c + s * 1.35, ZL + .1, .16), M(c + s * 1.35, 6.3, .16), M(c + s * .5, 7.2, .16)], .13, "gun", n=5, bend=.5, seg=1, cap=(False, False), rings=((0, .3), (0, .8)))
    for x, o in ((NA, X), (NB, -X)): f = [P(x, W, ZL), P(x, B, ZD), P(x, W, ZD)]; leib(k, f, o, "gun", share=1.); grat(k, [P(x, W - .02, ZL), P(x, B, ZD)], (0, -1, -.2), w=.14, h=.10)
    leib(k, [P(NA, B, ZD), P(NB, B, ZD), P(NB, W, ZD), P(NA, W, ZD)], DOWN, "gun", share=.7)


def mitte(k):
    """the channel, both gratings, the shaft over the ceiling with its light trays"""
    k.group("mitte", mirror=True); k.g["boden"] = -99; r = lambda a0, a1, b0, b1: [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; C = Frame((0, 0, ZK), X, Y, UP); T = Frame((0, 0, ZT), X, Y, DOWN)
    for e, z0, z1 in ((C, ZK, 0), (T, ZD, ZT)):
        flach(k, e, r(-.02, L, -.1, G), "gun", share=.7); w = Frame((0, G, 0), X, UP, -Y); flach(k, w, r(-.02, L, z0, z1), "gun", share=.7); flach(k, Frame((L, 0, 0), Y, UP, -X), r(-.1, G, z0, z1), "gun", share=.6); k.fine = .7
        for i in range(6): a = .3 + i * 2.8; k.rect(e, a, a + 2.5, -3.2, 3.2, .06, "gun", cut=.2, low=False, wh=.04); k.rect(w, a, a + 2.5, z0 + .15, z1 - .15, .05, "gun", cut=.1, low=False, wh=.03)
        k.fine = 1.
    for a in (3.2, 8.6, 14.0):      # pipework rings on the channel's floor
        for q in (2.3, 1.5): R = lambda f, z: [C(a + f * math.cos(math.tau * i / 28), f * math.sin(math.tau * i / 28), z) for i in range(28)]; k.loft([R(q, .0), R(q - .05, .22), R(q - .35, .22), R(q - .40, .0)], "steel" if q > 2 else "gun", cap0=False, cap1=False, low=False, wh=.03)
    leib(k, [P(0, -.1, ZD), P(0, G, ZD), P(0, G, ZT), P(0, -.1, ZT)], X, "gun", share=.6); leib(k, [P(0, -.1, ZK), P(0, G, ZK), P(0, G, 0), P(0, -.1, 0)], X, "gun", share=.6)
    # gratings: a cross plate at both ends and in the middle, bars between
    for z, n in ((0, UP), (ZD, DOWN)):
        E = Frame((0, 0, z), X, Y, n); q = [(-.02, .75), (8.05, 9.15), (16.40, L + .02)]
        for a, b in q: k.rect(E, a, b, -G, G, .0, "gun", h0=-.16, hide=(0, 2), wh=.04); k.rect(E, a + .1, b - .1, -G + .3, G - .3, .03, "gun", low=False, wh=.03)
        for (_, a), (b, _) in zip(q, q[1:]):
            for i in range(4):
                y = (i + .5) * G * 2 / 7 if i < 3 else G - .01; y = i * G * 2 / 7.4; w = .31 if i < 3 else .31
                if i == 0: k.rect(E, a - .02, b + .02, -w, w, .0, "gun", h0=-.16, hide=(1, 3), wh=.07)
                else: k.rect(E, a - .02, b + .02, y - w, y + w, .0, "gun", h0=-.16, hide=(1, 3), wh=.07)
            k.rect(E, a - .02, b + .02, 3.22, G + .02, .0, "gun", h0=-.16, hide=(1, 2, 3), wh=.05)
    # light trays
    for a in (4.49, 12.99):
        E = Frame((a, 0, 8.05), X, Y, DOWN); rahmen(k, E, -2.25, 2.25, -1.8, 1.8, .24, .14, "gun", h0=-.2, tief=-.02, wh=.04); flach(k, E, r(-2.27, 2.27, -.1, 1.82), "gun", share=.8)
        for i in range(4):
            for y0, y1 in ((-.82, .82), (.95, 1.76)): x = -2.2 + i * 1.115; k.rect(E, x, x + 1.04, y0, y1, .05, "lamp", cut=.06, low=False, wh=.02, h0=.0)


def tor(k):
    """the gate's end wall, facing +x (turned round in place), its middle on the gate's"""
    k.group("tor", mirror=True); k.g["boden"] = -99; F = Frame((0, 0, 0), Y, UP, X); A, H, R = 3.34, 4.70, 7.0; r = lambda y0, y1, z0, z1: [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]; flach(k, F, r(A, R, -.03, ZD + .03), "gun"); flach(k, F, r(-.1, A, H, ZD + .03), "gun"); t = -2.95
    armour(k, F, [(-1.95, 5.05), (1.95, 5.05), (1.95, 7.3), (-1.95, 7.3)], h=.05, mat="steel", gap=.03, bolts=.05, low=False); armour(k, F, [(1.95, 5.05), (5.75, 5.05), (5.75, 7.3), (1.95, 7.3)], h=.10, mat="steel", gap=.03, bolts=.07); k.rect(F, -5.8, 5.8, 4.72, 5.0, .12, "gun", low=False, wh=.03)
    k.rect(F, 3.95, 6.6, .35, 4.6, .05, "gun", cut=.2, low=False, wh=.04)
    for i, s in enumerate((1.75, 1.15)):      # the two curved shields beside the gate
        c = 3.75; q = [(c + s * math.cos(math.radians(w)) * .95, 2.45 + s * math.sin(math.radians(w)) * 1.12) for w in (-58, -30, 0, 30, 58)]; z = [(c + (s - .42) * math.cos(math.radians(w)) * .95, 2.45 + (s - .42) * math.sin(math.radians(w)) * 1.12) for w in (58, 30, 0, -30, -58)]; k.plate(F, [p for p in q + z], .16, "steel", wh=.05) if i == 0 else k.plate(F, q + z, .14, "extra", low=False, wh=.05)
    ring = lambda x, o: [P(x, A + o, -.03), P(x, A + o, H + o), P(x, -.1, H + o)]
    for i in range(2): k.loft([[ring(-.05, .40)[j], ring(.16, .34)[j], ring(.16, .04)[j], ring(-.30, .0)[j]] for j in (i, i + 1)], "gun", cap0=False, cap1=False, hide=(3,), wh=.04)
    leib(k, [P(-.2, A, -.03), P(t, A, -.03), P(t, A, H), P(-.2, A, H)], -Y, "gun", share=.8); leib(k, [P(-.2, -.1, H), P(-.2, A, H), P(t, A, H), P(t, -.1, H)], DOWN, "gun", share=.8)
    for i in range(4): x = -.55 - i * .62; w = Frame((x, 0, 0), Y, UP, X); k.rect(Frame((0, A, 0), X, UP, -Y), x - .2, x + .1, .1, H - .1, .05, "steel" if i % 2 else "gun", low=False, wh=.02); k.rect(Frame((0, 0, H), X, Y, DOWN), x - .2, x + .1, -3.2, 3.2, .05, "steel" if i % 2 else "gun", low=False, wh=.02)
    # the emblem's frame, the plate itself is the original's
    rahmen(k, F, -1.26, 1.26, 4.98, 6.92, .16, .26, "steel", h0=.0, tief=.06, wh=.03)


def build(k): k.stripe = ((1, 1, 1), .34); seite(k); mitte(k); tor(k)


main("interior-smelter-1-hand", "innen/smelter-1/raum", build)
