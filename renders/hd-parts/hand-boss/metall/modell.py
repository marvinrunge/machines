"""The metal sting: a wedge-shaped housing (gun) and two square barrels side by side that kick back together (recoil, modelled round its own middle: set with :y0.2988). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-boss")
from gemein import *


def build(k):
    k.group("gun", mirror=True); O = lambda x, y, z, c=.40: [V((x, a * y, b * z)) for a, b in ((-1, -c), (-c, -1), (c, -1), (1, -c), (1, c), (c, 1), (-c, 1), (-1, c))]
    A, B_, C, D = O(-1.22, .16, .12), O(-.55, .44, .40), O(.02, .74, .62), O(.34, .78, .54); k.loft([A, B_, C, D, O(.40, .70, .46)], "black", wh=.018)
    for r0, r1, f0, f1, mat, h in ((A, B_, .06, .92, "gun", .045), (B_, C, .04, .60, "steel", .050), (B_, C, .68, .98, "yellow", .050), (C, D, .06, .94, "gun", .050)): wrap(k, at(r0, r1, f0), at(r0, r1, f1), range(8), h, mat, inset=0, wh=.012)
    k.loft([O(.36, .66, .38, .78), O(.60, .66, .38, .78), O(.64, .62, .34, .78), O(.64, .575, .295, .8), O(.50, .575, .295, .8)], "steel", cap0=False, cap1=False, wh=.012); k.loft([O(.46, .60, .32, .8), O(.52, .60, .32, .8)], "hole", cap0=False, hide=range(8), wh=.003)      # the frame the barrels run in
    for s in (1, -1):
        F, w0, w1, h = face(B_, C, 1 if s < 0 else 5); [k.rect(F, -.24, .24, -.20 + i * .115, -.135 + i * .115, .075, "gun", h0=.02, low=False, wh=.008) for i in range(3)]
        F, w0, w1, h = face(C, D, 1 if s < 0 else 5); k.bolts(F, [(x, 0) for x in (-.26, .26)], r=.030, h=.070)
        F, w0, w1, h = face(C, D, 3 if s > 0 else 7); k.bolts(F, [(x, 0) for x in (-.16, .16)], r=.030, h=.070)
        F, w0, w1, h = face(A, B_, 1 if s < 0 else 5); [k.rect(F, -.10 - i * .02, .10 + i * .02, -.18 + i * .12, -.12 + i * .12, .062, "hole", h0=.02, low=False, wh=.005) for i in range(3)]
    k.group("recoil", mirror=True)
    for s in (1, -1):
        def Q(x, r, c=.55, y0=.29): return [V((x, s * (y0 + (x + 1.03) * .012) + a * r, b * r)) for a, b in ((-1, -c), (-c, -1), (c, -1), (1, -c), (1, c), (c, 1), (-c, 1), (-1, c))]
        k.loft([Q(-1.0, .13), Q(-.4, .19), Q(.50, .205), Q(.52, .185), Q(1.06, .20), Q(1.08, .25), Q(1.36, .275), Q(1.42, .25), Q(1.42, .165), Q(1.10, .150)], "steel", cap0=False, cap1=False, wh=.010); k.loft([Q(1.06, .160), Q(1.13, .160)], "hole", cap0=False, hide=range(8), wh=.003)
        for x in (.62, .74, .86, .98): k.loft([Q(x, .17), Q(x, .222), Q(x + .055, .222), Q(x + .055, .17)], "gun", cap0=False, cap1=False, wh=.007)
        y0 = s * (.29 + 2.2 * .012)
        for a in (1, -1): F = B.Frame((1.22, y0, a * .262), (1, 0, 0), (0, 1, 0), (0, 0, a)); k.rect(F, -.075, .075, -.055, .055, .020, "hole", h0=-.01, low=False, wh=.004); k.rect(F, .10, .15, -.13, .13, .016, "yellow", h0=-.02, low=False, wh=.004)
    k.box((.70, -.12, -.06), (1.02, .12, .06), "gun", wh=.012)


main("administrator-1-boss-metal-sting-hand", "hand-boss/metall", build, edge=.018, ao=.22)
