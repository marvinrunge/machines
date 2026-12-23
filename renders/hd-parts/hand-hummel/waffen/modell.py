"""The bumblebee's own weapons, each from its place's origin, x forwards: energy cannon (breast), missile box (abdomen, standing on its seat), chin gatling, energy sting. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-hummel")
from hummel import *
q = lambda f, x, n=8: ax8((0, 0, 0), X, f, x, n)
kw = dict(cap0=False, cap1=False)


def kanone(k):
    k.group("kanone", mirror=True); k.mid = V((.6, 0, 0))
    k.loft([q(.40, -.06), q(.44, .02), q(.44, .52), q(.36, .60), q(.27, .60)], "gun", wh=.016, fold=0, **kw); k.loft([q(.43, .30), q(.475, .32), q(.475, .44), q(.43, .46)], "yellow", low=False, wh=.008, **kw)
    k.loft([q(.27, .56), q(.27, 1.66)], "lamp", wh=.004, **kw)
    for p in q(.272, .58): d = V((0, p.y, p.z)).normalized(); k.rect(B.Frame(p, X, X.cross(d), d), 0, 1.08, -.050, .050, .050, "steel", h0=-.02, low=False, wh=.010)
    for x in (.92, 1.28): k.loft([q(.26, x), q(.335, x + .02), q(.335, x + .09), q(.26, x + .11)], "gun", low=False, wh=.010, **kw)
    k.loft([q(.30, 1.58), q(.375, 1.62), q(.375, 1.98), q(.34, 2.04), q(.25, 2.04), q(.235, 1.86)], "gun", wh=.014, fold=0, **kw); k.loft([q(.25, 1.80), q(.25, 1.87)], "lamp", cap0=False, hide=range(8), wh=.002)
    for i in (1, 3, 5, 7): F, a, b, h = face(q(.44, .04), q(.44, .28), i); k.rect(F, -a * .5, a * .5, -h * .5, h * .5, .024, "hole", h0=-.01, low=False, wh=.004)


def rakete(k):
    k.group("rakete"); C = .74; k.mid = V((.1, 0, C)); o = lambda x, hy, hz, c=.12: [V((x, a, C + b)) for a, b in ((hy, -hz + c), (hy, hz - c), (hy - c, hz), (-hy + c, hz), (-hy, hz - c), (-hy, -hz + c), (-hy + c, -hz), (hy - c, -hz))]
    k.loft([o(-.90, .28, .52), o(-.78, .36, .64), o(.92, .36, .64), o(1.0, .33, .61)], "gun", wh=.018, fold=0)
    for x0, x1, mat, h in ((-.68, -.48, "gun", .040), (-.41, .28, "red", .045), (.36, .48, "yellow", .045), (.76, .91, "yellow", .045)): wrap(k, o(x0, .36, .64), o(x1, .36, .64), range(8), h, mat, inset=0, low=False, wh=.012)
    F = B.Frame((1.0, 0, C), Y, Z, X); k.rect(F, -.27, .27, -.54, .54, .012, "hole", h0=-.02, cut=.06, low=False, wh=.003)
    for a in (-.13, .13):
        for b in (-.36, 0, .36): hoop(k, F, a, b, .098, .125, .05, "steel", n=14, low=False, wh=.006); p = F(a, b, .0); k.tube(p, p + X * .15, .088, "red", n=6, r2=.012, cap0=False, wh=.005)
    for s in (1, -1): F = B.Frame((-.065, s * .36, C), X, Z, Y * s); k.rect(F, -.24, .24, -.30, .30, .066, "gun", h0=.03, low=False, wh=.010); louvre(k, F, -.17, .17, -.22, .22, 4, .066, h=.008, w=.02); k.bolts(F, [(a, b) for a in (-.29, .29) for b in (-.40, .40)], r=.030, h=.062)
    e = lambda f, z: [V((f * math.cos(math.pi * (i + .5) / 4), f * math.sin(math.pi * (i + .5) / 4), z)) for i in range(8)]; k.loft([e(.34, -.05), e(.34, .13)], "steel", wh=.012, **kw)


def gatling(k):
    k.group("gatling"); k.mid = V((.7, 0, 0))
    k.loft([q(.33, -.06), q(.37, .02), q(.37, .30), q(.29, .40)], "gun", cap0=False, wh=.014, fold=0); k.loft([q(.365, .10), q(.40, .12), q(.40, .20), q(.365, .22)], "yellow", low=False, wh=.008, **kw)
    for i in range(6): t = math.pi * i / 3; e = V((0, math.cos(t), math.sin(t))) * .19; k.tube(e + X * .36, e + X * 1.50, .066, "steel", n=5, cap0=False, wh=.006); k.loft([[e + V((x, .040 * math.cos(2 * math.pi * j / 10), .040 * math.sin(2 * math.pi * j / 10))) for j in range(10)] for x in (1.49, 1.505)], "hole", cap0=False, low=False, wh=.001)
    for x in (.78, 1.20): k.loft([q(.24, x), q(.295, x + .015), q(.295, x + .10), q(.24, x + .115)], "gun", wh=.010, fold=0)


def stachel(k):
    k.group("stachel", mirror=True); k.mid = V((.8, 0, 0))
    k.loft([q(.50, -.16), q(.50, .22), q(.60, .30), q(.60, .52), q(.50, .60), q(.40, .60)], "gun", wh=.018, fold=0, **kw); k.loft([q(.59, .34), q(.635, .36), q(.635, .46), q(.59, .48)], "steel", low=False, wh=.008, **kw)
    k.loft([q(.40, .56, 12), q(.40, 1.36, 12)], "lamp", wh=.004, **kw)
    for i in range(4):      # four dark claws over the light
        t = math.pi * (i + .5) / 2; d = V((0, math.cos(t), math.sin(t))); F = B.Frame(d * .40 + X * .56, X, X.cross(d), d); k.plate(F, [(-.02, -.20), (-.02, .20), (.26, .15), (.34, .08), (.34, -.08), (.26, -.15)], .10, "gun", h0=-.03, taper=.015, wh=.012); k.bolts(F, [(.09, -.10), (.09, .10)], r=.028, h=.118)
        G = B.Frame(d * .40 + X * 1.38, -X, X.cross(d), d); k.plate(G, [(-.02, -.17), (-.02, .17), (.13, .10), (.22, 0), (.13, -.10)], .070, "gun", h0=-.03, taper=.012, low=False, wh=.010)
    k.loft([q(.43, 1.30, 12), q(.54, 1.36, 12), q(.54, 1.72, 12), q(.48, 1.80, 12), q(.37, 1.80, 12), q(.35, 1.52, 12)], "gun", wh=.016, **kw); k.loft([q(.37, 1.46, 12), q(.37, 1.53, 12)], "lamp", cap0=False, hide=range(12), wh=.002)
    k.loft([q(.535, 1.50, 12), q(.575, 1.52, 12), q(.575, 1.60, 12), q(.535, 1.62, 12)], "yellow", low=False, wh=.008, **kw)


def build(k): kanone(k); rakete(k); gatling(k); stachel(k)


k = B.Kit("administrator-4-boss-weapons-hand", W + "hand-hummel/waffen/bau/"); build(k); k.run(int(sys.argv[sys.argv.index("--") + 1]), ext=.075, dist=.15, ao=.24, edge=.022)
