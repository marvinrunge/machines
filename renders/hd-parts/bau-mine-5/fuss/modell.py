"""Mine 5, the foot: grey panels with a striped rim (one bay, laid twenty times), corner posts, the lowest rows of the sides, the machine house of the smaller mines."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-mine-5"); from mass import *


def build(k):
    # one bay of the foot, facing +x, 4.5 m wide, 4.12 m up its slope
    k.group("feld"); k.stripe = ((1, 1, 1), 1.35); F = Frame((0, 0, 0), (0, 1, 0), UP, (1, 0, 0)); k.fine = .3; face(k, [(0, -2.25, 0), (0, 2.25, 0), (0, 2.25, 4.14), (0, -2.25, 4.14)], (1, 0, 0)); k.fine = 1.
    for a, b in ((-2.25, 0), (0, 2.25)): armour(k, F, [(a, .0), (b, .0), (b, 3.12), (a, 3.12)], h=.15, mat="extra", bolts=.085, bolt_in=.30)
    k.rect(F, -2.20, 2.20, 3.20, 3.98, .15, "stripe", h0=-.03, wh=.04)
    # ---- what follows the tower's own shape
    k.group("unten", mirror=True)
    for s in (1, -1):
        for e, u, o in ((1, 11.46, 10.31), (-1, -13.85, -12.70)):      # the posts at the corners
            R = lambda x, y, d, l, z: [P3(x + e * d, s * (y + d), z), P3(x - e * l, s * (y + d), z), P3(x - e * l, s * (y - l), z), P3(x + e * d, s * (y - l), z)]
            k.loft([R(u, 13.425, .16, 2.45, 0), R(o, 12.695, .22, 1.45, 4.02), R(o, 12.695, .05, 1.45, 4.22)], "gun", cap0=False, hide=(1, 2, 5, 6), wh=.07)
            for z in (.7, 3.3): t = z / 4.09; x, y = u + (o - u) * t + e * .19, 13.425 - .73 * t + .19; bolt(k, Frame((x, s * (y - 1.0), z), (0, 1, 0), UP, (e, 0, 0)), 0, 0, .10, 0); bolt(k, Frame((x - e * 1.0, s * y, z), (1, 0, 0), UP, (0, s, 0)), 0, 0, .10, 0)
            edge_beam(k, (o + e * .04, -12.7, 4.12), (o + e * .04, 12.7, 4.12), .20, "gun", out=UP, cap0=False, cap1=False)
        edge_beam(k, (-12.7, s * 12.74, 4.12), (10.31, s * 12.74, 4.12), .20, "gun", out=UP, cap0=False, cap1=False)
        F = SF(s); P = seg([(am(Z0), Z0), (an(Z0), Z0), (an(11), 11), (an(12), 12), (am(12), 12)]); k.fine = .3; face(k, [F(a, v) for a, v in P], F.n); k.fine = 1.
        courses(k, F, P, [[-7.6, -1.5], [-4.9]], [sv(z) for z in (4.3, 8.3, 12)], h=.17, bolts=.09, bolt_in=.38)
        for a in (-3.6, -.4): porthole(k, F, a, sv(6.4), .95, bars=5, h=.26, mat="gun", on=.17, n=10)
        # a low box behind, two pipes from it into the wall (on one side they rise out of the machine house)
        kasten(k, F, [(.1, -.1), (.1, 1.6), (1.4, 1.6), (1.75, 1.25), (1.75, -.1)], -11.0, -7.9, hide=(4,)); G = Frame(F(0, 0, 1.6), F.u, F.v, F.n); vents(k, G, -10.5, -8.4, .4, 1.15, n=3, h=.14, low=False)
        for a in (-10.2, -8.8): pipe(k, [F(a, 1.6, .72), F(a, 4.9, .72), F(a, 4.9, -.1)], .44, "gun", n=8, bend=.6, seg=2, rings=((0, .45),), cap=(False, False))
        # tall slots by the recess
        vents(k, F, .3, 1.5, sv(8.9), sv(11.2), n=6, h=.27, low=False)
    # ---- the machine house, as beside the two smaller mines
    k.group("haus"); kiste(k, -9.99, -5.31, -15.86, -12.2, (4.55, 5.12), 7.30, licht="links", gitter=("links", "vorn"), wand=("vorn", "hinten", "links"), sockel=.36, streifen=.95, r=1.30)


def bay(n, along, tan, o, weit=1.):
    """matrix and place of a bay (straight into the node's space) facing n"""
    n, along = V(n), V(along); u = (V((0, 0, 1)) - n * tan).normalized(); f = (n + V((0, 0, 1)) * tan).normalized(); return np.array([f[:], (along * weit)[:], u[:]]).T, o


K = {}
for i in range(5):
    t = i - 2; K[f"feld{i}"] = ("feld", *bay((0, 1, 0), (1, 0, 0), .281, (.745 + t * 4.5, 11.46, 0))); K[f"feld{i + 5}"] = ("feld", *bay((0, -1, 0), (1, 0, 0), .281, (.745 + t * 4.5, -13.85, 0)))
    K[f"feld{i + 10}"] = ("feld", *bay((1, 0, 0), (0, 1, 0), .1785, (14.17, -1.195 + t * 4.14, 0), .92)); K[f"feld{i + 15}"] = ("feld", *bay((-1, 0, 0), (0, 1, 0), .1785, (-12.68, -1.195 + t * 4.14, 0), .92))
haupt("mine-5-foot-hand", "bau-mine-5/fuss", build, dreh={"unten": (M, SH), "haus": (M, SH)}, kopien=K)
