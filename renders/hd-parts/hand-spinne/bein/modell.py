"""The spider's leg by hand, one for all six: thigh, shin, toe. Modelled with x along the piece and z outwards, turned into the node's space. Joints are round pins. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-spinne")
from gemein import *

m = lambda p: V((p[0], -p[1], p[2])); g = lambda p, q, f: V(p).lerp(V(q), f); both = lambda P: [V((p[0], s * p[1], p[2])) for p in P for s in (1, -1)]
sides = lambda faces: [[f(p) for p in q] for f in (V, m) for q in faces]


def cheeks(k, x, y0, y1, r, back, zb, mat="gun"):
    for s in (1, -1):
        F = B.Frame((x, s * y0, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); a = [math.radians(v) for v in (-90, -45, 0, 45, 90)]
        k.plate(F, [(back - x, zb[0]), *[(math.cos(v) * r, math.sin(v) * r) for v in a], (back - x, zb[1])], y1 - y0, mat, h0=0, wh=.009); disc(k, F, 0, 0, r * .56, y1 - y0 + .016, "steel", n=12, low=False, wh=.007); disc(k, F, 0, 0, r * .22, y1 - y0 + .026, "gun", n=6, low=False, wh=.004)


def shield(k, C, E, keel):
    """the plate-clad body: a flat middle along C, side facets down to E, a keel; E's heights are set so that every facet is flat"""
    C = [V(p) for p in C]; E = [V(p) for p in E]
    for i in range(1, len(C)): E[i] = zon(C[i - 1], C[i], E[i - 1], E[i].x, E[i].y)
    k.hull(both([*C, *E, *keel]), "black", wh=.012, fold=0); return C, E


