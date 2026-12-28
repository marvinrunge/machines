"""The walker's launcher by hand (node mult7.cdf under l_gun): an upright red box, a white face with 2 x 3 round tubes, below it a chin that runs back to the foot. Its middle lies on y 0. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-laeufer")
from lteile import *
W_, X0, X1, ZU, ZO = .84, -.92, .86, .58, 2.62


def build(k):
    k.group("werfer", mirror=True); k.mid = V((0, 0, 1.4)); c = .10
    def R(x, zu, zo, d=0.): w = W_ - d; return [V((x, y, z)) for y, z in ((-w + c, zu + d), (w - c, zu + d), (w, zu + d + c), (w, zo - d - c), (w - c, zo - d), (-w + c, zo - d), (-w, zo - d - c), (-w, zu + d + c))]      # sides: 0 below, 2 right, 4 above, 6 left
    a, b = R(X0, .30, ZO - .14), R(X1, ZU, ZO); k.loft([R(X0 - .05, .36, ZO - .20), a, b, R(X1 + .03, ZU, ZO, .04)], "black", wh=.025)
    p, q = at(a, b, .05), at(a, b, .965); wrap(k, p, q, [1, 2, 3], .055, "red", inset=.010, wh=.025); wrap(k, p, q, [5, 6, 7], .055, "red", inset=.010, wh=.025); wrap(k, p, q, [4], .055, "red", inset=.010, wh=.025); wrap(k, p, q, [0], .055, "red", inset=.010, wh=.025)
    # the white face and its six tubes
    F = B.Frame((X1 + .03, 0, (ZU + ZO) / 2), (0, 1, 0), (0, 0, 1), (1, 0, 0)); h = (ZO - ZU) / 2; k.rect(F, -W_ + .07, W_ - .07, -h + .07, h - .07, .045, "extra", cut=.07, h0=-.01, wh=.014)
    x = X1 + .075; g = lambda r, x, y, z, n: [V((x, y + math.cos(2 * math.pi * (i + .5) / n) * r, z + math.sin(2 * math.pi * (i + .5) / n) * r)) for i in range(n)]
    for y in (-.36, .36):
        for i in (-1, 0, 1):
            z = (ZU + ZO) / 2 + i * .60; k.loft([g(.262, x - .02, y, z, 12), g(.255, x + .15, y, z, 12), g(.205, x + .151, y, z, 12), g(.18, x + .012, y, z, 12)], "steel", cap0=False, high=False)
            reif(k, [g(.262, x - .03, y, z, 28), g(.262, x + .135, y, z, 28), g(.245, x + .152, y, z, 28), g(.212, x + .152, y, z, 28), g(.200, x - .03, y, z, 28)], "steel", wh=0); k.loft([g(.01, x + .010, y, z, 28), g(.185, x + .010, y, z, 28), g(.205, x + .130, y, z, 28), g(.215, x + .130, y, z, 28), g(.215, x - .02, y, z, 28), g(.01, x - .02, y, z, 28)], "hole", low=False, wh=0)
    k.bolts(F, [(s * (W_ - .15), t * (h - .15)) for s in (1, -1) for t in (1, -1)], r=.028, h=.062)
    # the chin under the face, back to the foot
    B4 = lambda x0, x1, w, z: [V((x, y, z)) for x, y in ((x0, -w), (x1, -w), (x1, w), (x0, w))]
    r = [B4(-.62, .80, .74, .60), B4(-.62, .72, .72, .44), B4(-.50, .30, .50, .10)]; k.loft(r, "black", cap0=False, wh=.03, fold=0); wrap(k, at(r[1], r[2], .03), at(r[1], r[2], .92), [1], .05, "red", inset=.02, wh=.02)
    for i in (0, 2): wrap(k, at(r[1], r[2], .03), at(r[1], r[2], .92), [i], .05, "red", inset=.02, wh=.02)
    G = lambda r, z, n: [V((math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, z)) for i in range(n)]; k.loft([G(.36, .16, 12), G(.36, -.04, 12)], "steel", cap0=False, high=False); k.loft([G(.36, .16, 28), G(.36, -.04, 28)], "steel", cap0=False, low=False, wh=.012)
    # flanks: calm, bolts only; behind a louvre
    for s, i in ((1, 2), (-1, 6)): N, w0, w1, h_ = face(p, q, i); k.bolts(N, [(e * (w0 - .12), t * (h_ - .13)) for e in (1, -1) for t in (1, -1)], r=.032, h=.08)
    vent(k, B.Frame((X0 - .05, 0, 1.40), (0, 1, 0), (0, 0, 1), (-1, 0, 0)), -.46, .46, -.62, .62, 8, h=.05, w=.08, low=False)


main("walker-proto-launcher-hand", "hand-laeufer/werfer", build, edge=.028, ao=.28, ext=.09, dist=.20)
