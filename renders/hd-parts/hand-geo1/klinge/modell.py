"""The Geo Locator 1's two long blades by hand, in the head's space: fin (level, at -y) and rod (upright). Apart from the hull, for finer wear on thin parts. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *


def build(k):
    def rev(F, prof, mat, n=12, **kw): k.loft([[F(math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, h) for i in range(n)] for h, r in prof], mat, **kw)
    def feather(o, d, w, L, a, t=.034):
        d = V(d).normalized(); u = (V(w) - d * V(w).dot(d)).normalized(); F = B.Frame(o, u, d.cross(u), d); q = lambda h, a, t, e=.14: [F(a, t * e, h), F(a * e, t, h), F(-a * e, t, h), F(-a, t * e, h), F(-a, -t * e, h), F(-a * e, -t, h), F(a * e, -t, h), F(a, -t * e, h)]
        rev(F, [(-.06, .066), (.045, .066), (.062, .050)], "gun", cap0=False, wh=.006); rev(F, [(.05, .040), (.13, .034)], "steel", cap0=False, wh=.004)
        k.loft([q(.09, .030, .018), q(L * .78, a, t), q(L, .016, .008)], "red", cap0=False, wh=.004)
        A = lambda h: .030 + (a - .030) * (h - .09) / (L * .78 - .09); D = lambda h: .018 + (t - .018) * (h - .09) / (L * .78 - .09)
        for s in (1, -1):      # the dark field with its steps, on both faces, and a yellow tip band
            for v in (1, -1):
                for i in range(4):
                    h0 = L * (.26 + i * .125); h1 = h0 + L * .100; P = lambda h, x, z: F(v * x * A(h), s * (D(h) * (1 - .86 * max(0, x - .14) / .86) + z), h)
                    k.loft([[P(h, .14, -.004), P(h, .72, -.004), P(h, .72, .004), P(h, .14, .004)] for h in (h0, h1)], "black", low=False, wh=.0015)
        k.loft([q(L * .785, a * 1.012, t * 1.05), q(L * .83, a * .80, t * .86)], "yellow", low=False, wh=.002)
    k.group("fin"); feather((-.03, -.96, .262), (0, -1, -.06), (.8, 0, .6), .82, .120)
    k.group("rod"); feather((.02, -.80, .385), (0, -.02, 1), (.35, .94, 0), 1.24, .120)


main("geo-locator-1-blade-hand", "hand-geo1/klinge", build, edge=.008, ao=.12)