def build(k):
    turned(k)
    # ---- thigh: a dark keel under red plates, the fork of the knee, a hose on each side
    k.group("thigh", mirror=True); k.T = along((.860, 0, .1728))
    C, E = shield(k, [(.05, .060, .100), (.40, .110, .165), (.79, .100, .150)], [(.05, .110, .055), (.40, .205, 0), (.79, .190, 0)], [(.0, .075, -.075), (.36, .125, -.185), (.76, .110, -.110)])
    a, b, c = C; d, e, f = E; q, q1 = g(b, c, .70), g(e, f, .70)
    k.skin([[a, b, m(b), m(a)], [b, q, m(q), m(b)]] + sides([[a, b, e, d], [b, q, q1, e]]), .028, "red", inset=.007, wh=.011)
    k.skin([[q, c, m(c), m(q)]] + sides([[q, c, f, q1]]), .034, "yellow", inset=.006, wh=.010)
    F = B.Frame(g(a, b, .60), V(((b - a).x, 0, (b - a).z)).normalized(), (0, 1, 0), (0, 0, 1)); F.o.y = 0; k.plate(F, [(-.115, -.052), (.105, -.074), (.105, .074), (-.115, .052)], .030, "hole", low=False, wh=.003)
    for i in range(4): x = -.100 + i * .052; w = .052 + i * .0055; k.rect(F, x, x + .030, -w, w, .040, "steel", h0=0, low=False, wh=.006)
    G = B.Frame((.55, 0, g(b, c, .385).z), V(((c - b).x, 0, (c - b).z)).normalized(), (0, 1, 0), (0, 0, 1)); k.bolts(G, [(x, s * .075) for s in (1, -1) for x in (-.08, .09)], r=.012, h=.038)
    for s in (1, -1):
        for x in (.60, .67): k.hull([V((x + u, s * v, z)) for u in (0, .04) for v, z in ((.05, -.06), (.05, -.150), (.178, -.03), (.125, -.150))], "gun", low=False, wh=.006)
        hose(k, [(.16, s * .118, -.045), (.36, s * .215, -.215), (.62, s * .150, -.060)], .036, seg=4, ribs=16)
        for p, h in (((.16, s * .118, -.045), (.20, s * .06, -.17)), ((.62, s * .150, -.060), (-.24, s * .05, -.15))): N = axis(p, h, (0, 0, 1)); rev(k, N, [(-.035, .048), (.030, .048), (.038, .040)], "steel", n=10, low=False, wh=.005)
    k.rect(B.Frame((.79, 0, .02), (0, 1, 0), (0, 0, 1), (1, 0, 0)), -.128, .128, -.095, .095, .012, "black", low=False, wh=.005)
    cheeks(k, .877, .128, .188, .118, .66, (-.095, .105))
    k.tube((-.02, 0, 0), (.09, 0, 0), .098, "gun", n=10, r2=.082, cap1=False, wh=.012)      # the round root in the hips' socket

    # ---- shin: the knee pin, a long shield: red down the middle, dark flanks, a yellow collar and a bolted yellow plate below
    k.group("shin", mirror=True); k.T = along((.6127, 0, -.6009)); k.tube((0, -.126, 0), (0, .126, 0), .094, "steel", n=12, cap0=False, cap1=False, wh=.007)
    for y in (.06, 0, -.06): k.tube((0, y - .012, 0), (0, y + .012, 0), .101, "gun", n=16, low=False, wh=.004)
    C, E = shield(k, [(.135, .085, .110), (.29, .135, .160), (.66, .100, .130), (.775, .080, .095)], [(.135, .160, .050), (.29, .262, 0), (.66, .205, 0), (.775, .140, 0)], [(-.02, .100, .0), (.06, .100, -.085), (.27, .110, -.150), (.72, .065, -.085)])
    p, p1 = g(C[0], C[1], .55), g(E[0], E[1], .55)
    k.skin([[C[0], p, m(p), m(C[0])]] + sides([[C[0], p, p1, E[0]]]), .036, "yellow", inset=.005, wh=.010)
    k.skin([[p, C[1], m(C[1]), m(p)], [C[1], C[2], m(C[2]), m(C[1])], [C[2], C[3], m(C[3]), m(C[2])]], .032, "red", inset=.006, wh=.011)
    for f_ in (V, m): k.skin([[f_(x) for x in q] for q in ([p, C[1], E[1], p1], [C[1], C[2], E[2], E[1]], [C[2], C[3], E[3], E[2]])], .024, "black", inset=.008, wh=.010)
    F = B.Frame((.475, 0, .145), V(((C[2] - C[1]).x, 0, (C[2] - C[1]).z)).normalized(), (0, 1, 0), (0, 0, 1)); k.rect(F, .015, .175, -.074, .074, .056, "yellow", cut=.012, h0=0, wh=.008); k.bolts(F, [(x, s * .052) for s in (1, -1) for x in (.038, .152)], r=.011, h=.064)
    k.bolts(F, [(-.155, s * .098) for s in (1, -1)], r=.012, h=.042)
    for i in range(3): x = -.115 + i * .034; k.rect(F, x, x + .017, -.055, .055, .038, "hole", h0=.01, low=False, wh=.002)
    n = (E[1] - C[1]).cross(E[2] - C[1]).normalized(); n = n if n.z > 0 else -n; o = (C[1] + C[2] + E[1] + E[2]) / 4; u = (E[2] - E[1]).normalized(); v = n.cross(u); v = v if v.y > 0 else -v
    for f_ in (V, m):
        H = B.Frame(f_(o), f_(u), f_(v), f_(n)); k.bolts(H, [(-.13, .035), (.15, .020)], r=.011, h=.034)
        for i in range(4): x = -.075 + i * .040; k.rect(H, x, x + .020, -.040, .045, .030, "hole", h0=.01, low=False, wh=.002)
    for i in range(6): x = .20 + i * .075; z = -.150 + max(0, x - .27) * .144; k.rect(B.Frame((x, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, -1)), 0, .042, -.085, .085, .022, "gun", low=False, wh=.006)      # ribbed keel
    k.box((.74, -.092, -.058), (.792, .092, .066), "black", wh=.005)
    cheeks(k, .858, .088, .136, .088, .69, (-.075, .070))

    # ---- toe: its pin, a shorter shield, a split claw
    k.group("toe", mirror=True); k.T = along((0, 0, -1)); k.tube((0, -.087, 0), (0, .087, 0), .070, "steel", n=10, cap0=False, cap1=False, wh=.006)
    C, E = shield(k, [(.105, .085, .105), (.23, .125, .145), (.53, .070, .085)], [(.105, .150, .050), (.23, .222, 0), (.53, .130, 0)], [(-.02, .070, -.01), (.05, .075, -.075), (.21, .090, -.110), (.53, .060, -.070)])
    k.skin([[C[0], C[1], m(C[1]), m(C[0])], [C[1], C[2], m(C[2]), m(C[1])]], .030, "red", inset=.006, wh=.010)
    for f_ in (V, m): k.skin([[f_(x) for x in q] for q in ([C[0], C[1], E[1], E[0]], [C[1], C[2], E[2], E[1]])], .022, "black", inset=.007, wh=.009)
    F = B.Frame((.37, 0, g(C[1], C[2], .467).z), V(((C[2] - C[1]).x, 0, (C[2] - C[1]).z)).normalized(), (0, 1, 0), (0, 0, 1)); k.bolts(F, [(-.105, s * .085) for s in (1, -1)], r=.010, h=.038); k.plate(F, [(-.02, -.055), (.11, -.036), (.11, .036), (-.02, .055)], .037, "hole", low=False, wh=.003)
    for i in range(3): x = -.008 + i * .040; w = .050 - i * .006; k.rect(F, x, x + .022, -w, w, .046, "steel", h0=0, low=False, wh=.004)
    R = lambda x, y0, y1, z0, z1, s: [V((x, s * y, z)) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]
    for s in (1, -1):
        fresh(k); k.loft([R(.47, .012, .116, -.062, .076, s), R(.68, .016, .122, -.080, .056, s)], "yellow", cap0=False, wh=.007); k.loft([R(.67, .020, .114, -.074, .048, s), R(.86, .022, .098, -.090, .006, s), R(.98, .026, .062, -.088, -.040, s)], "steel", cap0=False, wh=.007)


main("l7-spinne-leg-hand", "hand-spinne/bein", build, edge=.018, ao=.20)
