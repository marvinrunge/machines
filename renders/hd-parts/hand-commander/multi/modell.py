"""Multi launcher 5 by hand (mult5.cdf: Commander 4 and a sentry): a tall red case, a hazard bezel, six octagonal launch tubes that stand out of it. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-commander")
from kitc import *


def build(k):
    k.stripe = ((0, 1, 1), .22); k.group("kasten", mirror=True); f = lambda x: (x + .92) / 1.6
    def R(x, d=0., c=.13): t = f(x); w, h = .56 + .03 * t - d, .87 + .04 * t - d; return [V((x, y, z)) for y, z in ((-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c))]      # sides: 0 below, 2 right, 4 above, 6 left
    k.loft([R(-.92, .06), R(-.86), R(.62), R(.66, .05)], "black", wh=.022); k.mid = V((-.1, 0, 0))
    # two red sleeves, between them a yellow belt
    wrap(k, R(-.74), R(-.40), range(8), .045, "red", inset=0, wh=.018); wrap(k, R(-.24), R(.48), range(8), .045, "red", inset=0, wh=.020); wrap(k, R(-.36), R(-.28), range(8), .036, "yellow", inset=0, wh=.010)
    k.loft([R(.51, -.030), R(.66, -.030), R(.70, .020), R(.68, .060)], "stripe", cap0=False, cap1=False, wh=.010); k.loft([R(-.88, .03), R(-.88, -.030), R(-.775, -.030)], "stripe", cap0=False, cap1=False, wh=.010)
    # the tubes: octagonal housings of three lengths of light and dark, a round steel mouth with a hollow
    for y in (-.283, .283):
        for z in (-.57, 0, .57):
            g = lambda q, x, n=14: ringx(q, x, y, z, n); O = lambda r, x: [V((x, y + r * math.cos(math.pi / 8 + i * math.pi / 4) / math.cos(math.pi / 8), z + r * math.sin(math.pi / 8 + i * math.pi / 4) / math.cos(math.pi / 8))) for i in range(8)]
            k.loft([O(.262, .62), O(.262, .85), O(.235, .885)], "gun", cap0=False, wh=.010); k.loft([O(.262, .725), O(.272, .725), O(.272, .755), O(.262, .755)], "black", cap0=False, cap1=False, low=False, wh=.004)
            k.loft([g(.218, .87), g(.214, .965), g(.166, .980), g(.150, .885)], "steel", cap0=False, cap1=False, wh=.010); k.loft([g(.160, .87), g(.160, .892)], "hole", cap0=False, low=False, wh=.003)
    F = B.Frame((.66, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.bolts(F, [(0, z) for z in (-.79, -.285, .285, .79)], r=.026, h=.075)
    # above the original's ribs in red, two each side of a dark hatch
    for t in (1, -1):
        Up = B.Frame((0, 0, t * (.87 + .04 * f(0))), V((1, 0, t * .025)).normalized(), (0, 1, 0), (0, 0, t))
        for s in (1, -1):
            for i in range(2): y = .175 + i * .135; k.plate(Up, [(-.17 + i * .10, s * y), (.40, s * y), (.40, s * (y + .085)), (-.17 + i * .10, s * (y + .085))], .080, "red", h0=.03, taper=.012, wh=.012, low=t > 0)
            k.bolts(Up, [(-.66, s * .33), (-.47, s * .33)], r=.022, h=.062)
        k.rect(Up, -.14, .40, -.115, .115, .070, "gun", cut=.04, h0=.03, wh=.012, low=t > 0); T.slats(k, Up, -.08, .34, -.075, .075, 3, h=.085, mat="steel", low=False)
    # on the flanks a slanting dark window with upright ribs between two calm red fields, the yellow cheek below as the present one wears it
    for s in (1, -1):
        Sd = B.Frame((0, s * (.56 + .03 * f(0)), 0), V((1, s * .019, 0)).normalized(), (0, 0, 1), (0, s, 0))
        k.plate(Sd, [(-.18, .10), (.42, -.22), (.42, .16), (-.18, .48)], .068, "gun", h0=.03, wh=.014); q = lambda x, z: (x, z - (x + .18) * .533)
        for i in range(6): x = -.135 + i * .092; k.plate(Sd, [q(x, .150), q(x + .052, .150), q(x + .052, .430), q(x, .430)], .092, "steel", h0=.03, taper=.010, low=False, wh=.010)
        k.plate(Sd, [(.20, -.70), (.42, -.70), (.42, -.33), (.20, -.21)], .066, "yellow", h0=.03, wh=.014); [k.rect(Sd, .245, .375, -.65 + i * .095, -.60 + i * .095, .075, "hole", h0=.04, cut=.015, low=False, wh=.003) for i in range(3)]
        k.bolts(Sd, [(-.17, .62), (.41, .66), (-.17, -.66), (-.17, 0), (-.66, -.60), (-.47, -.60), (-.66, .60), (-.47, .60)], r=.022, h=.062)
        F = B.Frame((-.57, s * (.56 + .03 * f(-.57)), 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.rect(F, -.10, .10, -.30, .30, .064, "gun", cut=.04, h0=.03, wh=.012, low=False); [k.rect(F, -.065, .065, -.25 + i * .105, -.185 + i * .105, .082, "steel", h0=.03, low=False, wh=.008) for i in range(5)]
    # behind three deep louvres
    F = B.Frame((-.92, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0))
    for i in range(3):
        b = -.72 + i * .505
        for x0, x1, y0, y1 in ((-.42, .42, b - .035, b), (-.42, .42, b + .43, b + .465), (-.455, -.42, b - .035, b + .465), (.42, .455, b - .035, b + .465)): k.rect(F, x0, x1, y0, y1, .085, "red", h0=-.02, wh=.010)
        T.slats(k, F, -.42, .42, b, b + .43, 4, h=.048, mat="gun", low=False)


main("multi-launcher-5-hand", FAMILY + "multi", build, edge=.028, ao=.28, ext=.05, dist=.11)
