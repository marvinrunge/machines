"""Pod 1, foot: a corner (dark arch, plates inside it, claw with its steel spike; four times) and the wall between two corners (three times)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-pod-1"); from form import *


def build(k):
    k.group("ecke"); k.g["proben"] = 15; T = [math.radians(v) for v in np.linspace(1.0, 179.0, 12)]; path = [(45 - AW * math.cos(t), max(.06, AH * math.sin(t))) for t in T]
    back(k, path, 1.0, h=-.04); pipe(k, [S(a, z, .10) for a, z in path], .50, "gun", n=6, cap=(False, False), rings=[(i, .5) for i in (3, 8)], wh=0)
    A2, H2 = 13.2, 6.5; a2 = lambda z, d=0.: (A2 + d * 3.6) * math.sqrt(max(0., 1 - (z / (H2 + d)) ** 2)) if z < H2 + d else 0.; c = .11
    # the middle plate over the claw, the two beside it, the one above
    tile(k, [(z, 45 - w, 45 + w) for z, w in ((z, max(a2(z, -.04), .8)) for z in (.05, 1.6, 3.1, 4.4, 5.4, 6.1, 6.42))], h=.16, h0=-.2, lift=c, bolts=[(45 + s * a, z) for s in (1, -1) for a, z in ((11.6, 1.0), (9.8, 3.4), (6.0, 5.1))])
    for s in (1, -1):
        rows = [(z, max(a2(z, .05), g_(z)), arch(z, -HALF)) for z in (.05, 1.6, 3.1, 4.4, 5.4, 6.1, 6.6, 7.3)]; tile(k, [(z, 45 + l, 45 + r) if s > 0 else (z, 45 - r, 45 - l) for z, l, r in rows], h=.16, h0=-.2, lift=c, cols=2, bolts=[(45 + s * a, z) for a, z in ((15.4, .8), (20.8, .8), (3.0, 6.95), (15.6, 6.8))])
    tile(k, [(z, 45 - w, 45 + w) for z, w in ((z, max(arch(z, -HALF), .8)) for z in (7.4, 8.7, 9.8, 10.7, 11.3, 11.66))], h=.16, h0=-.2, lift=c, cols=4, bolts=[(45 + s * a, z) for s in (1, -1) for a, z in ((15.2, 7.9), (9.6, 10.0))])
    back(k, [(45 + A2 * math.cos(t), max(.05, H2 * math.sin(t))) for t in np.linspace(.02, math.pi - .02, 9)], .26, h=.02); back(k, [(45 + a, 7.35) for a in (-19, -10, 0, 10, 19)], .24, h=.02); back(k, [(45, 6.4), (45, 7.4)], .2, h=.02)
    F = on(45, 9.35, .16 + c); vents(k, F, -.95, .95, -.75, .75, n=4, h=.12, low=False); F = on(45, 4.75, .16 + c); vents(k, F, -1.05, 1.05, -.48, .48, n=3, h=.12, low=False); lamp_strip(k, on(45, 7.95, .16 + c), -.55, .55, -.11, .11, h=.07, low=False)
    # the claw
    d = V((1, 1, 0)).normalized(); u = V((-1, 1, 0)).normalized(); R = lambda r, z, w, n=7: [d * r + u * (math.cos(math.tau * (i + .5) / n) * w) + V((0, 0, max(.03, z + math.sin(math.tau * (i + .5) / n) * w))) for i in range(n)]
    k.loft([R(16.3, 2.15, 2.0), R(17.55, 2.15, 2.0), R(17.75, 2.10, 1.82)], "gun", cap0=False, cap1=False, wh=.06); k.loft([R(17.2, 2.05, 1.62), R(18.3, 1.72, 1.52), R(19.2, 1.32, 1.18), R(19.75, 1.08, .92)], "black", cap0=False, cap1=False, wh=.05)
    k.loft([R(19.5, 1.08, 1.10), R(19.85, 1.02, 1.04), R(19.95, .98, .86)], "steel", cap0=False, cap1=False, wh=.04); k.loft([R(19.8, .98, .78), R(21.4, .56, .42), R(23.1, .16, .03)], "steel", cap0=False, wh=.02)
    for a in (30, 90, 150): a = math.radians(a); n = u * math.cos(a) + V((0, 0, math.sin(a))); bolt(k, Frame(d * 17.66 + V((0, 0, 2.12)) + n * 1.62, u, V((0, 0, 1)), d), 0, 0, .10, .10)

    # ------------------------------------------------ the wall between two corners, looking along +x
    k.group("wand", mirror=True); k.g["proben"] = 15; e = lambda z: 45 - arch(z, HALF)
    tile(k, [(z, -e(z), e(z)) for z in (.02, .45, .78)], "gun", h=.36, cols=6, wh=.07)
    for s in (1, -1): tile(k, [(z, g_(z), e(z)) if s > 0 else (z, -e(z), -g_(z)) for z in (.86, 2.4, 4.0, 5.6, 7.16)], h=.16, cols=3, bolts=[(s * a, z) for a, z in ((2.0, 1.4), (2.0, 6.6), (17.4, 1.4), (20.2, 6.6))])
    back(k, [(0, z) for z in (.5, 3, 5, 7.3)], .24); back(k, [(a, .82) for a in (-20, -10, 0, 10, 20)], .22); back(k, [(a, 7.21) for a in (-24, -12, 0, 12, 24)], .24)
    F = on(0, 3.9, .16); vents(k, F, -1.7, 1.7, -.95, .95, n=5, h=.22); F = on(13.2, 3.7, .16); bundle(k, F, 0, -2.85, 2.2, r=.15, n=2, pitch=.46, h=.18, sides=5)


main("pod-1-foot-hand", "bau-pod-1/fuss", build); quarters("bau-pod-1/fuss", "ecke"); quarters("bau-pod-1/fuss", "wand", 3, 90)
