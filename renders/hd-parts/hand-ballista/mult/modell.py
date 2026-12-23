"""The multi launcher of the Ballista 3: one big tube, ribbed red housing, four striped fins behind. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-ballista")
from bk import *


def build(k):
    k.stripe = ((1, 1, 1), .24); k.group("gun", mirror=True); a, b, c = rect4(-.32, .465, .63, 1.56), rect4(1.55, .66, .43, 1.76), rect4(1.61, .60, .49, 1.70)
    housing(k, [(-.40, .42, .425), (-.32, .465, .465), (1.55, .66, .665), (1.61, .60, .605)], (0,), 1.095, .36, .75); mid = V((.7, 0, 1.095)); k.mid = mid
    mouth(k, 1.61, .60, 0, 1.095, .605, .555, .40, 1.76)      # 1.76: LAUNCH_OFFSET of MULTI_LAUNCHER1, the plane of the original's muzzle
    # one red shell over roof and flanks, its rear part steel; the striped collar in front
    wrap(k, at(a, b, .09), at(a, b, .80), (1, 2, 3), .040, "red", inset=.004, wh=.016); wrap(k, at(a, b, .09), at(a, b, .80), (0,), .03, "gun", inset=.02, wh=.012)
    wrap(k, at(a, b, .005), at(a, b, .065), range(4), .034, "steel", inset=0, wh=.010); wrap(k, at(a, b, .84), at(a, b, .985), range(4), .055, "stripe", inset=0, wh=.012)
    F = Face(a[3], a[2], b[2], b[3], mid); f = F.F(.5, .43, .036); T.slats(k, f, -.33, .33, -.50, .46, 7, h=.055, mat="steel", frame="black", w=.035)      # the ribs on the roof
    for i, j in ((1, 2), (0, 3)):
        G = Face(a[i], b[i], b[j], a[j], mid); f = G.F(.36, .5, .036); T.slats(k, B.Frame(f.o, f.v, f.u, f.n), -.30, .30, -.44, .40, 6, h=.055, mat="steel", frame="black", w=.035)
        f = G.F(.70, .70, .04); hoop(k, f, 0, 0, .075, .13, .022, "steel", n=16, wh=.006); disc(k, f, 0, 0, .05, .02, "yellow", n=12, low=False, wh=.005)
        f = G.F(.5, .5, .04); k.bolts(f, [(-.83, -.36), (-.83, .36), (.50, -.44), (.50, .46), (-.1, -.42), (-.1, .42)], r=.020, h=.016)
    F = B.Frame((-.40, 0, 1.095), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); T.slats(k, F, -.30, .30, -.31, .31, 5, h=.05, mat="gun", frame="steel", w=.05)
    for q in (((-.38, -.40, 1.51), (-.38, .40, 1.51), (-1., .22, 1.85), (-1., -.22, 1.85)), ((-.38, .40, .68), (-.38, -.40, .68), (-1., -.22, .34), (-1., .22, .34)), ((-.38, .41, 1.50), (-.38, .41, .69), (-1.01, .76, .88), (-1.01, .76, 1.31)), ((-.38, -.41, .69), (-.38, -.41, 1.50), (-1.01, -.76, 1.31), (-1.01, -.76, .88))): T.hazard(k, *q, th=.05)
    # the foot: a wedge as in the original, a steel ring where it turns
    top = [V(p) for p in ((1.0, .22, .60), (.80, .42, .60), (.0, .42, .64), (-.24, .22, .66), (-.24, -.22, .66), (.0, -.42, .64), (.80, -.42, .60), (1.0, -.22, .60))]; k.loft([eight(.20, .12), eight(.20, .36), top], "gun", cap0=False, cap1=False, wh=.02)
    k.tube((0, 0, .30), (0, 0, .385), .27, "steel", n=16, cap0=False, wh=.012)


run("aggressor-3-ballista-launcher-hand", "mult", build)
