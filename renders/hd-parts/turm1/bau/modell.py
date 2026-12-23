"""Turret 1 (flame thrower): square foot, neck, tank on its rail by hand; pipe and nozzle are the Grunt 2's. extra = the brown tank. -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from turm_teile import *
sq = lambda w, z, c=0.: [Vector((x, y, z)) for x, y in ((w, -w + c), (w, w - c), (w - c, w), (-w + c, w), (-w, w - c), (-w, -w + c), (-w + c, -w), (w - c, -w))]


def build(k):
    k.group("hip"); k.loft([sq(.86, 0, .07), sq(.86, .06, .07), sq(.80, .10, .06)], "black", cap0=False, wh=.012); a, b = sq(.57, .08, .10), sq(.25, .90, .05); k.loft([a, b], "black", cap0=False, wh=.02)
    # the foot's yellow rim, four red sides with a hatch or slats; the corners stay bare metal
    U = B.Frame((0, 0, .09), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for s in range(4):
        q = lambda x, y: [(x, y), (-y, x), (-x, -y), (y, -x)][s]; k.plate(U, [q(.68, -.70), q(.79, -.72), q(.79, .72), q(.68, .70)], .045, "yellow", wh=.012)
        F, w0, w1, h = face(a, b, s * 2); k.plate(F, [(-w0 + .03, -h + .05), (w0 - .03, -h + .05), (w1 - .02, h - .05), (-w1 + .02, h - .05)], .045, "red", wh=.018); k.bolts(F, [(t * (w0 - .11), -h + .12) for t in (1, -1)] + [(t * (w1 - .055), h - .11) for t in (1, -1)], r=.017, h=.062)
        if s % 2: T.slats(k, F, -.19, .19, -.24, .06, 5, h=.075, mat="steel", field="lamp", frame="gun", w=.03); k.rect(F, -.19, .19, -.24, .06, .050, "lamp", h0=0, low=False, wh=.003)
        elif s == 0: T.lamp(k, F, -.09, .09, .14, .18, h=.065, frame="gun", w=.025)
    k.group("body"); a, b = sq(.225, .86, .05), sq(.225, 1.24, .05); k.loft([a, b], "black", cap0=False, wh=.016); [wrap(k, at(a, b, .16), at(a, b, .80), (i,), .03, "red", inset=.02, wh=.010) for i in (0, 2, 4, 6)]; k.tube((0, 0, 1.18), (0, 0, 1.26), .27, "gun", n=16, wh=.012)
    k.group("tank", place=(0, 0, 1.216)); P = [(-1.02, -.10), (.80, -.10), (.80, .10), (-1.02, .10), (-1.10, 0)]; k.loft([[(x, y, z) for x, z in P] for y in (-.27, .27)], "black", wh=.02); [k.plate(B.Frame((0, s * .27, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)), [(-.98, -.07), (.72, -.07), (.72, .07), (-.98, .07)], .025, "red", wh=.010) for s in (1, -1)]
    # the round drum the drawing shows, with rolled hoops; two saddles; a hose from its front into the pipe
    c = lambda x, q, n=18: [Vector((x, math.cos(2 * math.pi * i / n) * q, .57 + math.sin(2 * math.pi * i / n) * q)) for i in range(n)]
    k.loft([c(-1.38, .34), c(-1.30, .43), c(-1.18, .46), c(.56, .46), c(.68, .43), c(.76, .34)], "extra", wh=.014)
    for x in (-1.12, -.42, -.10, .50): k.loft([c(x - .04, .455), c(x - .025, .495), c(x + .025, .495), c(x + .04, .455)], "gun" if x in (-1.12, .50) else "extra", cap0=False, cap1=False, wh=.010)
    k.loft([c(-.78, .468), c(-.62, .468)], "stripe", wh=.004, low=False)
    for x in (-.80, .22): k.loft([[(x + d, y, z) for y, z in ((-.26, 0), (.26, 0), (.40, .30), (.30, .32), (0, .14), (-.30, .32), (-.40, .30))] for d in (-.07, .07)], "steel", wh=.010)
    for x, s in ((.76, 1), (-1.38, -1)):
        F = B.Frame((x, 0, .57), (0, 1, 0), (0, 0, 1), (s, 0, 0)); k.plate(F, [(math.cos(i * math.pi / 9) * .27, math.sin(i * math.pi / 9) * .27) for i in range(18)], .022, "gun", wh=.008); k.bolts(F, [(math.cos(i * math.pi / 3) * .22, math.sin(i * math.pi / 3) * .22) for i in range(6)], r=.018, h=.040)
    k.tube((.77, 0, .57), (.88, 0, .57), .09, "steel", n=12, wh=.01)
    # the collar the Grunt 2's nozzle sits in, and the hose down into it
    k.tube((.70, 0, -.03), (.90, 0, -.03), .30, "gun", n=16, wh=.016); k.tube((.80, 0, -.03), (.86, 0, -.03), .325, "yellow", n=16, wh=.010)
    H = [Vector((.86, 0, .57)), Vector((.98, 0, .56)), Vector((1.06, 0, .48)), Vector((1.07, 0, .37)), Vector((1.03, 0, .27)), Vector((.98, 0, .16))]
    for i in range(5):
        for j in range(2): p, q = H[i].lerp(H[i + 1], j / 2), H[i].lerp(H[i + 1], (j + 1) / 2 + .1); k.tube(p, q, .070 if j else .058, "rubber", n=8, wh=.008)


main("emplacement-turret-1", "turm1", build, ext=.045, dist=.10, ao=.22, edge=.024, look={"extra": ((.27, .165, .105), .42, .2)}, show=(("hip", [(0, 0, 0)]), ("body", [(0, 0, 0)]), ("tank", [(0, 0, 1.216)])))
