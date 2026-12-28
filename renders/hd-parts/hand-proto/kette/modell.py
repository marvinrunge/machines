"""The old Grunts' track skirt by hand, in the two-eyed one's measures (the four-eyed one takes it larger): the Grunt 3's figure, plainer. Its outer face is y > 0. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-proto")
from proto_kit import *


def build(k):
    k.group("skirt"); G = [(1.285, -.188), (1.070, -.420), (-1.127, -.420), (-1.285, -.182), (-.969, .365), (-.653, .460)]; c0 = V((-.40, -.10, 0))
    def R(d, y):      # the belt's outline drawn in by d on every side
        o = []
        for i, (x, z) in enumerate(G):
            a, b, c = V((*G[i - 1], 0)), V((x, z, 0)), V((*G[(i + 1) % 6], 0)); e, f = (b - a).normalized(), (c - b).normalized(); n, m = V((-e.y, e.x, 0)), V((-f.y, f.x, 0)); w = n + m; w = w / w.dot(n)
            if (c0 - b).dot(w) < 0: w = -w
            o.append(V((b.x + w.x * d, y, b.y + w.y * d)))
        return o
    at_ = lambda d: [(v.x, v.z) for v in R(d, 0)]; top = lambda x, d: .460 + (x + .653) * (-.648 / 1.938) - d
    # inner face, mostly behind the hull: a tray, one red plate and the wheel's end
    k.loft([R(.050, -.36), R(.050, -.52), R(.075, -.56)], "black", cap0=False, wh=.012); F = B.Frame((0, -.56, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)); P = at_(.115)
    k.plate(F, [(-.16, top(-.16, .125)), P[0], P[1], (-.16, P[1][1])], .032, "red", taper=.008, wh=.010); disc(k, F, -.60, -.03, .27, .035, "red", n=16, wh=.010); disc(k, F, -.60, -.03, .13, .055, "gun", n=16, wh=.008)
    # outer face: a red ring with the yellow round and its navy hub, the ribbed window, a red bar over and under it
    k.loft([R(.050, .36), R(.050, .54), R(.080, .59)], "black", cap0=False, wh=.012); F = B.Frame((0, .59, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)); P = at_(.112); C = (-.60, -.03)
    hoop(k, F, *C, .262, .322, .044, "red", n=24, wh=.009); disc(k, F, *C, .240, .032, "yellow", n=24, wh=.009); hoop(k, F, *C, .128, .165, .054, "gun", n=20, wh=.007); disc(k, F, *C, .120, .062, "extra", n=20, r1=.105, wh=.009); disc(k, F, *C, .042, .080, "steel", n=12, wh=.007)
    k.bolts(F, [(C[0] + .292 * math.cos(t * math.pi / 4 + .39), C[1] + .292 * math.sin(t * math.pi / 4 + .39)) for t in range(8)], r=.017, h=.054)
    k.plate(F, [(-.16, P[1][1]), P[1], P[0], (.98, P[0][1]), (.92, -.235), (-.10, -.235)], .040, "red", taper=.008, wh=.010); k.plate(F, [(-.20, top(-.20, .115)), P[0], (.985, -.150), (-.12, .222)], .040, "red", taper=.008, wh=.010)
    k.bolts(F, [(-.04, -.270), (.86, -.270), (-.10, .245), (.96, -.115)], r=.015, h=.050)
    k.plate(F, [(-.10, -.225), (.90, -.225), (.90, -.140), (-.10, .200)], .010, "hole", low=False, wh=.003)
    for i in range(7): x = -.065 + i * .135; z1 = .215 - .337 * (x + .12); k.plate(F, [(x, -.238), (x + .070, -.238), (x + .058, z1 - .026), (x - .012, z1)], .036, "steel", taper=.004, wh=.007)


main("grunt-proto-skirt-hand", "hand-proto/kette", build)
