"""Geo Locator 1 by hand: hips (octagon the legs plug into), head (crystal), and its one-sided part: right (camera and scanner horn). The blades: klinge. x forward, y right. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
from turm_teile import ring


def rev(k, F, prof, mat, n=16, **kw):
    """rings (h, r) round the normal of a frame"""
    k.loft([[F(math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, h) for i in range(n)] for h, r in prof], mat, **kw)


def axis(o, d, up=(1, 0, 0)):
    d = V(d).normalized(); u = (V(up) - d * V(up).dot(d)).normalized(); return B.Frame(o, u, d.cross(u), d)


def build(k):
    # ---- hips: flats at 0, 45, 90 ... degrees, six of them for the legs
    k.group("hips", mirror=True); R = [ring(.15, -.40), ring(.40, -.21), ring(.44, -.01), ring(.425, .075), ring(.33, .13)]; k.loft(R, "black", wh=.014)
    for sd in ((0, 1, 2), (4, 5, 6)): wrap(k, at(R[0], R[1], .10), at(R[0], R[1], .97), sd, .026, "red", inset=.012, wh=.010)
    wrap(k, R[2], R[3], range(8), .026, "yellow", inset=.006, wh=.010)
    for i in range(8):
        a = math.radians(45 * (i + 1)); d = V((math.cos(a), math.sin(a), 0)); F = B.Frame(d * .425 + V((0, 0, -.11)), (-d.y, d.x, 0), (d.x * .19, d.y * .19, 1), d)
        if i in (3, 7): k.rect(F, -.145, .145, -.082, .078, .030, "gun", cut=.03, low=False, wh=.008); k.rect(F, -.085, .085, -.036, .036, .040, "lamp", h0=0, cut=.012, low=False, wh=.006); k.bolts(F, [(s * .118, 0) for s in (1, -1)], r=.012, h=.038)
        else: hoop(k, F, 0, 0, .100, .155, .040, "gun", n=16, low=False, wh=.008); disc(k, F, 0, 0, .10, .010, "hole", n=16, low=False, wh=.002)
    k.loft([ring(.30, .12), ring(.30, .19)], "gun", cap0=False, cap1=False, wh=.006)

    # ---- head
    k.group("head", mirror=True); m = lambda p: V((p[0], -p[1], p[2])); g = lambda p, q, f: V(p).lerp(V(q), f)
    B0, B1, B2, T_, N, U1, U2, R1, R2 = (V(p) for p in ((.42, .18, -.08), (0, .50, -.08), (-.44, .18, -.08), (-.03, 1.0, .27), (-.55, .18, .24), (.22, .65, .45), (-.27, .65, .44), (.44, .18, .56), (-.30, .18, .60)))
    k.hull([q for p in (B0, B1, B2, T_, N, U1, U2, R1, R2) for q in (p, m(p))], "black", wh=.016); c, e = .30, .345; h = .032; kw = dict(wh=.012)
    for f in (lambda p: V(p), m):
        S = lambda *F_: [[f(p) for p in q] for q in F_]; t = lambda p, q=e: g(T_, p, q)
        ro = [B0, U1, U2, N, B2, B1]; k.skin(S(*[(T_, t(ro[i], c), t(ro[(i + 1) % 6], c)) for i in range(6)]), h, "yellow", inset=.010, **kw)      # the tip
        k.skin(S((t(B0), B0, U1, t(U1)), (B0, R1, U1)), h, "red", inset=.014, **kw)                                                           # cheek beside the eyes
        k.skin(S((R1, U1, R2), (R2, U1, U2), (t(U1), U1, U2, t(U2))), h, "red", inset=.014, **kw)                                             # roof
        k.skin(S((R2, N, U2), (t(U2), U2, N, t(N))), h, "gun", inset=.014, **kw)                                                              # back
        k.skin(S((t(N), N, B2, t(B2))), h, "red", inset=.014, **kw); k.skin(S((t(B1), B1, B0, t(B0))), h, "gun", inset=.014, **kw); k.skin(S((t(B1), B1, B2, t(B2))), h, "gun", inset=.014, **kw)
        # slats in the back's dark plate, bolts and vents in the cheek
        n = (N - U2).cross(T_ - U2); n = n if n.x < 0 else -n; o = g(g(N, U2, .5), T_, .30); u = (T_ - g(N, U2, .5)).normalized(); v = n.normalized().cross(u); v = v if v.z > 0 else -v; F = B.Frame(f(o), f(u), f(v), f(n)); T.slats(k, F, -.115, .125, -.085, .055, 4, h=.062, mat="steel")
        n = (U1 - B0).cross(T_ - B0); n = n if n.x > 0 else -n; o = g(g(B0, U1, .52), T_, .36); u = (T_ - g(B0, U1, .52)).normalized(); F = B.Frame(f(o), f(u), f(n.normalized().cross(u)), f(n))
        for i in range(3): x = -.02 + i * .075; k.rect(F, x, x + .036, -.10, .10, .038, "hole", h0=.01, low=False, wh=.003)
        k.bolts(F, [(.24, .06), (.24, -.06), (-.09, .15), (-.09, -.15)], r=.013, h=.042)
    F = B.Frame(((R1.x + R2.x) / 2, 0, (R1.z + R2.z) / 2), (R1 - R2).normalized(), (0, 1, 0), (0, 0, 1)); k.rect(F, -.355, .355, -.165, .165, .040, "gun", wh=.012)      # the spine with its grille
    k.rect(F, .225, .325, -.145, .145, .052, "yellow", low=False, wh=.008); T.slats(k, F, -.30, .19, -.125, .125, 5, h=.075, mat="steel")
    o = g(N, R2, .5); o.y = 0; F = B.Frame(o, (0, 1, 0), (R2 - N).normalized(), (-1, 0, .5)); k.rect(F, -.165, .165, -.20, .20, .034, "yellow", wh=.010); k.rect(F, -.10, .10, -.10, .10, .044, "gun", cut=.03, low=False, wh=.008); k.rect(F, -.062, .062, -.05, .05, .054, "lamp", h0=0, cut=.015, low=False, wh=.006)

    # ---- right: a small camera on the roof's front corner, the scanner horn at the tip
    k.group("right"); F = axis((.13, .43, .52), (0, 0, 1)); rev(k, F, [(-.06, .085), (.02, .085), (.035, .055), (.085, .055)], "gun", n=12, cap0=False, wh=.006)
    d = V((1, .10, .10)).normalized(); F = axis((.02, .42, .70), d, (0, 0, 1)); box = lambda x, a, b, c=.03: [F(q, p, x) for p, q in ((-a, -b + c), (-a, b - c), (-a + c, b), (a - c, b), (a, b - c), (a, -b + c), (a - c, -b), (-a + c, -b))]
    k.loft([box(-.05, .10, .075), box(.02, .155, .12), box(.36, .155, .12)], "red", wh=.012); k.loft([box(.33, .163, .128), box(.41, .163, .128), box(.41, .132, .098), box(.355, .132, .098)], "gun", cap0=False, cap1=False, wh=.008); k.loft([box(.345, .14, .105), box(.362, .14, .105)], "hole", cap0=False, wh=.002)
    rev(k, F, [(.35, .092), (.43, .092), (.44, .080), (.435, .060), (.39, .055)], "steel", cap0=False, cap1=False, wh=.005); rev(k, F, [(.35, .068), (.395, .064), (.412, .034)], "lamp", n=16, cap0=False, wh=.004)
    k.loft([box(.205, .162, .127), box(.285, .162, .127)], "yellow", low=False, wh=.005)
    H = axis((-.03, .90, .245), (.02, 1, -.13), (0, 0, 1)); rev(k, H, [(0, .105), (.115, .105), (.13, .085)], "gun", n=14, cap0=False, wh=.007); rev(k, H, [(.12, .050), (.36, .044)], "black", n=10, cap0=False, cap1=False, wh=.004)
    for x in (.17, .235, .30): rev(k, H, [(x, .050), (x + .006, .064), (x + .030, .064), (x + .036, .050)], "steel", n=10, cap0=False, cap1=False, wh=.004)
    rev(k, H, [(.345, .062), (.36, .078), (.60, .150), (.66, .150)], "red", cap1=False, wh=.008); rev(k, H, [(.645, .160), (.655, .168), (.76, .180), (.77, .170), (.765, .142), (.67, .115)], "steel", cap0=False, cap1=False, wh=.006)
    rev(k, H, [(.66, .13), (.682, .13)], "hole", cap0=False, wh=.002); rev(k, H, [(.67, .072), (.71, .066), (.728, .036)], "lamp", n=12, cap0=False, wh=.004); rev(k, H, [(.67, .090), (.705, .090), (.705, .070)], "gun", n=12, cap0=False, cap1=False, low=False, wh=.004)


main("geo-locator-1-hand", "hand-geo1/rumpf", build, edge=.018, ao=.20)
