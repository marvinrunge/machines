"""The hull: the rolled nose between two thick cheek plates, fenders over the belts, a cooler behind; and a track's side cover (its own node's space). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-raketenpanzer")
from rkit import *
X = (1, -1); CX, CZ, R = 1.43, 1.32, .74


def hull(k):
    k.group("wanne", mirror=True)
    # the nose: one rolled plate with two bands, a collar plate over it
    drum(k, (CX, -.99, CZ), (0, 1, 0), [(0, R), (1.98, R)], "red", n=28, nh=120, wh=.010)
    for y in (-.59, .59): drum(k, (CX, y - .035, CZ), (0, 1, 0), [(0, R - .01), (.004, R + .020), (.066, R + .020), (.07, R - .01)], "gun", low=False, nh=120, wh=.004)
    for y in (-.93, .93): drum(k, (CX, y - .05, CZ), (0, 1, 0), [(0, R - .01), (.004, R + .026), (.096, R + .026), (.10, R - .01)], "gun", low=False, nh=120, wh=.004)
    slabx(k, [(CX, .60), (-1.85, .60), (-2.10, 1.0), (-2.10, 1.75), (-1.80, 2.02), (CX + .1, 2.02)], -.99, .99, "black", wh=.02, cap0=False, cap1=False)
    k.mid = V((0, 0, 1.2)); k.skin([[(1.72, y0, 2.02), (1.72, y1, 2.02), (-1.72, y1, 2.02), (-1.72, y0, 2.02)] for y0, y1 in ((-.95, .95),)], .055, "red", inset=0, wh=.014)
    P = [V((2.05, -.95, 1.86)), V((2.05, .95, 1.86)), V((1.70, .95, 2.075)), V((1.70, -.95, 2.075))]; n = V((.215, 0, .35)).normalized(); k.loft([[p - n * .05 for p in P], [p + n * .045 for p in P]], "red", wh=.016); F = B.Frame((1.875, 0, 1.9675), (0, 1, 0), V((-.35, 0, .215)).normalized(), n)
    k.bolts(F, [((i - 2.5) * .33, -.09) for i in range(6)], r=.036, h=.070)
    for y in (-.52, .52):      # the two grips low on the nose
        a = -.55; n = V((math.cos(a), 0, math.sin(a))); p = V((CX, y, CZ)) + n * R; handle(k, p - V((0, .17, 0)), p + V((0, .17, 0)), n * .115, .030, "red")
    # hatches and lifting eyes on the deck, behind the turret
    F = B.Frame((-1.30, 0, 2.075), (0, 1, 0), (1, 0, 0), (0, 0, 1)); [k.rect(F, s * .47 - .36, s * .47 + .36, -.24, .24, .028, "gun", h0=0, cut=.04, wh=.010, low=False) for s in X]; [T.slats(k, F, s * .47 - .28, s * .47 + .28, -.17, .17, 5, h=.042, mat="steel", low=False) for s in X]
    F = B.Frame((1.50, 0, 2.075), (0, 1, 0), (1, 0, 0), (0, 0, 1)); k.bolts(F, [(s * .86, 0) for s in X], r=.032, h=.022)
    # cheeks: thick plates that stand out in front and above, a raised rim, bolts round the inner face and along the edge
    O = [(2.37, 1.02), (2.13, .52), (1.70, .34), (-1.85, .34), (-2.18, .80), (-2.18, 1.75), (-1.80, 2.20), (1.70, 2.20), (2.25, 1.62)]
    for s in X:
        slabx(k, O, s * .97, s * 1.14, "red", wh=.022); F = B.Frame((0, s * .97, 0), (1, 0, 0), (0, 0, 1), (0, -s, 0)); c = V((1.5, 1.28))
        for a, b, n in ((O[7], O[8], 3), (O[8], O[0], 3), (O[0], O[1], 2), (O[1], O[2], 2)):
            a, b = V(a), V(b); k.bolts(F, [tuple((q := a + (b - a) * ((i + .5) / n)) + (c - q).normalized() * .105) for i in range(n)], r=.050, h=.040)
        for a, b, n in ((O[7], O[8], 3), (O[8], O[0], 3), (O[0], O[1], 2)): boltline(k, (a[0], s * 1.055, a[1]), (b[0], s * 1.055, b[1]), n, (a[1] - b[1], 0, b[0] - a[0]), r=.034, h=.026)
    # fenders: a sloped plate before, a flat one, a sloped one behind, a lip along the outside
    for s in X:
        Q = [(2.28, 1.62), (1.74, 2.20), (-1.70, 2.20), (-2.24, 1.70)]; N = []
        for i in range(4):
            a = [V((-(Q[j + 1][1] - Q[j][1]), Q[j + 1][0] - Q[j][0])).normalized() * -1 for j in range(3) if j in (i - 1, i)]; m = sum(a, V((0, 0))) / len(a); m /= m.length ** 2; N.append(m if m.y > 0 else -m)
        slabx(k, [tuple(V(q) + n * .075) for q, n in zip(Q, N)] + [tuple(V(q)) for q in reversed(Q)], s * 1.13, s * 2.34, "red", wh=.018)
        slabx(k, [(2.16, 1.70), (1.70, 2.18), (-1.67, 2.18), (-2.13, 1.76), (-2.13, 1.58), (-1.60, 2.02), (1.62, 2.02), (2.16, 1.52)], s * 2.27, s * 2.33, "gun", wh=.010)
        for (a, b), (i, j) in zip(((Q[0], Q[1]), (Q[1], Q[2]), (Q[2], Q[3])), ((2, 2), (4, 2), (2, 2))):
            a, b = V((a[0], s * 1.735, a[1])), V((b[0], s * 1.735, b[1])); d = (b - a).normalized(); F = B.Frame((a + b) / 2, d, (0, 1, 0), (0, 0, 1)); l = (b - a).length; k.bolts(F, [(((t + .5) / i - .5) * l * (.84 if i > 2 else 1.44) * (1.12 if i > 2 else 1), q * .50) for t in range(i) for q in X], r=.034, h=.098)
        F = B.Frame((-.2, s * 1.735, 2.275), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.rect(F, -1.05, -.25, -.34, .34, .026, "gun", h0=0, cut=.05, wh=.010, low=False); k.rect(F, -.05, 1.35, -.34, .34, .020, "red", h0=0, cut=.05, wh=.010, low=False); handle(k, F(-.78, 0, .02), F(-.52, 0, .02), (0, 0, .04), .016, "steel", low=False)
    # behind: a wide cooler under a ledge, two exhausts
    F = B.Frame((-2.10, 0, 1.375), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); vent(k, F, -.58, .58, -.27, .27, 6, h=.050, mat="steel", w=.06); [k.bolts(F, [(s * .86, z)], r=.036, h=.026) for s in X for z in (-.30, .30)]
    for s in X: drum(k, (-2.06, s * .80, 1.42), (-1, 0, .30), [(0, .10), (.26, .10), (.27, .118), (.34, .118), (.345, .085), (.20, .078)], "steel", n=10, nh=36, coarse=[(0, .10), (.34, .115), (.34, .082), (.22, .078)]); drum(k, (-2.06, s * .80, 1.42), (-1, 0, .30), [(.21, .08), (.225, .08)], "hole", n=10, nh=24, cap1=True, wh=.003)
    slabx(k, [(-2.08, .62), (-2.24, .72), (-2.24, .88), (-2.08, .94)], -.95, .95, "gun", wh=.014); k.mid = V((0, 0, 1.2))
    # the camera's block, a little off the middle
    k.group("kamera"); a = .42; n = V((math.cos(a), 0, math.sin(a))); q = V((CX, .50, CZ)) + n * R; drum(k, q, n, [(-.03, .165), (.045, .165), (.055, .150)], "steel", n=12, nh=40, cap1=True)
    slabx(k, [(q.x - .10, q.z - .13), (q.x + .20, q.z - .13), (q.x + .29, q.z - .06), (q.x + .29, q.z + .07), (q.x + .18, q.z + .15), (q.x - .10, q.z + .12)], q.y - .115, q.y + .115, "gun", wh=.014); c = V((q.x + .29, q.y, q.z + .005))
    drum(k, c, (1, 0, 0), [(-.01, .072), (.050, .072), (.056, .066), (.056, .052), (.02, .048)], "steel", n=10, nh=36, coarse=[(-.01, .072), (.056, .070), (.056, .050), (.02, .048)]); drum(k, c, (1, 0, 0), [(.015, .05), (.022, .05)], "hole", n=10, nh=24, cap1=True, wh=.003)
    k.box((q.x - .03, q.y - .215, q.z - .05), (q.x + .11, q.y - .10, q.z + .07), "steel", wh=.010)


def cover(k):
    """fills the belt so that nothing shows through; outside an armour plate over the wheels, drawn in so that the belt shows; the node stands at (0, 1.735, 1.0)"""
    k.group("skirt", mirror=True); D = V((0, 0, -1.0)); O = [(1.62, .22), (-1.52, .22), (-1.98, .60), (-1.98, 1.42), (-1.58, 1.80), (1.56, 1.80), (1.95, 1.44), (1.80, .50)]; k.loft([[V((x, y, z)) + D for x, z in O] for y in (-.50, .50)], "black", hide=range(8), wh=.02)
    I = [(1.46, .36), (-1.42, .36), (-1.80, .68), (-1.80, 1.34), (-1.50, 1.64), (1.44, 1.64), (1.74, 1.36), (1.63, .58)]; c = V((0, 1.0)); r = lambda i, y: [V((*(q := V(p) + (c - V(p)).normalized() * i), 0)).xzy + V((0, y, 0)) + D for p in I]
    for s in X:
        k.loft([r(0, s * .47), r(0, s * .555), r(.03, s * .585)], "red", cap0=False, wh=.014); F = B.Frame(V((0, s * .585, 0)) + D, (1, 0, 0), (0, 0, 1), (0, s, 0))
        k.bolts(F, [(x, z) for x in (-1.36, -.45, .45, 1.34) for z in (.50, 1.50)] + [(-1.62, 1.02), (1.56, 1.02)], r=.036, h=.026)
        for x in (-1.12, 0, 1.12): hoop(k, F, x, .98, .235, .285, .026, "gun", n=48, low=False, wh=.006); disc(k, F, x, .98, .225, .012, "gun", n=48, low=False, wh=.004); disc(k, F, x, .98, .10, .040, "steel", n=32, low=False, wh=.010); k.bolts(F, [(x + .165 * math.cos(t), .98 + .165 * math.sin(t)) for t in (i * math.pi / 3 for i in range(6))], r=.024, h=.030)
        for x in (-.56, .56): k.rect(F, x - .13, x + .13, .72, 1.24, .010, "hole", h0=-.02, cut=.02, wh=.003, low=False); [k.rect(F, x - .13, x + .13, z, z + .055, .030, "steel", h0=0, wh=.006, low=False) for z in (.76, .88, 1.00, 1.12)]


def build(k): hull(k); cover(k)


run("rocket-tank-hull-hand", "wanne", build)
