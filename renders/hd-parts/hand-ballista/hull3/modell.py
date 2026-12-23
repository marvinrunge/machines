"""Ballista 3: the flat six-wheeled hull with its belt line, belly and axles, the two fins behind, the aerial. Hip space. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-ballista")
from bk import *
R = lambda x0, x1, y, z: [V((x0, -y, z)), V((x1, -y, z)), V((x1, y, z)), V((x0, y, z))]


def build(k):
    k.group("hull", mirror=True); k.loft([R(-1.47, 1.49, .995, -.01), R(-1.65, 1.67, 1.125, .62), R(-1.47, 1.49, .995, .97)], "black", wh=.022); mid = V((0, 0, .5))
    k.hull([(x, s * y, z) for s in (1, -1) for x, y, z in ((-1.15, .54, .05), (1.32, .54, .05), (-1.10, .45, -.57), (1.12, .45, -.57))], "black", wh=.03)
    for x in (1.142, -.004, -1.154): k.tube((x, -.72, -.66), (x, .72, -.66), .12, "gun", n=8, cap0=False, cap1=False, wh=.012); k.box((x - .17, -.50, -.74), (x + .17, .50, -.50), "black", wh=.025)
    g = .30; L = .643      # the seam between bonnet and rear; height of the lower flank
    for s in (1, -1):
        k.mid = mid; q = lambda x, y, z: V((x, s * y, z))
        # bonnet: deck, flank and front in one plate, cut out for the eye box; the rear deck likewise
        k.skin([[q(g, .045, .97), q(1.49, .045, .97), q(1.49, .42, .97), q(1.49, .995, .97), q(g, .995, .97)], [q(g, .995, .97), q(1.49, .995, .97), q(1.67, 1.125, .62), q(g, 1.125, .62)], [q(1.49, .42, .97), q(1.49, .995, .97), q(1.67, 1.125, .62), q(1.67, .42, .62)]], .042, "red", inset=.016, wh=.016)
        k.skin([[q(-1.47, .30, .97), q(g, .30, .97), q(g, .995, .97), q(-1.47, .995, .97)], [q(-1.47, .995, .97), q(g, .995, .97), q(g, 1.125, .62), q(-1.65, 1.125, .62)], [q(-1.47, .30, .97), q(-1.47, .995, .97), q(-1.65, 1.125, .62), q(-1.65, .30, .62)]], .042, "red", inset=.016, wh=.016)
        # flank below the belt line: a red corner in front, the yellow sweep over the wheels, a vent, a red corner behind
        F = B.Frame(q(0, 1.125, .62), (1, 0, 0), V((0, s * .13, .63)).normalized(), (0, s, 0))
        k.plate(F, [(.98, -.05), (1.63, -.05), (1.49, -L + .03), (1.20, -L + .03), (1.04, -.34)], .042, "red", wh=.012)
        k.plate(F, [(-.02, -.05), (.94, -.05), (1.00, -.34), (1.15, -L + .03), (.80, -L + .03), (.62, -.40), (.30, -.27), (-.02, -.23)], .040, "yellow", wh=.012)
        k.plate(F, [(-.02, -.30), (.28, -.34), (.56, -.46), (.70, -L + .03), (-.02, -L + .03)], .030, "gun", wh=.012)
        T.slats(k, F, -.84, -.10, -L + .08, -.10, 5, h=.062, mat="steel", frame="black", w=.035)
        k.plate(F, [(-1.62, -.05), (-.92, -.05), (-.92, -L + .03), (-1.45, -L + .03)], .042, "red", wh=.012)
        T.lamp(k, F, -1.42, -1.22, -.30, -.23, h=.066, w=.028); k.bolts(F, [(1.50, -.13), (1.41, -.54), (1.06, -.13), (-1.50, -.13), (-1.38, -.54), (-1.0, -.54), (-1.0, -.13)], r=.020, h=.056)
        # front and back: two bright bars, below them a red apron with lamps
        for e, xb in ((1, 1.67), (-1, 1.65)):
            G = B.Frame((e * xb, 0, .62), (0, 1, 0), V((e * .18, 0, .63)).normalized(), (e, 0, 0)); H = .655
            for z in (-.17, -.30): k.rect(G, *sorted((s * .02, s * 1.06)), z, z + .072, .055, "yellow" if z > -.2 else "lamp", h0=0, wh=.012)
            k.plate(G, [(s * y, z) for y, z in ((.02, -.36), (1.045, -.36), (.99, -H + .03), (.02, -H + .03))], .042, "red", wh=.014)
            T.lamp(k, G, *sorted((s * .66, s * .88)), -.54, -.44, h=.07, w=.03); k.bolts(G, [(s * .95, -.42), (s * .93, -.58), (s * .08, -.42), (s * .08, -.58)], r=.018, h=.056)
        # the fins: a dark wedge, red outside and inside
        k.hull([q(*v) for v in ((-1.46, .72, .93), (-1.46, .985, .93), (-.36, .72, .93), (-.36, .985, .93), (-1.40, .76, 1.60), (-1.40, .83, 1.60), (-1.26, .76, 1.62), (-1.26, .83, 1.62))], "black", wh=.016)
        k.panel([q(-.42, .985, .95), q(-1.44, .985, .95), q(-1.38, .83, 1.60), q(-1.27, .83, 1.61)], "red", inset=.028, h=.030, out=(0, s, .2), wh=.010); k.panel([q(-.42, .72, .95), q(-1.44, .72, .95), q(-1.38, .76, 1.60), q(-1.27, .76, 1.61)], "red", inset=.028, h=.026, out=(0, -s, .05), wh=.010)
        U = B.Frame((0, 0, 1.012), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.bolts(U, [(x, s * y) for x, y in ((.40, .88), (1.36, .90), (.40, .13), (1.36, .13), (.20, .88), (-.26, .60))], r=.022, h=.018)
        for i in range(3): k.rect(U, .98 + i * .10, 1.04 + i * .10, *sorted((s * .50, s * .84)), .022, "gun", h0=-.01, wh=.007, low=False)
    T.slats(k, B.Frame((0, 0, .97), (0, 1, 0), (1, 0, 0), (0, 0, 1)), -.24, .24, -1.02, .24, 9, h=.035, mat="gun", low=False)      # the trench between the rear plates
    # the aerial, out of the left fin's tip
    k.group("aerial"); q = lambda x0, x1, d, z: [V((x0, -.795 - d, z)), V((x1, -.795 - d, z)), V((x1, -.795 + d, z)), V((x0, -.795 + d, z))]; k.tube((-1.33, -.795, 1.56), (-1.33, -.795, 1.72), .055, "steel", n=8, cap0=False, r2=.040, wh=.008)
    k.loft([q(-1.36, -1.30, .014, 1.68), q(-1.402, -1.279, .014, 2.08)], "gun", cap0=False, cap1=False, wh=.005); k.loft([q(-1.402, -1.279, .014, 2.08), q(-1.44, -1.26, .014, 2.45), q(-1.38, -1.35, .004, 2.92)], "red", cap0=False, wh=.005)


run("aggressor-3-ballista-hand", "hull3", build)
