"""L-7's spider by hand: hips (the dish the six legs plug into; its x points to the machine's left), head (chest and head, one node), right (the horn on +y). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-spinne")
from gemein import *
from turm_teile import ring

m = lambda p, s=-1: V((p[0], s * p[1], p[2])); g = lambda a, b, f: V(a).lerp(V(b), f)


def build(k):
    # ---- hips: flats at 0, 45, 90 ... degrees, six of them for the legs, two (the machine's sides) with a lamp
    k.group("hips", mirror=True); R = [ring(.16, -.35), ring(.40, -.29), ring(.455, -.07), ring(.43, .02)]; k.loft(R, "black", wh=.014)
    wrap(k, R[2], R[3], range(8), .030, "red", inset=.006, wh=.010)
    n = 24; P = lambda r, z: [V((math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, z)) for i in range(n)]
    k.loft([P(.455, .015), P(.525, .035), P(.535, .055), P(.535, .125), P(.515, .145), P(.445, .145), P(.420, .085)], "gun", cap0=False, wh=.010)      # the dish
    k.loft([P(.40, .07), P(.33, .20), P(.30, .36)], "black", cap0=False, wh=.014)
    for i in range(16):
        a = 2 * math.pi * (i + .5) / 16; d = V((math.cos(a), math.sin(a), 0)); k.bolts(B.Frame((0, 0, .145), d, (-d.y, d.x, 0), (0, 0, 1)), [(.480, 0)], r=.013, h=.016); F = B.Frame(d * .535 + V((0, 0, .09)), (-d.y, d.x, 0), (0, 0, 1), d); k.rect(F, -.055, .055, -.020, .020, .010, "steel", h0=-.02, low=False, wh=.005)
    for i in range(8):
        a = math.radians(45 * (i + 1)); d = V((math.cos(a), math.sin(a), 0)); F = B.Frame(d * .430 + V((0, 0, -.18)), (-d.y, d.x, 0), V((d.x * .25, d.y * .25, 1)).normalized(), d)
        if i in (3, 7): k.rect(F, -.150, .150, -.085, .080, .030, "gun", cut=.03, wh=.008); k.rect(F, -.085, .085, -.036, .036, .042, "lamp", h0=0, cut=.012, low=False, wh=.006); k.bolts(F, [(s * .120, 0) for s in (1, -1)], r=.012, h=.038)
        else: hoop(k, F, 0, 0, .108, .160, .045, "gun", n=16, low=False, wh=.008); disc(k, F, 0, 0, .11, .012, "hole", n=16, low=False, wh=.002)

    # ---- chest: the Overseer 3's six-sided body, smaller
    k.group("head", mirror=True); H = lambda ax, c, ay, z: [V(p) for p in ((ax, -c, z), (ax, c, z), (0, ay, z), (-ax, c, z), (-ax, -c, z), (0, -ay, z))]
    k.tube((0, 0, -.05), (0, 0, .09), .30, "gun", n=16, cap1=False, cap0=False, wh=.01)
    R = [H(.31, .27, .625, .05), H(.48, .39, .94, .38), H(.51, .41, 1.01, .80), H(.39, .33, .856, 1.13)]; R[3][2].z = R[3][5].z = 1.03;      # facets stay flat, or the body comes through its plates
    k.loft(R, "black", wl=.008, wh=.016); k.mid = mid = V((0, 0, .6))
    for s in (1, -1):
        for x in (1, -1):
            c = lambda i, j=1: V((x * R[i][j].x, s * R[i][j].y, R[i][j].z)); out = (x, s, 0)
            t0 = V((0, s * R[3][1].y, R[3][1].z)); fresh(k, .6); k.skin([[g(c(2), c(3), .02), c(3), c(3, 2), g(c(2, 2), c(3, 2), .02)], [c(3), t0, c(3, 2)]], .036, "red", inset=.010, wh=.012)      # the shoulder, calm: room for the emblem
            f = .50; k.skin([[c(1), g(c(1), c(1, 2), f), g(c(2), c(2, 2), f), c(2)]], .032, "red" if x > 0 else "black", inset=.010, wh=.011)
            F, h = on(g(c(1), c(1, 2), f), c(1, 2), c(2, 2), g(c(2), c(2, 2), f), out)
            F2, h2 = on(c(1), g(c(1), c(1, 2), f), g(c(2), c(2, 2), f), c(2), out); k.bolts(F2, [(a, b) for a in (-.12, .12) for b in (-h2 + .05, h2 - .05)], r=.014, h=.042)
            k.skin([[g(c(1), c(1, 2), f), c(1, 2), c(2, 2), g(c(2), c(2, 2), f)]], .026, "yellow" if x < 0 else "gun", inset=.010, wh=.010); window(k, F, -.105, .105, -h + .075, h - .075, 5, h=.050)
            k.skin([[g(c(0), c(1), .30), g(c(0, 2), c(1, 2), .30), c(1, 2), c(1)]], .030, "gun", inset=.010, wh=.011); fresh(k); k.skin([[c(0), c(0, 2), g(c(0, 2), c(1, 2), .30), g(c(0), c(1), .30)]], .034, "yellow", inset=.007, wh=.010)
            if x > 0: F3, h3 = on(g(c(0), c(1), .30), g(c(0, 2), c(1, 2), .30), c(1, 2), c(1), (x, s, -.6)); k.rect(F3, -.17, .17, -.075, .085, .040, "red", cut=.03, h0=0, low=False, wh=.008); k.bolts(F3, [(-.13, .005), (.13, .005)], r=.013, h=.050)
        # the seat of weapon and horn, round the corner of the body
        S = B.Frame((.06, s * .94, .60), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.hull([S(a, b, h) for a, b, h in ((-.13, -.21, -.06), (.27, -.21, -.06), (.27, .19, -.06), (-.13, .19, -.06), (-.06, -.13, .19), (.20, -.13, .19), (.20, .13, .19), (-.06, .13, .19))], "gun", wh=.012); k.mid = mid; S2 = B.Frame((.13, s * 1.13, .60), (1, 0, 0), (0, 0, 1), (0, s, 0)); disc(k, S2, 0, .03, .10, .022, "steel", n=16, low=False, wh=.008); disc(k, S2, 0, .03, .062, .030, "hole", n=16, low=False, wh=.003)
    F1, h1 = slope((.48, .38), (.51, .80), (1, 0, 0)); F2, h2 = slope((.51, .80), (.39, 1.13), (1, 0, .3)); F0, h0 = slope((.31, .05), (.48, .38), (1, 0, -.3))
    k.plate(F1, [(-.385, -h1 + .012), (.385, -h1 + .012), (.400, h1 - .010), (-.400, h1 - .010)], .034, "black", wh=.012)
    for s in (1, -1):
        r, sx, a, b = .150, .68, s * .195, .015; P = lambda q, z: [F1(a + math.cos(2 * math.pi * i / 16) * q, b + math.sin(2 * math.pi * i / 16) * q * sx, z) for i in range(16)]      # the oval vents
        k.loft([P(r * 1.12, .02), P(r * 1.12, .060), P(r, .072), P(r * .90, .072), P(r * .86, .036)], "steel", cap0=False, cap1=False, wh=.007); k.loft([P(r * .90, .0), P(r * .90, .040)], "hole", cap0=False, wh=.002)
        for i in range(4): y = -.72 + i * .40; w = math.sqrt(1 - (y + .12) ** 2) * r * .90; k.plate(F1, [(a - w, b + y * r * sx), (a + w, b + y * r * sx), (a + w, b + (y + .24) * r * sx), (a - w, b + (y + .24) * r * sx)], .058, "steel", h0=.03, low=False, wh=.005)
        k.bolts(F1, [(s * .355, h1 - .045), (s * .345, -h1 + .045)], r=.014, h=.044)
    k.plate(F1, [(-.022, -.15), (.022, -.15), (.022, .10), (-.022, .10)], .046, "red", h0=.0, low=False, wh=.006)
    fresh(k); k.plate(F2, [(-.395, -h2 + .010), (.395, -h2 + .010), (.318, h2 - .010), (-.318, h2 - .010)], .036, "yellow", wh=.012); k.bolts(F2, [(s * .33, -h2 + .05) for s in (1, -1)] + [(s * .28, h2 - .05) for s in (1, -1)], r=.014, h=.045)
    window(k, F2, -.075, .075, -.085, .085, 5, h=.055, top=1.45)
    k.plate(F0, [(-.262, -h0 + .012), (.262, -h0 + .012), (.378, h0 - .010), (-.378, h0 - .010)], .034, "gun", wh=.012)      # the mouth
    window(k, F0, -.165, .165, -h0 + .070, h0 - .060, 7, h=.062, w=.034, top=1.32, frame="black"); k.bolts(F0, [(s * .315, h0 - .05) for s in (1, -1)] + [(s * .225, -h0 + .06) for s in (1, -1)], r=.014, h=.044)
    # back: a tall grille between two red covers, yellow above
    G1, _ = slope((-.48, .38), (-.51, .80), (-1, 0, 0)); G2, _ = slope((-.51, .80), (-.39, 1.13), (-1, 0, .3)); G0, _ = slope((-.31, .05), (-.48, .38), (-1, 0, -.3))
    k.plate(G1, [(-.385, -h1 + .012), (.385, -h1 + .012), (.400, h1 - .010), (-.400, h1 - .010)], .032, "gun", wh=.012); k.plate(G0, [(-.262, -h0 + .012), (.262, -h0 + .012), (.378, h0 - .010), (-.378, h0 - .010)], .032, "gun", wh=.012)
    window(k, G1, -.095, .095, -h1 + .055, h1 - .055, 7, h=.055, frame="black"); window(k, G0, -.095, .095, -h0 + .070, h0 - .060, 5, h=.055, frame="black")
    for s in (1, -1): k.rect(G1, *sorted((s * .165, s * .365)), -h1 + .055, h1 - .050, .062, "red", h0=0, cut=.030, wh=.012); k.bolts(G1, [(s * .195, h1 - .085), (s * .335, -h1 + .09)], r=.013, h=.070); k.rect(G0, *sorted((s * .165, s * .235)), -h0 + .10, h0 - .08, .046, "lamp", h0=0, cut=.012, low=False, wh=.006)
    k.plate(G2, [(-.395, -h2 + .010), (.395, -h2 + .010), (.318, h2 - .010), (-.318, h2 - .010)], .034, "yellow", wh=.012); k.rect(G2, -.19, .19, -.085, .075, .040, "black", h0=0, cut=.025, low=False, wh=.006)
    for i in range(3): k.rect(G2, -.15, .15, -.060 + i * .045, -.036 + i * .045, .046, "hole", h0=.01, low=False, wh=.002)
    k.loft([[V((x, y, z)) for x, y in ((.31, .20), (.20, .30), (-.24, .30), (-.33, .20), (-.33, -.20), (-.24, -.30), (.20, -.30), (.31, -.20))] for z in (1.10, 1.185)], "gun", cap0=False, wh=.012)      # collar

    # ---- the head: a crystal, two yellow bands over it
    A, P, C, D0, W, U0, U1 = (V(p) for p in ((.375, .215, 1.655), (-.05, .150, 1.835), (-.31, .200, 1.60), (-.24, .215, 1.15), (.0, .455, 1.545), (.235, .215, 1.15), (.10, .300, 1.15)))
    k.hull([q for p in (A, P, C, D0, W, U0, U1) for q in (p, m(p))], "black", wh=.013); k.mid = V((0, 0, 1.45)); kw = dict(wh=.010)
    y = lambda p, f: V((p.x, p.y * f, p.z)); k.skin([[y(A, .30), y(P, .30), y(P, -.30), y(A, -.30)], [y(P, .30), y(C, .30), y(C, -.30), y(P, -.30)]], .024, "black", inset=.004, **kw)
    F = B.Frame(((A.x + P.x) / 2, 0, (A.z + P.z) / 2), V((A.x - P.x, 0, A.z - P.z)).normalized(), (0, 1, 0), (0, 0, 1))
    for i in range(6): x = -.165 + i * .058; k.rect(F, x, x + .032, -.036, .036, .036, "steel", h0=0, low=False, wh=.005)
    k.skin([[U0, A, m(A), m(U0)]], .020, "gun", inset=.008, **kw); k.skin([[C, D0, m(D0), m(C)]], .026, "gun", inset=.010, **kw)
    Bk = B.Frame(((C.x + D0.x) / 2, 0, 1.40), (0, 1, 0), V((C.x - D0.x, 0, C.z - D0.z)).normalized(), (-1, 0, 0)); window(k, Bk, -.115, .115, -.13, .13, 5, h=.050, frame="black")
    for s in (1, -1):
        Q = lambda faces, h, mat, i=.009: k.skin([[m(p, s) for p in f] for f in faces], h, mat, inset=i, **kw)
        Q([[y(A, .34), y(P, .34), P, A], [y(P, .34), y(C, .34), C, P]], .030, "yellow", .004)
        Q([[A, P, W]], .028, "red"); Q([[P, C, W]], .028, "black"); Q([[U0, A, W], [U0, W, U1]], .028, "red"); Q([[C, D0, W]], .028, "black"); Q([[D0, U1, W]], .022, "gun")
        n = (A - U0).cross(W - U0).normalized(); n = n if n.y > 0 else -n; o = U0 * .30 + A * .22 + W * .48; v = W - g(U0, A, .5); v = (v - n * v.dot(n)).normalized(); K = B.Frame(m(o, s), m(v, s), m(n.cross(v), s), m(n, s))
        for i in range(3): k.rect(K, -.02 + i * .042, .0 + i * .042, -.065, .065, .034, "hole", h0=.01, low=False, wh=.002)

    # ---- one-sided: the horn at the seat on +y, the foot of the blade
    k.group("right"); T_ = axis((.13, 1.12, .63), (.03, 1, .04), (0, 0, 1)); q = lambda *l: list(l)
    rev(k, T_, q((0, .088), (.055, .088), (.070, .070)), "gun", n=12, cap0=False, wh=.006); rev(k, T_, q((.06, .046), (.24, .042)), "black", n=8, cap0=False, cap1=False, wh=.003)
    for x in (.082, .118, .154, .190): rev(k, T_, q((x, .044), (x + .005, .060), (x + .021, .060), (x + .026, .044)), "steel", n=12, low=False, wh=.003)
    rev(k, T_, q((.205, .052), (.225, .070), (.40, .128), (.44, .128)), "red", n=14, cap1=False, wh=.007); rev(k, T_, q((.325, .110), (.330, .114), (.375, .128), (.380, .124)), "yellow", n=14, low=False, wh=.003)
    rev(k, T_, q((.430, .136), (.440, .144), (.535, .158), (.545, .150), (.540, .124), (.46, .098)), "steel", n=14, cap0=False, cap1=False, wh=.005); rev(k, T_, q((.45, .112), (.468, .112)), "hole", n=14, cap0=False, wh=.002); rev(k, T_, q((.455, .060), (.488, .055), (.502, .030)), "lamp", n=10, cap0=False, wh=.003)
    K = B.Frame((0, .74, 1.052), (1, 0, 0), V((0, .526, -.10)).normalized(), (0, .2, 1)); k.rect(K, -.13, .13, -.095, .095, .085, "gun", h0=-.03, cut=.03, taper=.02, wh=.010); k.bolts(K, [(x, y_) for x in (-.09, .09) for y_ in (-.055, .055)], r=.012, h=.094)


main("l7-spinne-hand", "hand-spinne/rumpf", build, edge=.020, ao=.22)
