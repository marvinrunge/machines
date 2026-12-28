"""The Manta walker's own weapons, each on its mount's origin (the rim's plane) and pointing forwards: heavy long cannon (breech, barrel), launcher box (foot, box), small twin turret (dome, barrels). -- <size>"""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/rad", "C:/Projekte/machines/renders/hd-parts/hand-manta"]
from grunt_kit import *
from mteile import *
O = lambda x, r, z=0., sq=1.: [V((x, r * a, z + r * b)) for a, b in ((-.42, -1), (.42, -1), (1, -.42), (1, .42), (.42, 1), (-.42, 1), (-1, .42), (-1, -.42))]      # eight corners round the x axis
Z = lambda r, z, n=8, x=0.: [V((x + r / math.cos(math.pi / n) * math.cos(math.pi / n + i * 2 * math.pi / n), r / math.cos(math.pi / n) * math.sin(math.pi / n + i * 2 * math.pi / n), z)) for i in range(n)]


def cannon(k):
    k.group("kanone_fuss", mirror=True); R = [O(-.03, .50), O(.10, .52), O(.70, .47), O(.90, .37)]; k.loft(R, "black", cap0=False, wh=.022, fold=1.2); k.mid = V((.4, 0, 0))
    wrap(k, at(R[1], R[2], .06), at(R[1], R[2], .94), (2, 3, 4, 5, 6), .035, "gun", inset=.012, wh=.014)
    k.loft([[V((x, y, z)) for y, z in ((-.15, .44), (.15, .44), (.11, h), (-.11, h))] for x, h in ((.02, .60), (.50, .655), (.60, .60))], "gun", wh=.014); k.loft([[V((x, y, z)) for y, z in ((-.125, .50), (.125, .50), (.095, h), (-.095, h))] for x, h in ((.50, .672), (.62, .622))], "yellow", wh=.010, low=False)
    k.loft([O(.86, .35), O(.88, .43), O(1.00, .43), O(1.02, .33)], "yellow", cap0=False, cap1=False, wh=.012)
    k.group("kanone", mirror=True); a, b, c = .315, .255, .235
    k.loft([O(.70, a), O(1.42, a), O(1.46, b), O(2.66, c), O(2.69, .295), O(3.30, .285), O(3.30, .175), O(2.95, .165)], "gun", cap0=False, cap1=False, wh=.014, fold=.6); k.loft([O(2.93, .18), O(3.02, .18)], "hole", cap0=False, wh=.003)
    for x, r in ((1.36, .365), (2.05, .300)): k.loft([O(x - .01, r - .07), O(x, r), O(x + .10, r), O(x + .11, r - .07)], "yellow", cap0=False, cap1=False, wh=.010)
    k.mid = V((2.0, 0, 0)); wrap(k, O(1.52, .254), O(2.01, .246), range(8), .022, "black", inset=.012, wh=.010, low=False); wrap(k, O(2.20, .243), O(2.64, .236), range(8), .022, "black", inset=.012, wh=.010, low=False)
    for s in (1, -1):
        F = B.Frame((3.0, s * .290, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); [k.plate(F, [(x - .032, -.12), (x + .032, -.12), (x + .032, .12), (x - .032, .12)], .012, "hole", low=False, wh=.003) for x in (-.13, 0, .13)]
    k.box((2.98, -.07, .27), (3.22, .07, .37), "gun", wh=.010)


def launcher(k):
    k.group("werfer_fuss"); k.loft([Z(.47, -.04), Z(.47, .10), Z(.27, .19), Z(.25, .40)], "gun", cap0=False, wh=.014, fold=1.)
    for s in (1, -1): k.loft([[V((x, y, z)) for x, z in ((-.20, .30), (.20, .30), (.15, .74), (-.15, .74))] for y in (s * .20, s * .31)], "gun", wh=.012)
    k.loft([Z(.41, .172), Z(.36, .19)], "yellow", cap0=False, low=False, wh=.005)
    k.group("werfer", mirror=True); w = .74; P = lambda x, g=1., d=0.: [V((x, y * g, .10 + (z - .10) * g + d)) for y, z in ((-w + .13, -.32), (w - .13, -.32), (w, -.19), (w, .39), (w - .13, .52), (-w + .13, .52), (-w, .39), (-w, -.19))]
    R = [P(-.78, .90), P(-.70), P(.58), P(.66, .985)]; k.loft(R, "black", cap1=False, wh=.022, fold=1.); k.mid = V((0, 0, .1)); up = (1, 2, 3, 4, 5, 6, 7)
    wrap(k, at(R[1], R[2], .02), at(R[1], R[2], .76), (2, 3, 4, 5, 6), .045, "red", inset=.012, wh=.016); wrap(k, at(R[1], R[2], .02), at(R[1], R[2], .76), (0,), .03, "gun", inset=.02, wh=.012, low=False); wrap(k, at(R[1], R[2], .775), at(R[1], R[2], .90), range(8), .055, "yellow", inset=.008, wh=.012)
    k.loft([P(.56, 1.04), P(.70, 1.04), P(.70, .90), P(.60, .88)], "gun", cap0=False, cap1=False, wh=.012); k.loft([P(.56, .92), P(.615, .92)], "hole", cap0=False, wh=.004)
    F = B.Frame((.615, 0, .10), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    for i in range(4):
        for j in (-1, 1): a, b = -.465 + .31 * i, j * .165; hoop(k, F, a, b, .112, .140, .055, "steel", n=16, low=False, wh=.006); disc(k, F, a, b, .100, .075, "gun", h0=.0, n=12, r1=.035, wh=.012, low=False)
    F = B.Frame((-.2, 0, .52), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for s in (1, -1): vent(k, F, -.36, -.08, *sorted((s * .16, s * .48)), 3, h=.085, mat="steel", w=.025); k.bolts(F, [(.36, s * .52), (-.42, s * .54)], r=.024, h=.062)
    for s in (1, -1): F2 = B.Frame((-.1, s * w, .10), (1, 0, 0), (0, 0, 1), (0, s, 0)); [k.plate(F2, [(x, -.10), (x + .05, -.10), (x + .09, .12), (x + .04, .12)], .052, "hole", h0=.0, low=False, wh=.003) for x in (.0, .11, .22)]
    F3 = B.Frame((-.78, 0, .10), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); vent(k, F3, -.40, .40, -.20, .20, 4, h=.07, mat="steel", w=.04)


def turret(k):
    k.group("turm", mirror=True); k.loft([Z(.72, -.02, 12), Z(.72, .05, 12), Z(.64, .08, 12)], "gun", cap0=False, wh=.014, fold=1.)
    R = [Z(.56, .07), Z(.60, .16), Z(.56, .34), Z(.36, .54)]; k.loft(R, "black", cap0=False, wh=.02, fold=1.); k.mid = V((0, 0, .3)); s7 = (0, 1, 2, 3, 4, 5, 6)      # side 7 looks forwards: there the barrels come out
    wrap(k, at(R[1], R[2], .02), R[2], s7, .040, "red", inset=.010, wh=.014); wrap(k, at(R[2], R[3], .02), at(R[2], R[3], .96), range(8), .040, "red", inset=.010, wh=.014)
    F = B.Frame((0, 0, .54), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.plate(F, [(p.x * .86, p.y * .86) for p in Z(.36, 0)], .030, "black", wh=.010, low=False)
    for s in (1, -1): k.rect(F, -.17, .13, *sorted((s * .03, s * .25)), .050, "red", h0=0, cut=.05, wh=.010, low=False)
    k.loft([[V((x, y, z)) for y, z in ((-.27 * g, .12), (.27 * g, .12), (.27 * g, .33), (.22 * g, .42), (-.22 * g, .42), (-.27 * g, .33))] for x, g in ((.36, 1.), (.60, 1.), (.66, .92))], "gun", cap0=False, wh=.012)
    k.group("turm_rohre", mirror=True); T8 = lambda x, r, y: [V((x, y + r * math.cos(math.pi / 3 * i), r * math.sin(math.pi / 3 * i))) for i in range(6)]
    for s in (1, -1):
        y = s * .15; k.loft([T8(.12, .090, y), T8(.42, .085, y), T8(.44, .058, y), T8(1.02, .054, y), T8(1.03, .076, y), T8(1.27, .076, y), T8(1.27, .050, y), T8(1.16, .040, y)], "gun", cap0=False, cap1=False, wh=.007, fold=.5); k.loft([T8(1.15, .045, y), T8(1.18, .045, y)], "hole", cap0=False, wh=.002); k.loft([T8(.38, .088, y), T8(.39, .094, y), T8(.44, .094, y), T8(.45, .088, y)], "yellow", cap0=False, cap1=False, low=False, wh=.004)
        for q in (.0, math.pi / 2): u = V((0, math.cos(q), math.sin(q))); k.rect(B.Frame(V((1.13, y, 0)) + u * .066, (1, 0, 0), V((0, -math.sin(q), math.cos(q))), u), -.05, .05, -.018, .018, .008, "hole", low=False, wh=.002)


def build(k): cannon(k); launcher(k); turret(k)


if __name__ == "__main__": main("aggressor-7-manta-weapon-hand", "hand-manta/waffen", build, edge=.022, ao=.22)
