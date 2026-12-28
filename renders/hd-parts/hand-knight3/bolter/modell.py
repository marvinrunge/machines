"""The Knight 3's heavy bolter by hand (the right one, the left is its mirror image): shoulder box, gun with its magazine and the launcher below, the sliding barrel. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-knight3")
from kit3 import *


def build(k):
    # the shoulder: the original's leaning box; sides 0 keel, 1 below, 2, 3 outer, 4, 5 roof, 6, 7 inner
    k.group("schulter"); S = [(-.48, -.62), (-.36, -.68), (.38, -.42), (.47, -.33), (.47, .55), (.38, .64), (-.82, .64), (-.91, .55)]; c = (-.18, .05)
    R = [rx(k, x, x, S, (f, f), c)[0] for x, f in ((-.92, .80), (-.76, 1), (.80, 1), (.95, .88))]; k.loft(R, "black", wl=.014, wh=.026); k.mid = V((0, *c)); a, b = at(R[1], R[2], .01), at(R[1], R[2], .76)
    wrap(k, a, b, (3, 4, 5, 6), .050, "red", inset=.014, wh=.020); wrap(k, a, b, (0, 1, 2), .045, "red", inset=.014, wh=.018); wrap(k, a, b, (7,), .040, "gun", inset=.03, wh=.016)
    wrap(k, at(R[1], R[2], .80), at(R[1], R[2], .95), range(8), .058, "yellow", inset=0, wh=.014)
    F = B.Frame((0, -.24, .64), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.rect(F, -.68, .36, .30, .345, .062, "gun", h0=.02, low=False, wh=.008); k.bolts(F, [(x, y) for x in (-.66, .34) for y in (-.50, .50)], r=.026, h=.072)
    T.slats(k, F, -.16, .30, -.36, -.10, 4, h=.085, mat="steel", frame="gun", w=.035)
    F = B.Frame((0, .47, .10), (1, 0, 0), (0, 0, 1), (0, 1, 0)); k.rect(F, -.60, .47, -.43, .46, .070, "gun", h0=.0, cut=.07, taper=.012, wh=.014); T.slats(k, F, -.44, .31, -.27, .30, 5, h=.105, mat="steel"); k.bolts(F, [(x, z) for x in (-.54, .41) for z in (-.33, .36)], r=.024, h=.088)
    # front and back the dark frames the gun comes out of
    F = B.Frame((.95, -.10, .06), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(F, -.52, .46, -.46, .50, .045, "red", cut=.08, wh=.016); k.bolts(F, [(p, q) for p in (-.44, .39) for q in (-.36, .42)], r=.024, h=.062)
    F = B.Frame((-.92, -.10, .08), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.rect(F, -.52, .48, -.46, .46, .040, "red", cut=.08, wh=.016); k.rect(F, -.36, .36, -.34, .32, .055, "gun", h0=.0, cut=.06, low=False, wh=.012); T.slats(k, F, -.28, .28, -.26, .24, 4, h=.085, mat="steel"); k.bolts(F, [(p, q) for p in (-.44, .42) for q in (-.36, .38)], r=.024, h=.058)
    # ---------------------------------------------------------------- the gun
    k.group("gun"); D = cut(-.35, .35, -.43, .60, .07); k.loft(rx(k, .88, 1.10, D) + rx(k, 1.15, 1.15, D, (.90, .90), (0, .08))[:1], "black", cap0=False, wh=.022)
    for x in (.98, 1.05): wrap(k, *rx(k, x, x + .042, D), range(8), .025, "steel", inset=0, wh=.007, low=False)
    # the launcher below the barrel
    k.loft(rx(k, 1.10, 1.70, cut(-.19, .19, -.44, -.09, .035)), "gun", cap0=False, wh=.014); k.loft(rx(k, 1.67, 1.81, cut(-.20, .20, -.455, -.085, .04), (1, .94), (0, -.27)), "steel", wh=.012); F = B.Frame((1.81, 0, -.27), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(F, -.115, .115, -.105, .105, .004, "hole", h0=-.02, cut=.03, low=False, wh=.003)
    for s in (1, -1): F = B.Frame((1.42, s * .19, -.265), (1, 0, 0), (0, 0, 1), (0, s, 0)); T.slats(k, F, -.17, .17, -.12, .12, 3, h=.038, mat="steel", low=True)
    # the magazine: a ribbed case out of the shoulder's side, steel ribs round it, a grille at its end
    X = lambda y, f=1.: [V((x * f - .02, y, .125 + z * f)) for x, z in cut(-.45, .45, -.40, .40, .09)]; k.loft([X(.40), X(.80), X(.86, .90)], "black", cap0=False, wh=.022); k.mid = V((-.02, .5, .125))
    wrap(k, X(.575), X(.625), range(8), .035, "steel", inset=0, wh=.010); wrap(k, X(.70), X(.785), range(8), .040, "gun", inset=0, wh=.012)
    F = B.Frame((-.02, .86, .125), (1, 0, 0), (0, 0, 1), (0, 1, 0)); T.slats(k, F, -.29, .29, -.25, .25, 5, h=.055, mat="steel"); k.bolts(F, [(p, q) for p in (-.33, .33) for q in (-.26, .26)], r=.022, h=.022)
    # the case ejector below, a funnel open downwards
    J = lambda x0, x1, y, z: [V((x0, -y, z)), V((x1, -y, z)), V((x1, y, z)), V((x0, y, z))]; k.loft([J(-.20, .14, .17, -.40), J(-.32, .26, .27, -.86)], "gun", cap0=False, wh=.016)
    k.loft([J(-.35, .29, .30, -.84), J(-.35, .29, .30, -.95), J(-.27, .21, .22, -.95), J(-.25, .19, .20, -.88)], "steel", cap0=False, cap1=False, wh=.012); k.loft([J(-.27, .21, .22, -.90), J(-.27, .21, .22, -.87)], "hole", cap1=False, wh=.003)
    # the breech behind: a wedge with cooling ribs
    P = [(-1.32, .56), (-1.32, .14), (-.84, -.44), (-.70, -.44), (-.70, .56)]; prism(k, P, -.35, .35, "black", wh=.024); fold(k, P, (1,), -.31, .31, .030, "gun", inset=0, wh=.012); G, h = slope(P[1], P[2], (-1, 0, -1)); T.slats(k, G, -.24, .24, -h + .10, h - .10, 4, h=.060, mat="steel")
    for s in (1, -1): F = B.Frame((-1.02, s * .35, .30), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.rect(F, -.22, .06, -.16, .16, .030, "gun", cut=.04, wh=.010); k.bolts(F, [(-.15, -.09), (-.01, .09)], r=.022, h=.045)
    # ---------------------------------------------------------------- the barrel slides on its own node: square jacket, a round hollow mouth; its breech block behind
    k.group("recoil"); z = .235; q = lambda x, f=1.: [V((x, y * f, z + w * f)) for y, w in cut(-.27, .27, -.275, .275, .055)]; W_ = lambda x0, x1, h, mat, f=.92, **kw: wrap(k, q(x0, f), q(x1, f), range(8), h, mat, inset=0, **kw)
    k.loft([q(.92, .92), q(1.80, .92), q(1.84, .86)], "black", cap0=False, wh=.018); k.mid = V((1.4, 0, z)); W_(1.20, 1.40, .030, "gun", wh=.012); W_(1.60, 1.79, .045, "steel", wh=.014)
    for x in (1.445, 1.515): W_(x, x + .035, .020, "steel", wh=.007, low=False)
    muzzle(k, 1.82, 1.97, .235, 0, z, 16)
    F = B.Frame((1.30, 0, z + .253), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.rect(F, -.07, .07, -.12, .12, .045, "yellow", low=False, wh=.008)
    k.loft([q(-1.18, .96), q(-1.56, .96), q(-1.60, .84)], "black", cap0=False, wh=.018); k.mid = V((-1.4, 0, z)); W_(-1.54, -1.42, .025, "steel", .96, wh=.010); F = B.Frame((-1.60, 0, z), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); T.slats(k, F, -.17, .17, -.17, .17, 4, h=.035, mat="steel")


main("knight-heavy-bolter-hand", FAMILY + "bolter", build, edge=.026, ao=.28, ext=.05, dist=.12)
