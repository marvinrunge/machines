"""The light sting: four dark blades closing round a glowing crystal, x forwards. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-boss")
from gemein import *


def build(k):
    k.group("licht", mirror=True); O = lambda q, x: ringx(q, x, n=16)
    # the drum in the tail's collar: stepped, light between its rings
    k.loft([O(.36, -.62), O(.42, -.50), O(.42, -.30), O(.34, -.28), O(.34, -.18), O(.46, -.16), O(.50, -.06), O(.44, .06), O(.30, .08)], "gun", cap0=False, cap1=False, wh=.012); k.loft([O(.345, -.285), O(.352, -.23), O(.345, -.175)], "lamp", cap0=False, cap1=False, wh=.003, low=False); k.loft([O(.33, .05), O(.33, .085)], "lamp", cap0=False, hide=range(16), wh=.003)
    # the crystal fills the room between the blades, its edges stand in the gaps between them; two thin dark hoops round it
    C = lambda q, x: [V((x, q * math.cos(math.radians(t)), q * math.sin(math.radians(t)))) for d in (45, 135, 225, 315) for t in (d - 7, d + 7)]; Q = ((.04, .44), (.20, .62), (.80, .39), (1.10, .26), (1.24, .04)); k.loft([C(q, x) for x, q in Q], "lamp", cap0=False, wh=.006, fold=0)
    for x, q in ((.44, .528), (.74, .413)): k.loft([C(q - .04, x), C(q + .012, x + .004), C(q - .002, x + .034), C(q - .05, x + .038)], "black", cap0=False, cap1=False, low=False, wh=.004)
    for u, v in ((V((0, 0, 1)), V((0, 1, 0))), (V((0, 0, -1)), V((0, 1, 0))), (V((0, 1, 0)), V((0, 0, 1))), (V((0, -1, 0)), V((0, 0, 1)))):
        # one blade: broad at the root, drawn to the tip, its back sloping down to the drum; light on its inner face
        P = lambda x, r, w: V((x, 0, 0)) + u * r + v * w; X = V((1, 0, 0)); o = [P(.16, .64, -.55), P(.16, .64, .55), P(1.40, .24, .05), P(1.40, .24, -.05)]; n = u * 1.24 + X * .40; n.normalize()
        k.loft([[p - n * .085 for p in o], o], "steel", wh=.012); c = sum(o, V()) / 4; F = B.Frame(P(.16, .64, 0), (X * 1.24 - u * .40).normalized(), v, u); L = 1.303
        k.plate(F, [(.05, -.455), (.05, .455), (L * .86, .075), (L * .86, -.075)], .040, "gun", h0=-.01, taper=.02, wh=.012); k.plate(F, [(.16, -.040), (.16, .040), (L * .70, .030), (L * .70, -.030)], .056, "hole", h0=.02, low=False, wh=.004)
        for s in (1, -1): k.plate(F, [(.13, s * .30), (.13, s * .38), (.62, s * .20), (.62, s * .13)], .054, "yellow", h0=.02, low=False, wh=.005); k.bolts(F, [(.12, s * .20)], r=.026, h=.058)
        G = B.Frame(P(.16, .64, 0) - n * .085, F.u, v, -n); k.plate(G, [(.10, -.38), (.10, .38), (L * .80, .06), (L * .80, -.06)], .014, "lamp", h0=-.01, low=False, wh=.003); [k.rect(G, .20 + i * .17, .235 + i * .17, -.36 + i * .06, .36 - i * .06, .026, "black", h0=0, low=False, wh=.004) for i in range(5)]
        b = [P(.16, .64, -.55), P(.16, .64, .55), P(-.42, .36, .22), P(-.42, .36, -.22)]; m = (b[1] - b[0]).cross(b[2] - b[0]).normalized(); m = m if m.dot(u) > 0 else -m; k.loft([[p - m * .08 for p in b], b], "black", wh=.012)
        F = B.Frame((b[0] + b[1] + b[2] + b[3]) / 4, (b[0] + b[1] - b[2] - b[3]).normalized(), v, m); k.plate(F, [(-.27, -.20), (-.27, .20), (.26, .43), (.26, -.43)], .030, "gun", h0=-.01, taper=.015, wh=.010); [k.rect(F, -.20 + i * .13, -.13 + i * .13, -.17 - i * .045, .17 + i * .045, .046, "steel", h0=.0, low=False, wh=.007) for i in range(4)]


main("administrator-1-boss-light-sting-hand", "hand-boss/licht", build, edge=.018, ao=.22)
