"""The Hornet after the drawing hornet-c: armoured back, pointed head, four wing plates, two gilded thorns, a hanging striped abdomen; the outriggers its gun pods hang on. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-hornet")
from hornet import *
AB, TL = V((-1.232, 0, -.0286)), V((-2.0526, 0, -3.206))


def body(k):
    k.group("body", mirror=True)
    shell(k, [((-2.10, .22), (-1.45, 1.20, -.52)), ((-1.15, 1.08), (-.80, 1.88, -.14)), ((-.10, 1.40), (.30, 2.10, .04)), ((1.32, .96), (1.72, 1.66, -.12))], [(-1.3, 0, -.9), (-.8, 0, -.6), (0, 0, -.3), (.80, 0, -.1)])
    for s in (1, -1): window(k, s, 1.60, [(.74, -.44), (1.40, -.44), (1.40, -.02), (.74, .40)], glow=False)
    sockets(k)
    # chest and the bolted collar the abdomen hangs from
    R = [rings_box(*q) for q in ((.10, 1.05, -1.3, 1.55), (-.62, .98, -1.25, 1.30), (-1.18, .66, -1.12, .98), (-1.56, .50, -1.02, .84))]; k.loft(R, "black", cap0=False, cap1=False, wh=.018, fold=0)
    for i, f0, f1, mat in ((0, .30, .94, "gun"), (1, .06, .46, "gun"), (1, .54, .92, "yellow"), (2, .06, .90, "gun")): wrap(k, at(R[i], R[i + 1], f0), at(R[i], R[i + 1], f1), range(8), .045, mat, inset=0, wh=.014, low=False)
    C = [rings_box(*q) for q in ((-1.48, .62, -1.14, .98), (-1.60, .72, -1.22, 1.06), (-1.94, .68, -1.18, 1.02), (-2.02, .56, -1.08, .92))]; k.loft(C, "black", wh=.018, fold=0)
    wrap(k, at(C[1], C[2], .02), at(C[1], C[2], .22), range(8), .045, "yellow", inset=0, wh=.012, low=False); wrap(k, at(C[1], C[2], .32), at(C[1], C[2], .98), range(8), .045, "red", inset=0, wh=.014, low=False)
    for i in range(8):
        F, w0, w1, h = face(at(C[1], C[2], .32), at(C[1], C[2], .98), i); k.bolts(F, [(-w0 * .55, 0), (w0 * .55, 0)] if w0 > .3 else [(0, 0)], r=.038, h=.062)
    for s in (1, -1):
        g = same if s > 0 else m
        leaf(k, (-.95, .60, .42), (-1.75, 2.45, 2.25), (.75, .0, 1), 3.95, 1.20, s); leaf(k, (-1.00, .95, -.50), (-2.05, 2.35, -.35), (1, 1, .25), 3.05, .95, s)
        spike(k, g(V((.55, .98, .92))), g(V((.20, 1.95, 4.55))))
        # the outrigger to the gun pod: a flat girder under the engine, a flange at its end that is closed without a pod
        d = V((0, .852, -.523)); u = V((0, .523, .852)); P = [(V((-.30, .70, -1.10)), .50, .30, u), (V((-.30, 1.75, -1.86)), .40, .25, u), (V((-.30, 3.05, -2.86)), .30, .20, u), (V((-.30, 3.68, -3.15)), .30, .24, Z)]
        O = [[g(c + X * hx * a + w * hz * b) for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for c, hx, hz, w in P]; k.loft(O, "black", cap0=False, cap1=False, wh=.022, fold=0)
        for i, f0, f1, mat in ((0, .62, .96, "gun"), (1, .05, .20, "yellow"), (1, .25, .78, "red"), (1, .83, .96, "gun")): wrap(k, at(O[i], O[i + 1], f0), at(O[i], O[i + 1], f1), range(4), .045, mat, inset=0, low=False, wh=.014)
        E = lambda y, hx, hz, c=.12: [g(V((-.30 + a, y, -3.15 + b))) for a, b in ((hx, -hz + c), (hx, hz - c), (hx - c, hz), (-hx + c, hz), (-hx, hz - c), (-hx, -hz + c), (-hx + c, -hz), (hx - c, -hz))]
        k.loft([E(3.52, .38, .32), E(3.56, .42, .36), E(3.73, .42, .36), E(3.78, .38, .32)], "gun", cap0=False, wh=.014, fold=0); F = B.Frame(g(V((-.30, 3.78, -3.15))), X, Z, g(Y)); k.bolts(F, [(a, b) for a in (-.27, .27) for b in (-.21, .21)], r=.035, h=.03); disc(k, F, 0, 0, .15, .03, "steel", n=12, low=False, wh=.008)
        # the ribbed hose from the chest to the flange
        p = [(.62, .74, -1.25), (1.20, 1.30, -2.35), (1.05, 2.90, -3.75), (.10, 3.60, -3.15)]; ribbed(k, [g(V(q)) for q in p], .108, .142, 34); tube_end(k, g(V(p[0])), g(V(p[1]) - V(p[0]))); tube_end(k, g(V(p[3])), g(V(p[2]) - V(p[3])), r=.17)


def ab(k):
    k.group("ab", mirror=True); R = [ring8((o[0] - AB.x, o[1] - AB.z), (i[0] - AB.x, i[1] - AB.z), w) for o, i, w in (((-1.05, -1.86), (.42, -1.86), .74), ((-2.05, -2.32), (.42, -2.55), 1.14), ((-2.76, -3.12), (.34, -3.28), 1.40), ((-3.06, -3.95), (.14, -3.86), 1.42))]
    r, y, g = "red", "yellow", "gun"; scales(k, R, [[(.05, .97, r)], [(.03, .50, g), (.54, 1., y)], [(.03, .97, r)]], [[(.08, .92, r)], [(.06, .48, g), (.54, .95, y)], [(.06, .94, g)]])
    for s, i in ((1, 2), (-1, 6)):
        a, b = grow(at(R[2], R[3], .1), .01), grow(at(R[2], R[3], .9), .07); F, w0, w1, h = face(a, b, i); louvre(k, F, -w0 + .22, w0 - .22, -h + .12, h - .12, 4, .05, h=.045)


def tail(k):
    k.group("tail", mirror=True); R = [ring8((o[0] - TL.x, o[1] - TL.z), (i[0] - TL.x, i[1] - TL.z), w) for o, i, w in (((-2.95, -3.80), (.04, -3.74), 1.30), ((-3.02, -4.62), (-.10, -4.32), 1.32), ((-2.78, -5.42), (-.24, -4.82), 1.14), ((-2.35, -6.12), (-.44, -5.20), .92), ((-1.80, -6.62), (-.74, -5.44), .66))]
    r, y, g = "red", "yellow", "gun"; scales(k, R, [[(.05, .48, g), (.52, 1., y)], [(.03, .48, g), (.52, 1., y)], [(.03, .97, r)], [(.03, .97, r)]], [[(.10, .48, g), (.54, .95, y)], [(.06, .48, g), (.54, .95, y)], [(.06, .92, g)], [(.06, .92, g)]], lift=.07); collar(k, 1.4016, -2.798, back=.95)


def head(k): k.group("head", mirror=True); neck(k); kopf(k, (1.12, 0, .86), (2.80, 0, .02), (3.40, 0, -1.59), (1.36, 1.38, -.16), (.82, 1.12, -.36), (.62, .72, -1.02), (2.97, .50, -1.91), (3.07, .80, -1.43))


def build(k): body(k); head(k); ab(k); tail(k)


go("administrator-3-boss-hand", "rumpf", build)
