"""Pod 1, the way in (node podbod), the door's leaves (nodes l_d, r_d, their own space), the dark cap with its thick ring (node pod, four quarters) and the four spikes (node top, turning)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-pod-1"); from form import *; from teile_militaer import lab_door
GX, H_, TOP = 14.62, 3.30, 4.55


def sweep(k, prof, mat, seg=5, closed=True, **kw):
    """a quarter ring with the outline prof [(radius, height)]"""
    n = len(prof); A = [math.radians(90 * i / seg) for i in range(seg + 1)]; P = [V((r * math.cos(a), r * math.sin(a), z)) for a in A for r, z in prof]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(seg) for i in range(n)]; hide = [] if closed else [j * n + n - 1 for j in range(seg)]
    F += [tuple(range(n)), tuple(seg * n + i for i in range(n))]; k.solid(P, F, mat, hide=[*hide, len(F) - 2, len(F) - 1], soft=lambda i, j: i % n == j % n, **{"wh": .05, "fold": 1.5, **kw})


def build(k):
    k.stripe = ((.001, 1, 1), .62); k.group("vorn", mirror=True); e = lambda z: 45 - arch(z, HALF); w = math.degrees(math.asin((H_ + .66) / 14.5)); F = Frame((GX, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    door_frame(k, F, H_, TOP, w=.62, h=.30, depth=1.0, corner=.62); lab_door(k, 12.20, GX - .9, 10.9, half=H_, top=TOP, c=.42, pocket=7.05, lights=True)
    for s in (1, -1):
        tile(k, [(z, w, e(z)) if s > 0 else (z, -e(z), -w) for z in (.03, 1.8, 3.6, 5.24)], h=.16, cols=1); tile(k, [(z, g_(z), e(z)) if s > 0 else (z, -e(z), -g_(z)) for z in (5.33, 6.3, 7.16)], h=.16, cols=3, bolts=[(s * a, z) for a, z in ((2.0, 5.8), (2.0, 6.75), (18.4, 5.8), (20.0, 6.75))])
        back(k, [(s * 17.4, z) for z in (.02, 2, 4, 5.4)], .82)
    back(k, [(a, 5.45) for a in (-20, -10, 0, 10, 20)], .42); back(k, [(a, 7.21) for a in (-24, -12, 0, 12, 24)], .24); back(k, [(0, 5.3), (0, 7.3)], .22)

    # a leaf: its middle is the node's place, its front the original's (x = 0), its inner edge at +y; the twin is flipped
    k.group("blatt"); k.g["boden"] = -99; F = Frame((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.box((-.46, -1.75, -2.32), (-.10, 1.74, 2.36), "gun", wh=.03)
    for b0, b1, mat in ((-1.60, .30, "red"), (.38, 2.28, "red")): k.plate(F, shrink([(-1.72, b0), (1.60, b0), (1.60, b1), (-1.72, b1)], .03), -.01, mat, h0=-.16, wh=.03)
    k.rect(F, -1.70, 1.58, -2.28, -1.66, -.01, "stripe", h0=-.16, wh=.02); k.rect(F, 1.64, 1.74, -2.3, 2.34, -.03, "rubber", h0=-.16, wh=.01)
    for b0 in (-1.60, .38): [bolt(k, F, a, b0 + b, .06, -.02) for a in (-1.4, 1.3) for b in (.3, 1.6)]
    for b in (-.65, 1.33): k.rect(F, -1.0, .9, b - .13, b + .13, .0, "gun", h0=-.05, wh=.02, low=False)

    # ------------------------------------------------ the cap: a thick dark ring, a dome in it
    k.group("kappe"); sweep(k, [(5.35, 24.75), (5.9, 24.72), (6.35, 25.15), (6.58, 25.95), (6.38, 26.75), (5.85, 27.25), (5.15, 27.35), (4.6, 27.1)], "gun", closed=False); sweep(k, [(4.75, 27.0), (4.62, 27.75), (4.18, 28.65), (3.35, 29.45), (2.2, 30.0), (1.0, 30.25), (.05, 30.3), (.05, 27.0)], "black", closed=False, wh=.02)
    sweep(k, [(5.1, 24.35), (5.75, 24.35), (5.75, 24.78), (5.1, 24.78)], "steel", closed=False, wh=.05)
    for a in (22.5, 67.5):
        r = math.radians(a); d = V((math.cos(r), math.sin(r), 0)); t = V((-d.y, d.x, 0)); P = [(5.9, 24.62), (6.45, 25.08), (6.70, 25.95), (6.49, 26.83), (5.90, 27.36), (5.12, 27.47)]
        k.loft([[d * q + V((0, 0, z)) + t * s for q, z in P] + [d * 5.2 + V((0, 0, 26.0)) + t * s] for s in (-.30, .30)], "steel", hide=(5, 6), wh=.05)
    G = Frame((6.52 * math.cos(math.pi / 4), 6.52 * math.sin(math.pi / 4), 25.95), (-1, 1, 0), (0, 0, 1), (1, 1, 0)); G.u.normalize(); lamp_strip(k, G, -.62, .62, -.13, .13, h=.12, low=True, w=.12)
    for a in range(9, 90, 18): r = math.radians(a); bolt(k, Frame((5.52 * math.cos(r), 5.52 * math.sin(r), 27.30), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 0, 0, .09, 0)
    for a in (0, 90): r = math.radians(a); d = V((math.cos(r), math.sin(r), 0)); P = [d * q + V((0, 0, z)) for q, z in ((4.72, 27.6), (4.2, 28.68), (3.36, 29.5))]; [edge_beam(k, p, q, .16, "gun", out=d + V((0, 0, .8)), h=.10, cap0=False, wh=.03) for p, q in zip(P, P[1:])]
    # what turns: a flat ring on the dome and on it four spikes in their sockets (0 is the node's height, 30.09)
    k.group("kranz"); k.g["boden"] = -99; sweep(k, [(2.35, -.40), (3.62, -.62), (3.62, -.42), (3.45, -.20), (2.55, .02), (2.35, .02)], "gun", closed=False)
    k.group("dorn"); k.g["boden"] = -99; x = 2.12 * math.sqrt(2) / math.sqrt(2); c = (x, x); Rg = lambda r, z, n=8: ring(n, r, z, 22.5, c)
    k.loft([Rg(.40, -.95), Rg(.40, .1)], "steel", cap0=False, cap1=False, wh=.02); k.loft([Rg(.66, -.02, 6), Rg(.78, .12, 6), Rg(.78, 1.05, 6), Rg(.60, 1.30, 6)], "gun", wh=.05); k.loft([Rg(.50, 1.25), Rg(.50, 1.62), Rg(.42, 1.72)], "steel", cap0=False, wh=.04)
    k.loft([Rg(.37, 1.6, 6), Rg(.29, 4.6, 6)], "red", cap0=False, cap1=False, wh=.03); k.loft([Rg(.31, 4.52, 6), Rg(.33, 4.62, 6), Rg(.26, 4.78, 6), Rg(.02, 10.95, 6)], "steel", cap0=False, wh=.02)
    for a in range(0, 360, 60): r = math.radians(a + 52.5); bolt(k, Frame((c[0] + .675 * math.cos(r), c[1] + .675 * math.sin(r), .58), (-math.sin(r), math.cos(r), 0), (0, 0, 1), (math.cos(r), math.sin(r), 0)), 0, 0, .09, 0)


main("pod-1-front-hand", "bau-pod-1/vorn", build); f_ = "bau-pod-1/vorn"; quarters(f_, "kappe"); twin(f_, "vorn", "0", at=AX)
for a in (0, 90, 180, 270): twin(f_, "kranz", str(a), rot(a)); twin(f_, "dorn", str(a), rot(a))
