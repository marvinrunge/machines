"""What turns: the ring, the narrow post with the Grunt's eye box before it, and a flange on either side that any weapon hangs on (user 2026-12-31: "seitlich dran montiert und nicht mit so einer Plattform"). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-raketenpanzer")
from rkit import *
X = (1, -1); O = V((-.15, 0, 0)); AX = 3.42; EYE = 3.40


def turret(k):
    k.group("turm", mirror=True); up = (0, 0, 1)
    drum(k, O, up, [(2.05, .80), (2.17, .80), (2.19, .78), (2.19, .60)], "gun", n=20, nh=80, coarse=[(2.05, .80), (2.19, .79), (2.19, .60)]); drum(k, O, up, [(2.17, .66), (2.25, .66), (2.27, .64)], "red", n=16, nh=80, cap1=True, coarse=[(2.17, .66), (2.27, .65)])
    k.bolts(B.Frame(O + V((0, 0, 2.19)), (1, 0, 0), (0, 1, 0), up), [(.73 * math.cos(t), .73 * math.sin(t)) for t in (i * math.pi / 8 + .2 for i in range(16))], r=.028, h=.022)
    # the narrow post of the first model; an axle through its head, a round flange at either end that a gun is bolted to with its side
    L = lambda z, a, b, w: [O + V((x, y, z)) for x, y in ((a, -w), (a, w), (b, w), (b, -w))]; k.loft([L(2.22, .34, -.48, .25), L(3.20, .26, -.40, .22), L(3.72, .22, -.36, .22), L(3.80, .14, -.28, .17)], "gun", cap0=False, wh=.022)
    for s in X: F = B.Frame(O + V((-.06, s * .235, 2.78)), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.rect(F, -.24, .20, -.36, .26, .028, "red", h0=-.03, cut=.05, wh=.010, low=False); k.bolts(F, [(a, b) for a in (-.18, .14) for b in (-.29, .19)], r=.022, h=.046)
    F = B.Frame(O + V((-.44, 0, 2.8)), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); vent(k, F, -.13, .13, -.30, .30, 6, h=.040, mat="steel", w=.03)
    for s in X: drum(k, O + V((.50, s * .13, 2.24)), V((-.30, 0, .92)), [(0, .036), (.97, .036)], "steel", n=6, nh=20); drum(k, O + V((.50, s * .13, 2.24)), up, [(0, .062), (.07, .062)], "gun", n=6, nh=20, cap1=True)      # two stays from the ring to the head
    k.box((O.x + .10, -.19, EYE - .19), (O.x + .36, .19, EYE + .19), "gun", wh=.012); k.box((O.x + .34, -.105, EYE - .105), (O.x + .76, .105, EYE + .105), "gun", wh=.010)      # the arm the Grunt's eye box sits on, which keeps its own size
    for s in X:
        d = (0, s, 0); c = O + V((-.08, 0, AX)); drum(k, c, d, [(.18, .15), (.42, .15)], "steel", n=12, nh=48); drum(k, c, d, [(.20, .22), (.25, .22), (.26, .20), (.26, .14)], "gun", n=12, nh=48, coarse=[(.20, .22), (.26, .21), (.26, .14)]); drum(k, c, d, [(.41, .10), (.41, .27), (.42, .29), (.48, .29), (.49, .28)], "red", n=16, nh=64, cap1=True, coarse=[(.41, .10), (.41, .29), (.49, .29)])
        F = B.Frame(c + V((0, s * .49, 0)), (1, 0, 0), (0, 0, 1), d); disc(k, F, 0, 0, .15, .012, "steel", n=48, low=False, wh=.006); k.bolts(F, [(.215 * math.cos(t), .215 * math.sin(t)) for t in (i * math.pi / 4 for i in range(8))], r=.026, h=.018)
    for x, y, z in ((-.30, .10, 5.10), (-.36, -.12, 4.60)): drum(k, O + V((x, y, 3.70)), up, [(0, .040), (.16, .040), (.165, .012)], "gun", n=6, nh=16); drum(k, O + V((x, y, 3.84)), up, [(0, .012), (z - 3.84, .007)], "gun", n=3, nh=8, cap1=True, wh=0)


def build(k): turret(k)


run("rocket-tank-turret-hand", "turm", build)
