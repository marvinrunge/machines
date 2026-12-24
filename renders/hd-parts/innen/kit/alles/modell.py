"""The interiors' shared kit, one sheet (interior-kit-hand): floor and ceiling tiles of T metres, column, research terminal, wall light, dome lamp, ventilator, pipe bend, electric box, roof girder. For every building with an interior."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/innen"]; from masse import *
T = 3.6; H = T / 2; WALL = Frame((0, 0, 0), (0, 1, 0), UP, (1, 0, 0))


def tile(k, name, down=False):
    k.group(name); k.g["boden"] = -99; n = DOWN if down else UP; face(k, [(-H, -H, 0), (H, -H, 0), (H, H, 0), (-H, H, 0)], n); return Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), n)


def boden(k, u="", m="extra"):
    e = H - .022; G = dict(cut=.12, **FERN); K = dict(low=False, wh=.012, h0=.0)
    F = tile(k, "boden_a" + u); k.rect(F, -e, e, -e, e, .035, m, **G)
    for s in (1, -1):
        k.rect(F, -1.25, 1.25, *sorted((s * .06, s * 1.45)), .055, m, cut=.10, **K)
        for a in (-1.5, 1.5): bolt(k, F, a, s * .4, .045, .035); bolt(k, F, a, s * 1.5, .045, .035)
    F = tile(k, "boden_b" + u); k.rect(F, -e, -.42, -e, e, .04, m, **G); k.rect(F, .42, e, -e, e, .04, m, **G); k.rect(F, -.38, .38, -e, e, .02, "gun", **FERN)
    for i in range(9): y = -1.52 + i * .38; k.rect(F, -.28, .28, y - .12, y + .12, .045, "steel", **K)
    for a in (-1.55, -.62, .62, 1.55): bolt(k, F, a, -1.55, .045, .04); bolt(k, F, a, 1.55, .045, .04)
    F = tile(k, "boden_c" + u); rahmen(k, F, -1.38, 1.38, -1.38, 1.38, .40, .04, m, h0=-.02, low=False); k.rect(F, -1.38, 1.38, -1.38, 1.38, .006, "hole", **FERN)
    for i in range(14): x = -1.27 + i * .195; k.rect(F, x - .045, x + .045, -1.38, 1.38, .035, "gun", **K)
    for y in (-.69, 0, .69): k.rect(F, -1.38, 1.38, y - .05, y + .05, .03, "gun", **K)
    for a in (-1.58, 0, 1.58):
        for b in (-1.58, 0, 1.58):
            if a or b: bolt(k, F, a, b, .05, .04)
    F = tile(k, "boden_d" + u); k.rect(F, -e, .82, -e, e, .035, m, **G); k.rect(F, .87, e, -e, e, .035, "stripe", **FERN); k.rect(F, -1.4, .45, -1.4, 1.4, .055, m, cut=.1, **K)
    if u: return
    F = tile(k, "decke_a", down=True); k.fine = .8; k.rect(F, -e, -.05, -e, e, .05, "gun", **G); k.rect(F, .05, e, -e, -.05, .05, "gun", **G); k.rect(F, .05, e, .05, e, .05, "rubber", **G); gitter(k, F, .45, 1.4, .45, 1.4, frame="rubber", mat="gun")
    F = tile(k, "decke_b", down=True); k.rect(F, -e, e, -e, e, .04, "gun", **G); rahmen(k, F, -.62, .62, -1.35, 1.35, .20, .11, "rubber", low=False)
    for y in (-.9, 0, .9): k.rect(F, -.58, .58, y - .40, y + .40, .08, "lamp", cut=.08, low=False, wh=.02, h0=.0)
    k.fine = 1.


def pfeiler(k):
    k.group("pfeiler"); c = .20; r = .40; q = [(-r, -r + c), (-r + c, -r), (r - c, -r), (r, -r + c), (r, r - c), (r - c, r), (-r + c, r), (-r, r - c)]; R = lambda z: [V((a, b, z)) for a, b in q]
    k.loft([R(.40), R(10.)], "rubber", cap0=False, cap1=False, wh=.03); b = .56; k.loft([[V((x * m, y * m, z)) for x, y in ((-b, -b), (b, -b), (b, b), (-b, b))] for z, m in ((0, 1), (.62, .82))], "gun", cap0=False, wh=.03)
    for d in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)):
        F = Frame(V(d) * r, UP.cross(V(d)), UP, d); k.rect(F, -.19, .19, .86, 1.40, .035, "stripe", **FERN)
        for i in range(6): z = 1.62 + i * 1.36; k.rect(F, -.15, .15, z, z + 1.16, .035, "gun", cut=.05, **FERN); k.rect(F, -.07, .07, z + .12, z + 1.04, .05, "hole", low=False, wh=.01, h0=.02)


def terminal(k):
    """the labs' research place: middle on the wall, desk 1.4 deep; the screens themselves are the original's (they scroll) and lie in these frames"""
    k.group("terminal", mirror=True); k.fine = 1.7; F = WALL
    k.box((-.3, -.80, .55), (.03, .80, 4.72), "gun", cap0=False, hide=(3,), wh=.03)      # the spine on the wall
    k.loft([[V((0, -.42, z)), V((x, -.42, z)), V((x, .42, z)), V((0, .42, z))] for z, x in ((0, .95), (1.2, .80))], "red", cap0=False, cap1=False, hide=(3,), wh=.03); G = Frame((.95, 0, 0), (0, 1, 0), V((-.15, 0, 1.2)).normalized(), (1, 0, .12)); gitter(k, G, -.24, .24, .34, .90, n=5, h=.07)
    k.solid([(0, -.72, 1.18), (1.42, -.72, 1.18), (1.42, -.72, 1.37), (0, -.72, 1.83), (0, .72, 1.18), (1.42, .72, 1.18), (1.42, .72, 1.37), (0, .72, 1.83)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "gun", hide=(5,), wh=.03)
    k.plate(Frame((0, .72, 0), (1, 0, 0), UP, (0, 1, 0)), [(-.02, 1.10), (1.50, 1.10), (1.50, 1.44), (.10, 1.93), (-.02, 1.93)], .10, "red", wh=.025); k.rect(Frame((1.42, 0, 0), (0, 1, 0), UP, (1, 0, 0)), -.6, .6, 1.21, 1.35, .03, "stripe", **FERN)
    D = Frame((1.42, 0, 1.37), (0, 1, 0), V((-1.42, 0, .46)).normalized(), (.3, 0, 1)); k.rect(D, -.66, .66, .01, .09, .05, "steel", **FERN)
    rahmen(k, F, -.72, .72, 1.95, 3.13, .12, .27, "gun", h0=.0, tief=.04); face(k, [(.045, -.73, 1.8), (.045, .73, 1.8), (.045, .73, 3.15), (.045, -.73, 3.15)], (1, 0, 0), "hole")
    k.rect(F, -.84, .84, 3.13, 4.72, .235, "red", cut=.10, wh=.03); rahmen(k, F, -.70, .70, 3.21, 4.44, .06, .29, "steel", h0=.2, low=False)
    n = V((.866, -.5, 0)); u = V((.5, .866, 0)); W = Frame(V((.08, .835, 0)), u, UP, n); L = 1.41; k.rect(W, -.02, L + .02, 3.12, 4.63, -.03, "gun", h0=-.22, wh=.03); face(k, [W(-.02, 3.12, -.028), W(L + .02, 3.12, -.028), W(L + .02, 4.63, -.028), W(-.02, 4.63, -.028)], n, "hole"); rahmen(k, W, .0, L, 3.16, 4.59, .12, .17, "red", h0=-.05, tief=-.03)
    pipe(k, [(.1, .52, 4.7), (.1, .52, 5.0), (-.25, .52, 5.0)], .075, "gun", n=4, bend=.2, seg=1, cap=(False, False)); k.fine = 1.


def wandlicht(k):
    """the big lit panel, 6.2 by 2.3, middle at the origin"""
    k.group("licht", mirror=True); F = WALL; k.fine = .9; rahmen(k, F, -2.95, 2.95, -.97, .97, .19, .30, "steel", h0=0., tief=.04); face(k, [(.05, -2.96, -.98), (.05, 2.96, -.98), (.05, 2.96, .98), (.05, -2.96, .98)], (1, 0, 0), "hole")
    for y in (0, 1.96):
        for z in (-.64, 0, .64): k.rect(F, y - .90, y + .90, z - .24, z + .24, .13, "lamp", cut=.12, low=False, wh=.05, h0=.03)
    k.rect(F, .91, 1.05, -.97, .97, .20, "gun", h0=.0, wh=.02)
    for y in (0, 1.5, 3.05): bolt(k, F, y, -1.065, .05, .30); bolt(k, F, y, 1.065, .05, .30)
    k.fine = 1.


def kleines(k):
    k.group("kuppel"); k.g["boden"] = -99; n = 8; R = lambda r, z: [V((r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z)) for i in range(n)]
    k.loft([R(.95, .02), R(.95, -.14), R(.70, -.26)], "gun", cap0=False, cap1=False, wh=.03); k.loft([R(.71, -.22), R(.50, -.50)], "glass", cap0=False, wh=.06, soft=lambda i, j: True)
    k.group("luefter"); F = WALL; a, c = 1.34, .46; k.plate(F, [(-a, -a + c), (-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c)], .34, "stripe", h0=-.45, taper=.10, wh=.04)
    X = Frame((.34, 0, 0), (0, 1, 0), UP, (1, 0, 0)); C = lambda r, h: [X(r * math.cos(math.tau * i / 10), r * math.sin(math.tau * i / 10), h) for i in range(10)]; k.loft([C(.98, -.03), C(.94, .12), C(.80, .12), C(.80, .0)], "gun", cap0=False, cap1=False, wh=.03); k.loft([C(.81, -.1), C(.81, .006)], "hole", cap0=False, wh=.004, hide=range(10))
    for i in range(7): b = -.66 + i * .22; w = math.sqrt(max(0, .79 ** 2 - b * b)); k.rect(X, -w, w, b - .06, b + .06, .07, "steel", low=False, wh=.02, h0=0.)
    k.group("bogen"); k.fine = 1.2; k.rect(F, -.52, .52, 1.02, 2.06, .10, "rubber", cut=.12, wh=.025); pipe(k, [(0, 0, 1.54), (.62, 0, 1.54), (.62, 0, -.02)], .29, "gun", n=6, bend=.42, seg=2, cap=(False, False), rings=((0, .45), (1, .75)))
    for y in (-.40, .40): bolt(k, F, y, 1.14, .05, .10); bolt(k, F, y, 1.94, .05, .10)
    k.group("kasten"); k.rect(F, -.48, .48, 0, 1.45, .30, "red", cut=.09, wh=.03); k.rect(F, -.36, .36, .58, 1.32, .33, "gun", low=False, h0=.28, wh=.015); k.rect(F, -.36, .36, .12, .44, .325, "stripe", low=False, h0=.28, wh=.015)
    for y in (-.22, 0, .22): k.rect(F, y - .075, y + .075, 1.02, 1.20, .35, "lamp", low=False, h0=.3, wh=.012)
    for z in (.68, .78, .88): k.rect(F, -.28, .28, z, z + .06, .345, "steel", low=False, h0=.3, wh=.01)
    k.fine = 1.


def traeger(k):
    """a girder under the ceiling, 7.4 long along x, its top at z = 0"""
    k.group("traeger"); k.g["boden"] = -99; L = 3.7; k.box((-L, -.26, -.46), (L, .26, .02), "gun", cap1=False, hide=(1, 3), wh=.03)
    for s in (1, -1):
        F = Frame((0, s * .26, -.22), (1, 0, 0), UP, (0, s, 0))
        for x in (-2.78, -.93, .93, 2.78): k.rect(F, x - .72, x + .72, -.13, .13, .02, "hole", cut=.08, low=False, wh=.01, h0=-.01)
        for x in (-3.5, -1.85, 0, 1.85, 3.5): bolt(k, Frame((0, 0, -.46), (1, 0, 0), (0, 1, 0), DOWN), x, s * .17, .04, 0)


def tor_und_schilder(k):
    """the frame round every shut gate (its black plane at x = 0, 3.3 to each side, 4.5 high), the grey plate with a disc, the lit gauge of the military labs"""
    k.group("portal", mirror=True); a, h, w = 3.30, 4.49, .46; Q = lambda y, z, x: V((x, y, z)); ring = lambda x, o: [Q(a + o, -.03, x), Q(a + o, h + o, x), Q(-.1, h + o, x)]
    for i in range(2): k.loft([[ring(-.6, w)[j], ring(.09, w)[j], ring(.16, w - .09)[j], ring(.16, .05)[j], ring(-.12, .0)[j]] for j in (i, i + 1)], "red", cap0=False, cap1=False, hide=(4,), wh=.03)
    N = Frame((.16, 0, 0), (0, 1, 0), UP, (1, 0, 0)); k.rect(N, a + .10, a + .32, .25, 1.45, .025, "stripe", low=False, h0=-.02, wh=.012)
    for z in (1.75, 2.9, 4.1): bolt(k, N, a + .21, z, .05, 0)
    for y in (.0, 1.1, 2.2): bolt(k, N, y, h + .21, .05, 0)
    k.group("scheibe"); F = WALL; k.rect(F, -.8, .8, -.8, .8, .08, "gun", cut=.10, wh=.03); X = Frame((.08, 0, 0), (0, 1, 0), UP, (1, 0, 0)); C = lambda r, z: [X(r * 1.12 * math.cos(math.tau * i / 24), r * .9 * math.sin(math.tau * i / 24), z) for i in range(24)]; k.loft([C(.40, -.02), C(.38, .06), C(.27, .06), C(.24, .0)], "steel", cap0=False, cap1=False, low=False, wh=.012); k.loft([C(.25, -.05), C(.25, .012)], "black", cap0=False, low=False, wh=.004)
    for y in (-.62, .62):
        for z in (-.62, .62): bolt(k, F, y, z, .045, .08)
    k.group("anzeige"); k.rect(F, -.42, .42, -.95, .95, .07, "gun", cut=.12, wh=.02); X = Frame((.07, 0, 0), (0, 1, 0), UP, (1, 0, 0))
    for z, hh in ((.60, .22), (-.62, .19)): rahmen(k, X, -.26, .26, z - hh, z + hh, .07, .05, "steel", low=False, wh=.02); k.rect(X, -.26, .26, z - hh, z + hh, .03, "screen", cut=.09, low=False, wh=.03, h0=-.01)
    k.tube(X(0, -.36, .03), X(0, .32, .03), .035, "steel", low=False, wh=.005)
    for z in (-.14, .08): k.tube(X(-.27, z, .03), X(.27, z, .03), .035, "steel", low=False, wh=.005)


def schmelze(k):
    """the smelters' furnace: its wall at x = 0 (7 wide, 7.4 high), the mouth, the hexagon collar, the hood wheel over it, the two pale props; and the ribbed wall beside it, 3.6 wide"""
    k.group("ofen", mirror=True); F = WALL; a, u, o = 1.12, 2.22, 4.09; r = lambda y0, y1, z0, z1: [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]; W = 3.52; flat = lambda G, q, mat="black", share=1.: leib(k, [G(y, z) for y, z in q], G.n, mat, share=share); mouth = Frame((-1.3, 0, 0), (0, 1, 0), UP, (1, 0, 0))
    flat(F, r(-.1, W, -.03, u)); flat(F, r(-.1, W, o, 7.42)); flat(F, r(a, W, u, o)); flat(mouth, r(-.1, a, u, o), "hole")
    for q, n in (([(0, a, u), (-1.3, a, u), (-1.3, a, o), (0, a, o)], (0, -1, 0)), ([(0, -.1, u), (0, a, u), (-1.3, a, u), (-1.3, -.1, u)], UP), ([(0, -.1, o), (0, a, o), (-1.3, a, o), (-1.3, -.1, o)], DOWN)): leib(k, [V(p) for p in q], n, "gun", share=.8)
    for i in range(4): z = u + .23 + i * .45; k.rect(mouth, -.98, .98, z - .13, z + .16, .06, "lamp", cut=.06, low=False, wh=.03, h0=.0)      # the glow behind the bars
    sechs = lambda x, z, r, t=0.: [V((x, r * math.sin(math.tau * (i + t) / 6), z + r * math.cos(math.tau * (i + t) / 6))) for i in range(6)]
    k.loft([sechs(0, 3.16, 2.03), sechs(.50, 3.16, 1.96), sechs(.59, 3.16, 1.86), sechs(.59, 3.16, 1.36), sechs(.02, 3.16, 1.26)], "gun", cap0=False, cap1=False, wh=.04)      # the collar
    X = Frame((.59, 0, 3.16), (0, 1, 0), UP, (1, 0, 0))
    for i in range(6): w = math.tau * (i + .5) / 6; bolt(k, X, 1.40 * math.sin(w), 1.40 * math.cos(w), .07, 0)
    k.loft([sechs(.50, 5.14, 1.98, .5), sechs(1.13, 5.14, 1.98, .5), sechs(1.22, 5.14, 1.86, .5), sechs(1.22, 5.14, .92, .5), sechs(.96, 5.14, .84, .5)], "gun", cap0=True, cap1=False, wh=.04); k.loft([sechs(.8, 5.14, .85, .5), sechs(.97, 5.14, .85, .5)], "black", cap0=False, hide=range(6), wh=.01)      # the wheel
    X = Frame((1.22, 0, 5.14), (0, 1, 0), UP, (1, 0, 0))
    for i in range(6): w = math.tau * i / 6; c, s = math.sin(w), math.cos(w); G = Frame(X(1.38 * c, 1.38 * s), (0, s, -c), (0, c, s), (1, 0, 0)); k.rect(G, -.42, .42, -.20, .20, .035, "gun", cut=.08, **FERN); k.rect(G, -.30, .30, -.05, .05, .045, "hole", low=False, wh=.01)
    for i in range(5): b = -.5 + i * .25; k.rect(Frame((.97, 0, 5.14), (0, 1, 0), UP, (1, 0, 0)), -.62 + abs(b) * .3, .62 - abs(b) * .3, b - .07, b + .06, .06, "steel", low=False, wh=.02)
    for y0, y1, z0, z1 in ((-1.55, 1.55, .3, 1.15), (1.65, 3.4, .3, 2.05), (2.12, 3.4, 2.2, 4.1), (2.12, 3.4, 4.2, 7.3), (-2.0, 2.0, 6.75, 7.32)): k.rect(F, y0, y1, z0, z1, .06, "gun", cut=.10, low=False, wh=.03); bolt(k, F, y1 - .22, z1 - .22, .05, .06); bolt(k, F, y1 - .22, z0 + .22, .05, .06)
    for z in (4.55, 5.15, 5.75, 6.35): k.rect(F, 2.45, 3.1, z, z + .28, .10, "gun", cut=.06, low=False, wh=.02)
    k.rect(F, 1.95, 3.35, 2.75, 3.55, .10, "steel", cut=.08, low=False, wh=.02); k.rect(F, 2.1, 3.2, 2.9, 3.4, .12, "black", cut=.05, low=False, wh=.02)
    k.fine = .8; k.tube((.46, 1.05, -1.72), (.46, 1.05, 8.72), .24, "steel", n=6, cap0=False, cap1=False, wh=.03)      # a prop
    for z in (.35, 2.4, 5.0, 7.0): k.tube((.46, 1.05, z - .09), (.46, 1.05, z + .09), .27, "gun", n=6, low=False, wh=.02)
    k.fine = 1.; k.group("rippwand"); flat(F, r(-1.8, 1.8, -.03, 7.42), "gun"); k.rect(F, -1.8, 1.8, -.03, .30, .10, "gun", h0=-.02, hide=(1, 3), wh=.03); k.rect(F, -1.8, 1.8, 7.05, 7.42, .10, "gun", h0=-.02, hide=(1, 3), wh=.03)
    for i in range(7): y = -1.5 + i * .5; k.tube((.02, y, .5), (.02, y, 6.85), .15, "gun" if i % 3 else "black", n=16, low=False, wh=.02); i % 2 and k.rect(F, y - .22, y + .22, 2.6 + .5 * (i % 4), 3.0 + .5 * (i % 4), .20, "gun", cut=.05, low=False, wh=.02)


def build(k):
    k.stripe = ((1, 1, 1), .34); boden(k); boden(k, "_n", "rubber"); pfeiler(k); terminal(k); wandlicht(k); kleines(k); traeger(k); tor_und_schilder(k); schmelze(k)


main("interior-kit-hand", "innen/kit/alles", build)
