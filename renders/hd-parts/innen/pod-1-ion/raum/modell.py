"""The ion cannon's pod (node interior): eleven red bays round a pit under bars, ten of them with a bulging arch, a band of dark grilles over them, the high dome with its ribs, the cannon's shaft hanging from its crown with nine screens on arms, the gate. Sheet interior-pod-1-hand; floor details and the gate's frame come from the kit.
A bay is built once, facing its middle: X runs outwards from the axis (the wall at R = 14.3), Y to the side (4.8 each way); plan.py fits it between the original's corners."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/innen"]; from zimmer import *
P = lambda x, y, z: V((x, y, z)); R, H = 14.3, 4.8; IN = (-1, 0, 0)


def bucht(k):
    """one bay's wall: the bulge with its arch and the dark niche in it"""
    k.group("bucht", mirror=True); k.g["boden"] = -99; a, b, x0, x1, z1, z2 = 1.95, 4.72, 12.42, 14.12, 4.25, 7.52; ti = 1.66; zi = 3.98
    side = [P(x1, b, -.03), P(x0, a, -.03), P(x0, a, z1), P(x1, b, z2)]; leib(k, side, (-1, 1, 0), "black", share=1.); k.panel([side[0].lerp(side[1], .06) + V((0, 0, .35)), side[0].lerp(side[1], .94) + V((0, 0, .35)), side[0].lerp(side[1], .94) + V((0, 0, 2.2)), side[0].lerp(side[1], .06) + V((0, 0, 2.2))], "red", inset=.04, h=.07, out=(-1, 1, 0), low=False, bolts=0)
    k.panel([side[0].lerp(side[1], .06) + V((0, 0, 2.25)), side[0].lerp(side[1], .94) + V((0, 0, 2.25)), side[0].lerp(side[1], .94) + V((0, 0, 4.25)), side[0].lerp(side[1], .06) + V((0, 0, 7.0))], "red", inset=.04, h=.07, out=(-1, 1, 0), low=False, bolts=0)
    o = P(x0, 0, z1); s = P(x1, 0, z2) - o; L = s.length; F = Frame(o, Y, s.normalized(), (-1, 0, .5)); poly = [(-a, 0), (a, 0), (b, L), (-b, L)]; flach(k, F, [(-.1, 0), *poly[1:3], (-.1, L)]); platten(k, F, poly, [-b, -1.35, 1.35, b], [.10, 1.75, L], [["red", "gun", "red"], ["red"]], h=.07, bolts=.07); armour(k, F, [(-1.25, .30), (1.25, .30), (1.25, 1.65), (-1.25, 1.65)], h=.16, mat="red", gap=.03, bolts=.06)
    for i in range(4): k.rect(F, -.75, .75, .55 + i * .24, .68 + i * .24, .18, "black", low=False, wh=.02, h0=.1)
    k.panel([P(x1, -b, z2), P(x1, b, z2), P(R, b, 7.80), P(R, -b, 7.80)], "gun", inset=0, h=.0, h0=-.1, out=(-1, 0, .5), hide=(), low=False); leib(k, [P(x1, -.1, z2), P(x1, b, z2), P(R, H, 7.82), P(R, -.1, 7.82)], (-1, 0, .5), "gun", share=.6)
    # the arch's rim
    pts = [((a, -.03), (ti, -.03)), ((a, 3.1), (ti, 2.95)), ((1.25, z1), (1.05, zi)), ((-.1, z1), (-.1, zi))]
    k.loft([[P(x0 + .12, *p), P(x0 - .13, *p), P(x0 - .13, *q), P(x0 + .30, *q)] for p, q in pts], "gun", cap0=False, cap1=False, wh=.04); W_ = Frame((x0 - .13, 0, 0), Y, UP, IN); [bolt(k, W_, a - .14, z, .045, 0) for z in (.5, 1.7, 2.8)]; k.rect(W_, ti + .05, a - .05, .75, 1.45, .015, "stripe", low=False, wh=.01)
    flach(k, Frame((x0 - .01, 0, 0), Y, UP, IN), [(1.25, z1), (a, 3.1), (a, z1)], "red", share=.6)
    # the niche: sides, ceiling, a dark hatch at its back
    for p, q in (((ti, -.03), (ti, 2.95)), ((ti, 2.95), (1.05, zi)), ((1.05, zi), (-.1, zi))): leib(k, [P(x0 + .2, *p), P(x0 + .2, *q), P(R - .25, *q), P(R - .25, *p)], (0, -1, -.5), "black", share=.6)
    N = Frame((R - .25, 0, 0), Y, UP, IN); flach(k, N, [(-.1, -.03), (ti + .02, -.03), (ti + .02, 2.97), (1.05, zi + .02), (-.1, zi + .02)], "black", share=.8); C = lambda r, z: [N(r * math.cos(math.tau * i / 28), 1.95 + r * math.sin(math.tau * i / 28), z) for i in range(28)]
    k.loft([C(1.45, 0), C(1.40, .10), C(1.15, .10), C(1.1, .02)], "gun", cap0=False, cap1=False, low=False, wh=.02); k.rect(N, -1.0, 1.0, 1.75, 2.15, .10, "gun", low=False, wh=.03); k.rect(N, -.2, .2, .95, 2.95, .13, "gun", low=False, wh=.03)


