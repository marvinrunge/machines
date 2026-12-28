"""Commander 7: the small automatic guns: werfer (eight rockets, for auto1 and auto2), schnell (a six barrelled gun, for auto3). z or x 0 = the collar's face. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-commander7")
from c7 import *


def werfer(k):
    k.group("werfer", mirror=True); k.mid = V((0, 0, .5)); col(k, B.Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), .40, -.02, .16, cap=False, wh=.016)
    c = .14; R = lambda x, y, z0, z1: [V(p) for p in ((x, -y, z0 + c), (x, -y + c, z0), (x, y - c, z0), (x, y, z0 + c), (x, y, z1 - c), (x, y - c, z1), (x, -y + c, z1), (x, -y, z1 - c))]
    a, b = R(-.78, .62, .16, .98), R(.80, .67, .12, 1.04); k.loft([R(-.92, .50, .26, .88), a, b], "black", wh=.022); lo, hi = at(a, b, .03), at(a, b, .90)
    for g in ((4, 5, 6), (3,), (7,)): wrap(k, lo, hi, g, .04, "red", inset=.012, wh=.018, low=len(g) > 1)
    # the frame round the mouth, eight red rocket heads in their tubes
    O = R(.78, .73, .06, 1.10); I = [V((p.x, p.y * .84, .58 + (p.z - .58) * .78)) for p in O]; d = V((.14, 0, 0)); k.mid = V((.86, 0, .58)); torus(k, [O, [p + d for p in O], [p + d for p in I], I], "red", hide=(3,), wh=.016)
    F = B.Frame((.83, 0, .58), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(F, -.62, .62, -.42, .42, .010, "gun", h0=-.02, wh=.004)
    for i in range(4):
        for j in (-1, 1): p = (-.411 + .274 * i, j * .19); k.tube(F(*p, 0), F(*p, .045), .135, "steel", n=20, low=False, wh=.010); k.tube(F(*p, 0), F(*p, .050), .112, "hole", n=20, low=False, wh=.004); k.tube(F(*p, 0), F(*p, .075), .092, "red", n=16, r2=.062, low=False, wh=.02)
    Bk = B.Frame((-.92, 0, .57), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); T.slats(k, Bk, -.35, .35, -.20, .20, 4, h=.05, mat="steel", low=False)


def schnell(k):
    k.group("schnell"); k.mid = V((.2, 0, 0)); r = lambda x, q: [V((x, a, b)) for a, b in okt(q)]
    L = [r(-.02, .24), r(.10, .27), r(.40, .27), r(.50, .19)]; k.loft(L, "gun", cap0=False, wh=.018); wrap(k, at(L[1], L[2], .1), at(L[1], L[2], .9), range(8), .025, "red", inset=0, wh=.012)
    k.box((.02, -.12, .22), (.42, .12, .36), "yellow", wh=.016)
    for i in range(6): t = i * math.pi / 3; y, z = .115 * math.cos(t), .115 * math.sin(t); k.tube((.46, y, z), (1.34, y, z), .050, "steel", n=5, cap0=False, wh=.008); k.tube((1.335, y, z), (1.345, y, z), .030, "hole", n=10, low=False, wh=.002)
    for x in (.74, 1.16): k.tube((x, 0, 0), (x + .09, 0, 0), .185, "gun", n=8, wh=.012)


def build(k): k.stripe = ((1, 1, 1), .14); werfer(k); schnell(k)


main("administrator-7-commander-autos-hand", FAMILY + "autos", build, edge=.030, ao=.30, ext=.06, dist=.14)
