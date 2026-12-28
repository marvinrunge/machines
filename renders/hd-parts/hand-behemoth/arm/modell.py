"""The Behemoths' arms by hand, in the Behemoth 4's size (the Behemoth 5's are 1.315 times as large). The shoulder is a drum that rides on the upright rail and turns round it;
the elbow a drum across the arm. arme.py makes the four uppers and lowers with their own offsets out of one. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-behemoth")
from beh_kit import *
from arm_kit import flank, top
EX, ER, EW = 3.487, .385, .39; WX, WR, WW = 2.965, .27, .29


def grillpill(k, S, l, h, n=3, mat="yellow"):
    """the original's dark oval with its three glowing bars, as real relief"""
    c = h * .8; k.rect(S, -l, l, -h, h, .026, "gun", cut=c, low=False, wh=.012); k.rect(S, -l * .90, l * .90, -h * .82, h * .82, .030, "hole", h0=.0, cut=c * .85, low=False, wh=.004); p = 1.44 * h / n
    for i in range(n): b = -h * .72 + p * (i + .5); e = l * (.80 if abs(b) < h * .3 else .60); k.rect(S, -e, e, b - p * .33, b + p * .33, .048, mat, h0=.0, cut=p * .16, low=False, wh=.012)


def build(k):
    k.group("upper"); ring = lambda r, z: [V((math.cos(math.pi * i / 7) * r, math.sin(math.pi * i / 7) * r, z)) for i in range(14)]
    k.loft([ring(.43, -.70), ring(.47, -.66), ring(.47, .66), ring(.43, .70)], "black", wh=.018)
    for z in (-.50, .30): k.loft([ring(.47, z), ring(.520, z + .06), ring(.520, z + .14), ring(.47, z + .20)], "red", cap0=False, cap1=False, wh=.012)
    for s in (1, -1): F = B.Frame((0, 0, s * .70), (1, 0, 0), (0, 1, 0), (0, 0, s)); disc(k, F, 0, 0, .385, .045, "steel", n=14, low=False, wh=.012); k.bolts(F, [(math.cos(i * math.pi / 4) * .32, math.sin(i * math.pi / 4) * .32) for i in range(8)], r=.028, h=.070)
    x0, x1 = .20, EX - ER * .55; a, b = sec(x0, 0, 0, .40, .44, .14), sec(x1, 0, 0, .305, .325, .10); k.loft([a, b], "black", cap0=False, cap1=False, wh=.022); f = lambda x: (x - x0) / (x1 - x0); e0 = f(EX - ER - .04); f0 = f(.58)
    wrap(k, at(a, b, f(.40)), at(a, b, f0 - .008), range(8), .060, "gun", inset=0, wh=.014); f1 = e0 - .20; wrap(k, at(a, b, f0 + .010), at(a, b, f1), (5, 6, 7, 0, 1), .050, "red", inset=0, wh=.018); wrap(k, at(a, b, f0 + .010), at(a, b, f1), (2, 3, 4), .030, "gun", inset=.01, low=False, wh=.012)
    wrap(k, at(a, b, f1 + .030), at(a, b, f1 + .110), range(8), .036, "yellow", inset=0, low=False, wh=.012); wrap(k, at(a, b, f1 + .14), at(a, b, e0 - .004), range(8), .058, "gun", inset=0, wh=.014)
    for s in (1, -1): S, l, h = flank(a, b, f0 + .09, f1 - .08, s, .70); S = B.Frame(S.o + S.n * .045, S.u, S.v, S.n); grillpill(k, S, l * .82, h, mat="lamp")
    S, l = top(a, b, f0 + .06, f1 - .05); k.bolts(S, [(x, y * .15) for x in (-l, l) for y in (1, -1)], r=.028, h=.070); k.rect(S, -l * .5, l * .5, -.085, .085, .068, "black", cut=.03, wh=.010, low=False)
    drum(k, EX, -EW, EW, 0, ER, "black", n=14, cap="steel", h=.045)

    k.group("lower"); g = ER + .035; x1 = WX - WR - .05; k.loft([sec(0, 0, 0, .27, ER * .60, .04), sec(g + .06, 0, 0, .27, ER * .74, .04)], "steel", cap0=False, cap1=False, wh=.016); a, b = sec(g, 0, 0, .355, .37, .115), sec(x1, 0, 0, .235, .25, .08)
    k.loft([a, b, sec(WX, 0, 0, WW * .70, WR * .70, .04)], "black", cap1=False, wh=.020); wrap(k, at(a, b, 0), at(a, b, .10), range(8), .050, "gun", inset=0, wh=.014); wrap(k, at(a, b, .13), at(a, b, .74), (5, 6, 7, 0, 1), .046, "red", inset=0, wh=.018); wrap(k, at(a, b, .13), at(a, b, .74), (2, 3, 4), .028, "gun", inset=.01, low=False, wh=.012)
    wrap(k, at(a, b, .775), at(a, b, .865), range(8), .034, "yellow", inset=0, low=False, wh=.012); wrap(k, at(a, b, .90), at(a, b, 1.), range(8), .050, "gun", inset=0, wh=.012)
    for s in (1, -1): S, l, h = flank(a, b, .20, .67, s, .72); S = B.Frame(S.o + S.n * .042, S.u, S.v, S.n); grillpill(k, S, l * .92, h)
    S, l = top(a, b, .18, .70); k.bolts(S, [(x, y * .12) for x in (-l, l) for y in (1, -1)], r=.024, h=.066)
    drum(k, WX, -WW, WW, 0, WR, "black", n=12, cap="steel", rim=.04, h=.035)
    for g_, up in (("clawT", 1), ("clawB", -1)):
        k.group(g_); finger(k, [(0, .06, .22, .16, 35), (.42, .33, .36, .20, 30), (.98, .52, .36, .19, 3), (1.58, .42, .27, .13, -20), (2.18, .13, .10, .035, -32)], up, teeth=[(1.12, .38, .20, .15), (1.44, .345, .18, .14)])


main("constructor-behemoth-arm-hand", "hand-behemoth/arm", build, edge=.028, ao=.34)
