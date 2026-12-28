"""Military Lab 1 (node lam1e), one of its two high sides (drawn at y > 0, the other is its mirror image): red band with a steel hub, above it olive and grey armour round a dark opening for the hoses,
the arched top with frames for the four neon strips (nodes neon1..4, the original's parts, the game makes them pulse)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_militaer import *
YI, YA = 5.08, 7.02; O = [(8.75, 4.22), (6.05, 7.60), (2.16, 9.47)]; I = [(7.25, 6.85), (6.36, 7.97), (2.27, 9.94)]


def build(k):
    k.group("seite"); k.mid = V((0, 6, 0)); P = lambda x, y, z: V((x, y, z)); F = Frame((0, YA, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)); q = [(-9.71, 0), (9.71, 0), (8.75, 4.22), (-8.75, 4.22)]
    face(k, [F(*p) for p in q], (0, 1, 0)); U = [O[0], O[1], O[2], *[(-x, z) for x, z in reversed(O)]]; face(k, [F(*p) for p in U], (0, 1, 0)); e = lambda z: 9.71 - .96 * z / 4.22
    plinth(k, (-9.71, YA, 0), (9.71, YA, 0), (0, 1, 0), h=.62, t=.30); k.rect(F, -1.35, 1.35, .60, 4.08, .26, "steel", h0=-.03, wh=.045); R = lambda r, h: [F(math.cos(math.tau * i / 18) * r * 1.4, 2.35 + math.sin(math.tau * i / 18) * r, h) for i in range(18)]
    k.loft([R(.56, .24), R(.56, .30), R(.48, .30)], "gun", cap0=False, low=False, wh=.012); k.loft([R(.42, .25), R(.42, .35), R(.30, .37)], "steel", cap0=False, low=False, wh=.03); [bolt(k, F, x, z, .09, .26) for x in (-1.05, 1.05) for z in (.9, 3.78)]
    for s in (1, -1):
        o = lambda p: [(s * a, b) for a, b in p]
        for a, b in ((1.38, 4.7), (4.7, 7.75)): armour(k, F, o([(a, .60), (b, .60), (b, 4.08), (a, 4.08)]), h=.18, bolts=.08)
        armour(k, F, o([(7.80, .60), (e(.6), .60), (e(4.08), 4.08), (7.80, 4.08)]), h=.24, mat="steel", bolts=.07, bolt_in=.24)
        # armour above: three courses that step round the opening
        x = lambda z: 8.75 - 2.7 * (z - 4.22) / 3.38; g = lambda z: 3.6 - 1.2 * (z - 4.5) / 2.5 if z < 7 else 2.4 - 1.4 * (z - 7) / 1.9
        armour(k, F, o([(g(4.42), 4.42), (5.75, 4.42), (5.75, 6.0), (g(6.), 6.)]), h=.18, mat="extra", bolts=.08); armour(k, F, o([(5.75, 4.42), (x(4.42), 4.42), (x(6.), 6.), (5.75, 6.)]), h=.18, mat="black", bolts=.075)
        armour(k, F, o([(g(6.), 6.), (4.35, 6.), (4.35, 7.6), (g(7.6), 7.6), (g(7.), 7.)]), h=.18, mat="black", bolts=0); armour(k, F, o([(4.35, 6.), (x(6.), 6.), (6.05, 7.6), (4.35, 7.6)]), h=.18, mat="extra", bolts=.08); armour(k, F, o([(g(7.6), 7.6), (6.0, 7.6), (2.16, 9.40), (0, 9.40), (0, 8.95), (1.0, 8.95)]), h=.18, mat="extra" if s < 0 else "black", bolts=0); [bolt(k, F, s * a, b, .08, .18) for a, b in ((2.3, 7.95), (4.6, 7.95), (2.0, 9.05), (.45, 9.18))]
        # the opening's thick lip
        lip = [(3.6, 4.42), (2.4, 7.), (1.0, 8.9), (0, 8.9)]
        for a, b in zip(lip, lip[1:]): edge_beam(k, F(s * a[0], a[1], .10), F(s * b[0], b[1], .10), .13, "gun", out=(0, 1, 0), h=.18, cap0=False, cap1=False)
        # the arched top: armour folded nowhere, one plate a facet, a beam along both rims
        W_ = lambda p, y: P(s * p[0], y, p[1])
        for a, b, m in ((0, 1, "extra"), (1, 2, "black")):
            f = [W_(O[a], YA), W_(O[b], YA), W_(I[b], YI), W_(I[a], YI)]; o_ = (s, .3, .8); face(k, [f[0], f[1], f[2]], o_); face(k, [f[0], f[2], f[3]], o_); c = f if a == 0 else [f[0], f[0].lerp(f[1], .835), f[3].lerp(f[2], .87), f[3]]; k.skin([[c[0], c[1], c[2]], [c[0], c[2], c[3]]], .19, m, inset=.06, wh=.045, out=o_); [edge_beam(k, f[i], f[j], .13, "gun", out=(s * .3, .6 if i == 0 else -.6, 1), cap0=False, cap1=False) for i, j in ((0, 1), (3, 2))]
        # the frame round each neon strip
        T = Frame(P(0, (YI + YA) / 2, 9.705), (1, 0, 0), (0, .972, -.235), (0, 0, 1))
        for a0, a1, d in ((.66, .88, -.05), (2.64, 2.86, -.62)): k.rect(T, *sorted((s * a0, s * a1)), -1.02, 1.02, .26, "gun", h0=d, wh=.04)
    t = [P(-2.16, YA, 9.47), P(2.16, YA, 9.47), P(2.27, YI, 9.94), P(-2.27, YI, 9.94)]; face(k, t, (0, .2, 1)); k.rect(T, -.62, .62, -.98, .98, .17, "black", h0=-.03, wh=.04); [bolt(k, T, x, y, .08, .17) for x in (-.38, .38) for y in (-.7, .7)]; edge_beam(k, t[0], t[1], .13, "gun", out=(0, .6, 1), cap0=False, cap1=False); edge_beam(k, t[3], t[2], .13, "gun", out=(0, -.6, 1), cap0=False, cap1=False)
    D = [(a, b) for a, b in ((3.55, 4.45), (2.38, 6.98), (.98, 8.87), (-.98, 8.87), (-2.38, 6.98), (-3.55, 4.45))]; k.plate(F, D, .04, "hole", h0=-.03, wh=.01)
    for a, b0, b1 in ((-2.35, 4.45, 6.6), (-1.55, 4.45, 7.7), (1.5, 4.45, 7.7), (2.3, 4.45, 6.6), (.0, 4.45, 8.7)): k.rect(F, a - .16, a + .16, b0, b1, .12, "gun", h0=.0, wh=.04, low=False)
    # ---- the side that looks at the roof: gun-metal plates, slats and a lit slot
    J = Frame((0, YI, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)); w = [(7.25, 6.85), (6.36, 7.97), (2.27, 9.94), (-2.27, 9.94), (-6.36, 7.97), (-7.25, 6.85)]; face(k, [J(*p) for p in w], (0, -1, 0)); courses(k, J, shrink(w, .06), [[-4.1, 4.1], [0]], [6.9, 8.72, 9.95], h=.16, mat="gun", bolts=.075)
    for s in (1, -1): vents(k, J, *sorted((s * 1.0, s * 3.4)), 7.32, 8.35, n=4, h=.30); lamp_strip(k, J, *sorted((s * 1.0, s * 2.3)), 9.15, 9.42, h=.24, low=False)


main("military-lab-1-side-hand", "bau-military-lab1/seite", build)
