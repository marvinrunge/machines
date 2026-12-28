"""Military Factory 4, one of the twin chimneys (node Chimneys): a six-sided red casing, open at the back where fat ribs bulge out, a ribbed black flue in it.
Drawn about its own middle with its plane of symmetry along x (the high side in front); it stands turned by 45 degrees. The hot funnel stays the original's part."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_militaer import *
Z0, ZL, ZH, ZT, R, RF = 3.24, 21.8, 26.07, 33.63, 3.82, 3.09; dirs = lambda i: V((math.cos(math.pi / 3 * i), math.sin(math.pi / 3 * i), 0)); C = lambda i, z, r=R: dirs(i) * r + V((0, 0, z)); top = lambda i: ZH if i % 6 in (0, 1, 5) else ZL


def rib(k, z0, z1, h=.62):
    """a fat roll round the back edge (corner 3), its ends rounded off on the two neighbouring walls"""
    H = z1 - z0; prof = [(-.12, 0), (.35, .02), (.80, .16), (1., .42), (.92, .70), (.55, .94), (-.12, 1.)]; e = R * math.cos(math.pi / 6); n2, n3 = [V((math.cos(a), math.sin(a), 0)) for a in (math.radians(150), math.radians(210))]; st = []
    for u, t in ((.13, .30), (.22, .85), (.50, 1.)): st.append((C(2, 0).lerp(C(3, 0), u), n2, t))
    st.append((C(3, 0), V((-1.155, 0, 0)), 1.)); st += [(V((p.x, -p.y, 0)), V((n.x, -n.y, 0)), t) for p, n, t in reversed(st[:3])]
    k.loft([[p + n * (x * h * t) + V((0, 0, z0 + H * (.5 + (z - .5) * (.72 + .28 * t)))) for x, z in prof] for p, n, t in st], "extra", wh=.05, fold=2.5, hide=range(6, 7 * 7 - 1, 7))


def build(k):
    k.stripe = ((1, .001, 1), .62); k.group("turm", mirror=True); k.mid = V((0, 0, 14))
    for i in range(6): j = i + 1; face(k, [C(i, Z0), C(j, Z0), C(j, top(j)), C(i, top(i))], dirs(i) + dirs(j))
    W_ = lambda i: wall(C(i, Z0), C(i + 1, Z0), C(i + 1, top(i + 1)), C(i, top(i)), dirs(i) + dirs(i + 1))
    # the front: great plates folded round corner 0, below them a lit slot in a dark recess
    fold = lambda z0, z1, u=1., h=.20, mat="red": k.skin([[C(0, z0).lerp(C(1, z0), u), C(0, z0), C(0, z1), C(0, z1).lerp(C(1, z1), u)], [C(0, z0), C(0, z0).lerp(C(5, z0), u), C(0, z1).lerp(C(5, z1), u), C(0, z1)]], h, mat, inset=.05, wh=.05)
    fold(Z0, 10.6); fold(10.6, 17.4); fold(17.4, ZH - .9); fold(ZH - .9, ZH + .02, h=.30)
    for i in (0, 5):
        F, q, H = W_(i); s = 1 if (F.u.dot(dirs(1 if i == 0 else 5) - dirs(0))) > 0 else -1; a0, a1 = sorted((s * .1, s * 1.2))
        k.rect(F, a0 - .35, a1 + .35, 9.4, 13.4, .30, "gun", h0=.12, cut=.4, wh=.05); k.rect(F, a0 - .08, a1 + .08, 9.75, 13.05, .22, "hole", h0=.29 - .1, cut=.25, wh=.01, low=False); k.rect(F, a0 + .15, a1 - .15, 10.1, 12.7, .345, "lamp", h0=.2, wh=.03, cut=.15, low=False); y0, y1 = sorted((s * .1, s * 1.35)); vents(k, F, y0, y1, 20.0, 21.3, n=3, h=.32); [bolt(k, F, s * a, b, .085, .20) for a, b in ((1.45, .5), (1.45, 6.8), (1.45, 7.9), (1.45, 13.7), (1.45, 14.7), (-1.4, 14.7), (-1.4, .5))]
    # the flanks: one red wall under the slanting top, with a second layer
    for i in (1, 4):
        F, q, H = W_(i); courses(k, F, q, [[], [], []], [0, 5.1, 12.6, 30], h=.18, bolts=.085); P = [cut(q, 1, None, 1e3)][0]
        a, b = C(1 if i == 1 else 5, ZH), C(2 if i == 1 else 4, ZL); edge_beam(k, a, b, .22, "red", out=(0, 0, 1), cap0=False, cap1=False)
    # the back: a dark wall in a red frame, six ribs
    for i in (2, 3):
        F, q, H = W_(i); s = 1 if F.u.dot(dirs(3) - dirs(2 if i == 2 else 4)) > 0 else -1; o = lambda a: s * a; e = -1.91
        armour(k, F, [(o(e), 0), (o(1.91), 0), (o(1.91), 1.15), (o(-.9), 1.15), (o(-1.35), 1.7), (o(e), 1.7)], h=.20); armour(k, F, [(o(e), H - 2.1), (o(-1.2), H - 2.1), (o(-.8), H - 1.45), (o(1.91), H - 1.45), (o(1.91), H - .05), (o(e), H - .05)], h=.20, bolts=.08); armour(k, F, [(o(e), 1.72), (o(-1.62), 1.72), (o(-1.62), H - 2.12), (o(e), H - 2.12)], h=.20, gap=.02)
        k.rect(F, *sorted((o(-.55), o(.75))), .28, .86, .24, "hole", h0=.1, cut=.12, wh=.01, low=False)
    p = (ZL - 1.55 - (Z0 + 1.25)) / 6
    for j in range(6): rib(k, Z0 + 1.25 + p * j + .16, Z0 + 1.25 + p * (j + 1) - .10)
    b = lambda i: edge_beam(k, C(i, ZL), C(i + 1, ZL), .24, "red", cap0=False, cap1=False); b(2); b(3)
    # the flue: black, with upright ribs in the maps, two bands and a collar
    k.fine = .75; ring = lambda r, z: [C(i, z, r) for i in range(6)]; low = [C(i, z, RF) for i, z in enumerate((25.0, 25.0, 21.6, 21.6, 21.6, 25.0))]; k.loft([low, ring(RF, ZT - .3)], "black", cap0=False, cap1=False, wh=.06)
    for i in range(6):
        F, _, H = wall(C(i, 21.6, RF), C(i + 1, 21.6, RF), C(i + 1, ZT, RF), C(i, ZT, RF), dirs(i) + dirs(i + 1))
        for a in (-1.08, -.36, .36, 1.08): k.rect(F, a - .17, a + .17, 0, ZT - 21.6 - .9, .12, "gun", h0=-.03, wh=.05, low=False)
    for z in (27.6, 30.6): k.loft([ring(RF - .1, z - .28), ring(RF + .24, z - .28), ring(RF + .24, z + .28), ring(RF - .1, z + .28)], "gun", cap0=False, cap1=False, wh=.06)
    k.loft([ring(RF - .05, ZT - .95), ring(RF + .30, ZT - .95), ring(RF + .30, ZT - .12), ring(RF + .16, ZT + .04), ring(2.42, ZT + .04), ring(2.30, ZT - .08)], "steel", cap0=False, cap1=False, wh=.06); k.loft([ring(2.32, ZT), ring(2.18, ZT - 1.0)], "hole", cap0=False, cap1=False, wh=.01); k.loft([ring(2.05, ZT - 1.0), ring(2.2, ZT)], "hole", cap0=False, cap1=False, wh=.01, low=False)


main("military-factory-4-chimney-hand", "bau-military-factory4/turm", build)
turned("bau-military-factory4/turm", "turm", "turm1", 45, (0, 0, 0)); turned("bau-military-factory4/turm", "turm", "turm2", -45, (0, 7.93, 0))
