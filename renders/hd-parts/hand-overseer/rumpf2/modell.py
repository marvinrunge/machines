"""Overseer 2 by hand: the wide body with its two blades, the head with the yellow band, the hip between the tracks. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-overseer")
from gemein import *


def build(k):
    k.group("body", mirror=True); A, D, E, G = V((1.09, .64, 1.43)), V((.98, .64, -.09)), V((.63, 1.81, .92)), V((.63, 1.74, .15)); A1, D1, E1, G1 = V((-.65, .64, 1.43)), V((-.51, .64, -.10)), V((-.15, 1.94, .90)), V((-.15, 1.88, .24))
    m = lambda p, s: V((p[0], p[1] * s, p[2])); k.hull([m(p, s) for p in (A, D, E, G, A1, D1, E1, G1) for s in (1, -1)], "black", wl=.018, wh=.028); mid = k.mid.copy()
    f = lambda y, z: V((.98 + .11 * (z + .09) / 1.52, y, z)); b = lambda y, z: V((-.51 - .14 * (z + .10) / 1.53, y, z))
    for s in (1, -1):
        S = lambda F, **kw: k.skin([[m(p, s) for p in q] for q in F], **kw); k.mid = mid
        # shoulder: one red plate from the edge of the front over the top to the back, the place for an emblem
        S([[A, A1, E1, E], [A, E, f(.64, .93)], [A1, E1, b(.64, .93)]], h=.055, mat="red", inset=.018, wh=.018)
        # chest: red round the edge, below it the yellow field that leaves an arch in the middle
        S([[f(.085, .30), f(.64, .30), f(.64, .89), f(.085, .89)], [f(.64, .30), G.lerp(E, .16), E.lerp(G, .08), f(.64, .89)]], h=.050, mat="red", inset=.016, wh=.016)
        S([[f(.36, -.08), D, f(.64, .27), f(.20, .27)], [D, G, G.lerp(E, .12), f(.64, .27)]], h=.045, mat="yellow", inset=.016, wh=.015)
        flame(k, [m(p, s) for p in (f(.64, .30), G.lerp(E, .16), E.lerp(G, .08), f(.64, .89))], s, (1, s * .34, 0))
        S([[b(.46, .30), b(.64, .30), b(.64, .89), b(.46, .89)], [b(.64, .30), G1.lerp(E1, .16), E1.lerp(G1, .08), b(.64, .89)]], h=.050, mat="red", inset=.016, wh=.016)
        S([[b(.30, -.08), D1, b(.64, .27), b(.30, .27)], [D1, G1, G1.lerp(E1, .12), b(.64, .27)]], h=.045, mat="yellow", inset=.016, wh=.015)
        # the end of the shoulder: a dark cap with louvres
        o = V((0, .10, 0)); c = (E + E1 + G + G1) / 4; k.loft([[m(p, s) for p in (E, E1, G1, G)], [m(c + (p - c) * .84 + o, s) for p in (E, E1, G1, G)]], "gun", cap0=False, wh=.018)
        F = B.Frame(m(c + o, s), (1, 0, 0), (0, s * .11, 1), (0, s, 0)); T.slats(k, F, -.27, .27, -.20, .20, 4, h=.055, mat="steel")
        fin(k, -.40, s, [(.72, 1.22), (.98, 1.18), (1.36, 2.04), (1.24, 2.88), (1.10, 2.10)], (.86, 1.345, .20, .13, (.46, .89)))
    F, h = slope((.98, -.09), (1.09, 1.43), (1, 0, 0)); z = lambda v: v - .67
    k.plate(F, [(-.60, z(.95)), (.60, z(.95)), (.60, z(1.39)), (-.60, z(1.39))], .035, "black", wh=.012); k.rect(F, -.065, .065, z(1.0), z(1.34), .065, "red", wh=.012)
    for s in (1, -1): deep(k, F, *sorted((s * .17, s * .42)), z(1.03), z(1.32), 4); k.rect(F, *sorted((s * .50, s * .575)), z(1.0), z(1.34), .065, "red", wh=.010); oval(k, F, s * .37, z(.60), .235, .60, h=.115); k.bolts(F, [(s * .125, z(.84)), (s * .59, z(.84)), (s * .125, z(.35)), (s * .59, z(.35)), (s * .57, z(-.02))], r=.020, h=.066)
    k.rect(F, -.05, .05, z(.34), z(.90), .055, "gun", wh=.010)
    for i in range(4): w = .20 - i * .025; k.rect(F, -w, w, z(-.05) + i * .082, z(.005) + i * .082, .043, "red", h0=0, low=False, wh=.012)
    F, h = slope((-.51, -.10), (-.65, 1.43), (-1, 0, 0)); disc(k, F, 0, z(.60), .42, .035, "black", n=20, wh=.012); rotor(k, F, 0, z(.60), .37); k.plate(F, [(-.60, z(.97)), (.60, z(.97)), (.60, z(1.39)), (-.60, z(1.39))], .035, "gun", wh=.012)
    T.slats(k, F, -.28, .28, z(1.06), z(1.32), 3, h=.07, mat="steel")
    for s in (1, -1): T.lamp(k, F, *sorted((s * .39, s * .52)), z(1.15), z(1.23), h=.075, w=.03); k.bolts(F, [(s * .55, z(.36)), (s * .55, z(.83)), (s * .40, z(-.03)), (s * .57, z(.20))], r=.020, h=.066)
    k.loft([[V((.215 + x * q, y * q, z_)) for x, y in ((.80, .26), (.34, .62), (-.34, .62), (-.80, .26), (-.80, -.26), (-.34, -.62), (.34, -.62), (.80, -.26))] for z_, q in ((1.40, 1.0), (1.47, 1.0), (1.50, .95))], "gun", cap0=False, wh=.012)

    k.group("head", mirror=True); a0, b0, a1, b1, a2, t = (V(p) for p in ((.78, .24, .02), (.32, .60, .02), (.735, .25, .58), (.34, .84, .70), (.60, .25, .97), (.15, .25, 1.22))); fb = lambda p: V((-p[0], p[1], p[2]))
    k.hull([V((x * p[0], s * p[1], p[2])) for p in (a0, b0, a1, b1, a2, t) for s in (1, -1) for x in (1, -1)], "black", wl=.014, wh=.024); L = [a0, a1, a2, t, fb(t), fb(a2), fb(a1), fb(a0)]
    k.skin([[p, q, m(q, -1), m(p, -1)] for p, q in zip(L, L[1:])], .055, "yellow", inset=.012, wh=.020)      # one yellow band from the brow to the nape
    g = lambda p, q, v: p.lerp(q, v)
    for s in (1, -1):
        for x in (1, -1):
            n = lambda p: V((x * p[0], s * p[1], p[2])); Q = lambda P, h, mat, **kw: k.skin([[n(p) for p in f_] for f_ in P], h, mat, **kw)
            a, c1, c2, c3, e = g(a0, b0, .06), g(a1, b1, .08), g(a2, b1, .08), g(t, b1, .10), g(a0, b1, .97); Q([[a, e, c1], [c1, e, c2], [c2, e, c3]], .045, "red", inset=.012, wh=.014)      # one red plate from the jaw to the crown, a dark one below
            Q([[g(a0, b0, .10), b0, b1]], .030, "gun", inset=.014, wh=.012)
        p, q = g(t, b1, .12), g(t, b1, .93); k.skin([[V((.10, s * p.y, p.z)), V((.27, s * q.y, q.z)), V((-.27, s * q.y, q.z)), V((-.10, s * p.y, p.z))]], .035, "gun", inset=.010, wh=.012)
        # the ear: an octagon with a red rim, steel louvres deep in it
        F = B.Frame((0, s * .725, .37), (1, 0, 0), V((0, s * .24, .68)).normalized(), (0, s, 0)); O = lambda r, h: [F(math.cos(math.pi / 8 + i * math.pi / 4) * r * 1.08, math.sin(math.pi / 8 + i * math.pi / 4) * r, h) for i in range(8)]
        k.loft([O(.40, -.06), O(.40, .09), O(.35, .15), O(.285, .15), O(.27, .05)], "red", cap0=False, cap1=False, wh=.016); k.loft([O(.30, .0), O(.30, .052)], "hole", cap0=False, wh=.003)
        for i in range(5): v = -.215 + i * .095; w = .27 if 0 < i < 4 else .17; k.loft([[F(-w, v, .125), F(w, v, .125), F(w, v + .062, .07), F(-w, v + .062, .07)], [F(-w, v, .155), F(w, v, .155), F(w, v + .062, .10), F(-w, v + .062, .10)]], "steel", wh=.010)

    k.group("hip", mirror=True); k.hull([V((x, s * y, z)) for x, y, z in ((-.53, .66, 1.90), (.93, .66, 1.90), (-.12, .40, .98), (.34, .40, .98), (-.40, .62, 1.30), (.55, .62, 1.30)) for s in (1, -1)], "black", wl=.016, wh=.025)
    for s in (1, -1): k.hull([V((x, s * y, z)) for x, y, z in ((-.46, .50, 1.45), (.58, .50, 1.45), (-.12, .38, .92), (.34, .38, .92), (-.16, 1.06, .24), (.22, 1.06, .24), (-.40, 1.06, .86), (.46, 1.06, .86))], "black", wl=.016, wh=.025)
    k.tube((.22, 0, 1.86), (.22, 0, 2.0), .62, "steel", n=24, cap0=False, wh=.016)
    for p, q, o in (((.34, .98), (.55, 1.30), (1, 0, -.6)), ((.55, 1.30), (.93, 1.90), (1, 0, -.6)), ((-.12, .98), (-.40, 1.30), (-1, 0, -.9)), ((-.40, 1.30), (-.53, 1.90), (-1, 0, -.3))):
        F, h = slope(p, q, o)
        if h < .25:
            for i in range(3): k.rect(F, -.24, .24, -h + .05 + i * .11, -h + .12 + i * .11, .043, "steel", low=False, h0=0, wh=.012)
            continue
        k.plate(F, [(-.20, -h + .04), (.20, -h + .04), (.24, h - .05), (-.24, h - .05)], .045, "yellow", taper=.012, wh=.014); T.lamp(k, F, -.10, .10, .06, .14, h=.07, w=.03)
        for s in (1, -1): k.plate(F, [(s * .25, -h + .04), (s * .60, -h + .04), (s * .63, h - .05), (s * .29, h - .05)], .045, "red", taper=.012, wh=.014); k.bolts(F, [(s * .33, -h + .11), (s * .55, -h + .11), (s * .57, h - .12), (s * .36, h - .12)], r=.020, h=.062)
    for s in (1, -1): k.mid = V((0, 0, 1.3)); k.panel([V((-.53, s * .66, 1.90)), V((.93, s * .66, 1.90)), V((.55, s * .62, 1.30)), V((-.40, s * .62, 1.30))], "red", inset=.05, h=.04, wh=.014)


main("administrator-2-overseer-hand", "hand-overseer/rumpf2", build, edge=.030, ao=.32)