def kuppel(k):
    """over each bay: the band with its grille, three courses of the dome, a rib on one edge"""
    k.group("kuppel", mirror=True); k.g["boden"] = -99; ringe = [(1., 7.78), (.995, 10.32), (.765, 19.02), (.455, 24.62), (.0, 26.72)]; q = lambda i, s: P(R * ringe[i][0], s * H * ringe[i][0], ringe[i][1])
    for i in range(4):
        a, b, c, d = q(i, -1), q(i, 1), q(i + 1, 1), q(i + 1, -1); o = (a + b) / 2; v = ((c + d) / 2 - o); L = v.length; F = Frame(o, Y, v.normalized(), (-1, 0, -.6)); h0, h1 = (b - o).length, (c - (c + d) / 2).length; pol = [(-h0, 0), (h0, 0), (h1, L), (-h1, L)] if h1 > .05 else [(-h0, 0), (h0, 0), (0, L)]; flach(k, F, [(p if p[0] > 0 else (-.1 if p[0] < 0 else 0, p[1])) for p in pol], share=(1., .72, .72, .4)[i]); k.fine = .72
        if i == 0: platten(k, F, pol, [-h0, -2.3, 2.3, h0], [.05, L], [["red", None, "red"]], h=.06, bolts=.07); B = F
        elif i == 1: platten(k, F, pol, [-h0, -1.5, 1.5, h0], [.05, 2.6, 5.9, L], [["red"], ["red", "red", "red"], ["red", "gun", "red"]], h=.07, bolts=.10); k.rect(F, -.9, .9, 3.3, 5.3, .11, "red", cut=.25, low=False, wh=.04); [k.rect(F, -.8, .8, 6.6 + j * .4, 6.85 + j * .4, .13, "black", low=False, wh=.03) for j in range(4)]
        elif i == 2: platten(k, F, pol, [-h0, 0, h0], [.05, 3.0, L], [["red"], ["red"]], h=.07, bolts=.09)
        else: platten(k, F, pol, [-h0, h0], [.05, 2.6], [["gun"]], h=.05, bolts=0)
        k.fine = 1.
    # the grille's arch
    n = 6; bogen = lambda w, h: [(w * math.cos(math.pi * i / n), .12 + h * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]; A, I = bogen(2.25, 2.2), bogen(1.98, 1.92); k.loft([[B(*p, -.02), B(*p, .22), B(*r, .22), B(*r, .0)] for p, r in zip(A, I)], "gun", cap0=False, cap1=False, wh=.03); feld(k, B, -2.0, 2.0, .06, 2.1, "hole", h=.02); k.rect(B, -2.25, 2.25, .02, .20, .30, "gun", h0=-.02, wh=.03)
    for y in (-1.5, -.9, -.3, .3, .9, 1.5): t = .12 + 1.92 * math.sin(math.acos(min(1, abs(y) / 1.98))) ** .8; k.tube(B(y, .1, .08), B(y, t, .08), .075, "steel", n=12, low=False, wh=.01)


def rippe(k):
    """the rib between two bays, from the floor to the crown; at Y = 0, X as in a bay's corner (R)"""
    k.group("rippe", mirror=True); k.g["boden"] = -99; pr = [(1., -.03, .16), (1., 7.70, .16), (.995, 10.32, .30), (.765, 19.02, .26), (.455, 24.62, .2), (.12, 26.2, .12)]; R_ = []
    for i, (r, z, h) in enumerate(pr):
        a, b = pr[max(0, i - 1)], pr[min(len(pr) - 1, i + 1)]; d = V(((b[0] - a[0]) * R, 0, b[1] - a[1])).normalized(); o = V((-d.z, 0, d.x)); p = P(R * r + .10, 0, z); w = .30 if i < 4 else .22; R_.append([p + V((0, -w, 0)) - o * .1, p + V((0, -w * .6, 0)) + o * (h + .1), p + V((0, w * .6, 0)) + o * (h + .1), p + V((0, w, 0)) - o * .1])
    k.loft(R_, "gun", cap0=False, cap1=False, hide=[4 * i + 3 for i in range(5)], wh=.04)


def boden(k):
    """one bay's floor, from the bay to the ring round the pit, the ring and the pit's wall under it"""
    k.group("boden", mirror=True); k.g["boden"] = -99; F = Frame((0, 0, 0), X, Y, UP); h = lambda x: H * x / R; a, b, c = 8.75, 7.75, R; T = lambda x0, x1, z=0.: [(x0, -h(x0)), (x1, -h(x1)), (x1, h(x1)), (x0, h(x0))]; flach(k, F, [(a, -.1), (c, -.1), (c, h(c)), (a, h(a))], "gun"); t = T(a, c)
    platten(k, F, t, [a, 11.3, c], [-H, -1.35, 1.35, H], [["extra"]], h=.035, bolts=.05); k.rect(F, 9.2, 10.9, -1.0, 1.0, .055, "extra", cut=.12, low=False, wh=.015)
    k.loft([[P(a + .1, s * h(a), .0), P(a, s * h(a), .10), P(b, s * h(b), .10), P(b, s * h(b), -.35)] for s in (-1, 1)], "gun", cap0=False, cap1=False, hide=(3,), wh=.04); E = Frame((0, 0, .10), X, Y, UP); k.rect(E, b + .22, a - .22, -1.6, 1.6, .02, "stripe", low=False, wh=.01); [bolt(k, E, (a + b) / 2, y, .06, .0) for y in (-2.1, 2.1)]
    k.fine = .5; W = Frame((b, 0, 0), Y, UP, IN); flach(k, W, [(-.1, -3.2), (h(b), -3.2), (h(b), .0), (-.1, .0)], share=.5); platten(k, W, [(-h(b), -3.2), (h(b), -3.2), (h(b), -.3), (-h(b), -.3)], [-h(b), 0, h(b)], [-3.2, -.35], [["red"]], bolts=0); G = Frame((0, 0, -3.2), X, Y, UP); flach(k, G, [(0, -.0), (b, -.1), (b, h(b))], share=.5); platten(k, G, [(0, 0), (b, -h(b)), (b, h(b))], [.05, 3.2, 5.6, b], [-H, H], [["red"]], bolts=0); k.fine = 1.


def stab(k):
    """one of the bars over the pit, 2 long; its top lies as high as the ring's inner edge"""
    k.group("stab"); k.g["boden"] = -99; k.fine = .6; k.loft([[P(x, y, z) for y, z in ((-.60, -.30), (-.60, .0), (-.46, .08), (.46, .08), (.60, .0), (.60, -.30))] for x in (-1, 1)], "rubber", cap0=False, cap1=False, hide=(5,), wh=.05)
    k.fine = 1.


def turm(k):
    """the cannon's shaft; its axis is x = y = 0, heights are the room's"""
    k.group("turm"); k.g["boden"] = -99; n = 7; S = lambda r, z: [P(r * math.cos(math.tau * (i + .5) / n), r * math.sin(math.tau * (i + .5) / n), z) for i in range(n)]
    k.fine = .8; k.loft([S(.35, 6.62), S(1.35, 7.02), S(2.55, 7.86), S(2.72, 8.02), S(2.62, 8.24), S(2.0, 8.55), S(1.85, 8.92)], "gun", cap1=False, wh=.05)
    for i in range(n): w = math.tau * i / n; c, s = math.cos(w), math.sin(w); u = V((-s, c, 0)); a, b = P(1.35 * .9 * c, 1.35 * .9 * s, 7.02), P(2.55 * .9 * c, 2.55 * .9 * s, 7.86); F = Frame((a + b) / 2, u, (b - a).normalized(), (c, s, -1)); k.rect(F, -.62, .62, -.42, .46, .07, "gun", cut=.15, low=False, wh=.03); k.rect(F, -.36, .36, -.10, .28, .09, "black", cut=.08, low=False, wh=.02)
    k.loft([S(1.72, 8.8), S(1.72, 24.3)], "extra", cap0=False, cap1=False, wh=.05)
    for z, h in ((9.0, .34), (12.72, .36), (16.75, .36), (21.0, .40), (23.8, .45)): k.loft([S(1.72, z), S(1.84, z + .05), S(1.84, z + h - .05), S(1.72, z + h)], "gun", cap0=False, cap1=False, low=False, wh=.03)
    for i in range(n):
        w = math.tau * i / n; c, s = math.cos(w), math.sin(w); F = Frame((1.55 * c, 1.55 * s, 0), (-s, c, 0), UP, (c, s, 0))
        for z0, z1 in ((9.5, 12.5), (13.3, 16.5), (17.4, 20.8), (21.6, 23.6)): k.rect(F, -.52, .52, z0, z1, .035, "extra", cut=.08, low=False, wh=.02); k.rect(F, -.30, .30, z0 + .3, z0 + 1.0, .06, "gun" if i % 2 else "black", cut=.05, low=False, wh=.02)
    k.loft([S(1.75, 24.2), S(2.4, 24.55), S(4.45, 25.42), S(4.45, 25.7)], "gun", cap0=False, cap1=False, wh=.05); k.fine = 1.


def schirm(k):
    """what holds one screen: its middle at the origin, facing +x, the arm runs back into the shaft"""
    k.group("schirm"); k.g["boden"] = -99; F = Frame((-.03, 0, 0), Y, UP, X); a, b = .74, 1.42; k.loft([[F(y * s, z * s, d) for y, z in ((-a, -b), (a, -b), (a, b), (-a, b))] for s, d in ((.80, -.26), (1.13, -.14), (1.13, .07), (1.0, .07), (1.0, .0))], "gun", cap0=True, cap1=True, wh=.025)
    k.box((-1.35, -.16, -.75), (-.2, .16, -.40), "gun", cap0=True, hide=(3, 5), wh=.03); k.box((-1.35, -.16, .40), (-.2, .16, .75), "gun", hide=(3, 5), wh=.03)


def tor(k):
    """the gate's bay, facing +x (turned round in place): the wall over and beside the gate, the block, the great arched grille"""
    k.group("tor", mirror=True); k.g["boden"] = -99; F = Frame((0, 0, 0), Y, UP, X); B = 3.95; Z = 4.62; flach(k, F, [(-.1, Z - .1), (B, Z - .1), (B, 7.82), (-.1, 7.82)]); flach(k, F, [(3.55, -.03), (B, -.03), (B, Z), (3.55, Z)]); k.rect(F, 3.62, B, .1, 7.7, .06, "red", low=False, wh=.03)
    n = 6; bogen = lambda w, h: [(w * math.cos(math.pi * i / n), Z + .3 + h * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]; A, I = bogen(3.35, 2.75), bogen(3.05, 2.42); k.loft([[F(*p, -.02), F(*p, .26), F(*q, .26), F(*q, .0)] for p, q in zip(A, I)], "gun", cap0=False, cap1=False, wh=.04); feld(k, F, 0 - 3.1, 3.1, Z + .1, 7.4, "hole", h=.02); platten(k, F, [(1.6, Z), (B, Z), (B, 7.8), (1.6, 7.8)], [3.38, B], [Z, 7.8], [["red"]], bolts=0)
    for y in (0, .85, 1.7, 2.5): t = Z + .3 + 2.42 * math.sin(math.acos(min(1, y / 3.05))) ** .8; k.tube(F(y, Z, .12), F(y, t, .12), .12, "steel", n=6, cap0=False, cap1=False, wh=.02)
    d = 1.80; S = Frame((0, 3.58, 0), X, UP, Y); flach(k, S, [(0, -.03), (d, -.03), (d, 4.88), (0, 4.88)], "gun", share=.7); platten(k, S, [(0, 0), (d - .5, 0), (d - .5, 4.8), (0, 4.8)], [0, d - .5], [.1, 2.4, 4.8], [["extra"]], bolts=.05); T = Frame((0, 0, 4.88), X, Y, UP); flach(k, T, [(0, -.1), (d, -.1), (d, 3.58), (0, 3.58)], "gun", share=.7)


def build(k): k.stripe = ((1, 1, 1), .34); bucht(k); kuppel(k); rippe(k); boden(k); stab(k); turm(k); schirm(k); tor(k)


main("interior-pod-1-hand", "innen/pod-1-ion/raum", build)
