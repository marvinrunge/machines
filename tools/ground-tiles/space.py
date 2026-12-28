"""The space stations (suicide, guns, space) and the hulk in deep space: bolted decks, bulkheads, grilles, lamps and the great seal."""
import numpy as np
from kit import Mat, Tile, box, ellipse, polygon, ss

DECK = Mat((.480, .520, .490), (.330, .360, .345), (.610, .640, .600), metal=.55, rough=.50)
SLATE = Mat((.375, .405, .445), (.250, .270, .305), (.490, .520, .560), metal=.55, rough=.48)
BLUE = Mat((.065, .160, .400), (.030, .085, .240), (.120, .255, .540), rough=.46, paint=1, under=(.42, .44, .48), vary=1.2)
LEMON = Mat((.800, .740, .055), (.520, .470, .035), (.900, .840, .140), rough=.50, paint=1)
BRASS = Mat((.520, .470, .360), (.310, .270, .190), (.700, .650, .520), metal=.85, rough=.36)
VIOLET = Mat((.300, .275, .330), (.185, .165, .210), (.415, .390, .445), metal=.45, rough=.50)
PALE = Mat((.640, .640, .630), (.440, .440, .430), (.790, .790, .775), metal=.55, rough=.42)
BRONZE = Mat((.545, .415, .235), (.345, .250, .130), (.700, .560, .340), metal=.55, rough=.46)
FEATHER = Mat((.500, .480, .430), (.330, .310, .270), (.640, .615, .560), metal=.55, rough=.45)
BONE = Mat((.770, .760, .720), (.560, .540, .490), (.880, .870, .840), rough=.55, metal=.2)


def lay(t, plates, mat, **k):
    """plates as (x0, y0, x1, y1, bolts across, bolts down[, inset])"""
    for x0, y0, x1, y1, nx, ny, *q in plates:
        t.plate(x0, y0, x1, y1, mat, **k)


def screw(t, plates, r=1.05, inset=3., **k):
    for x0, y0, x1, y1, nx, ny in plates:
        if nx:
            t.around(x0, y0, x1, y1, nx, ny, inset, r, **k)


def blobs(t, X, Y, spots, seed, ragged=.55, soft=.16):
    """patches of another colour at the given places (x, y, half width, half height), their borders torn by noise"""
    o = np.full(X.shape, -9., np.float32)
    for x, y, a, b in spots:
        for dx in (-128, 0, 128):
            for dy in (-128, 0, 128):
                if -b * 2 < y + dy < 128 + b * 2 and -a * 2 < x + dx < 128 + a * 2:
                    o = np.maximum(o, 1 - np.hypot((X - x - dx) / a, (Y - y - dy) / b))
    return ss(-soft, soft, o + ragged * t.noise(8, seed=seed, oct=5, gain=.6))


# ---- decks
def spflr1(size):
    t = Tile(size, 21, deck=DECK)
    P = [(0, 0, 70.2, 29.3, 3, 2), (70.2, 0, 94.2, 29.3, 2, 2), (94.2, 0, 128, 29.3, 3, 2), (0, 29.3, 33.8, 42, 3, 2), (0, 42, 33.8, 98.2, 2, 4),
         (33.8, 29.3, 94.2, 73.5, 3, 2), (33.8, 73.5, 94.2, 98.2, 2, 2), (94.2, 29.3, 128, 98.2, 2, 5), (0, 98.2, 33.8, 128, 3, 3), (33.8, 98.2, 72.3, 128, 4, 2), (72.3, 98.2, 128, 128, 3, 2)]
    lay(t, P, "deck", gap=.34, bev=.6, deep=.5, tilt=.10)
    screw(t, P)
    X, Y = t.everywhere()
    t.tint.append((blobs(t, X, Y, [(18, 47, 8, 6), (112, 112, 20, 9), (60, 60, 9, 8), (100, 80, 9, 9)], 61, .8, .4), (.52, .50, .42), .45))
    return t.finish(rust=.20, dirt=.95, scratch=1.5, cloud=.9)


def spflr2(size):
    t = Tile(size, 22, deck=SLATE)
    P = [(0, 0, 29, 33.8, 3, 3), (29, 0, 86, 33.8, 5, 2), (86, 0, 98, 33.8, 2, 3), (98, 0, 128, 70.2, 2, 4), (0, 33.8, 29, 71.8, 2, 4), (0, 71.8, 29, 128, 2, 4), (29, 33.8, 53.8, 61.8, 3, 2),
         (53.8, 33.8, 98, 61.8, 4, 2), (29, 61.8, 53.8, 93.6, 3, 2), (53.8, 61.8, 98, 93.6, 4, 2), (98, 70.2, 128, 93.6, 2, 2), (29, 93.6, 98, 128, 5, 2), (98, 93.6, 128, 128, 2, 4)]
    lay(t, P, "deck", gap=.34, bev=.6, deep=.5, tilt=.10)
    screw(t, P, 1.)
    X, Y = t.everywhere()
    t.tint.append((blobs(t, X, Y, [(40, 16, 15, 17), (14, 52, 11, 20), (12, 92, 10, 17), (62, 45, 26, 16), (72, 74, 22, 14), (40, 76, 12, 14), (105, 84, 9, 8), (112, 118, 5, 8), (6, 6, 8, 5)], 62, .6, .34), (.400, .352, .275), .66))
    return t.finish(rust=.32, dirt=1., scratch=1.4, cloud=.9)


def grille(t, x0, y0, x1, y1, n, bar, mat, z=.3, deep=-2.6):
    """crossed bars over the dark, n to the tile's whole side"""
    w, X, Y = t.window(x0, y0, x1, y1)
    p = 128 / n
    u, v = np.abs((X / p) % 1 - .5) * p, np.abs((Y / p) % 1 - .5) * p
    d = np.minimum(p / 2 - u, p / 2 - v) - bar / 2            # below zero: on a bar
    lower = (p / 2 - v) < bar / 2                              # the bars across lie over those that run down
    inside = np.maximum(np.maximum(x0 - X, X - x1), np.maximum(y0 - Y, Y - y1))
    t.put(w, inside, deep, "black", 0)
    t.put(w, np.maximum(d, inside), z + t.bevel(np.maximum(d, -9), .45, .4) - .28 * ~lower, mat, -.05)


def dish(t, cx, cy, mat, r=46., hub=23.):
    """the round hatch: a fat ring in four pieces, and the dome in its middle"""
    t.disc(cx, cy, r + .8, mat="black", z=-.6, deep=0)
    t.ring(cx, cy, hub + 3, r, mat, z=1.2, tube=3.4, bev=1.2, deep=.9, tone=.05)
    t.disc(cx, cy, hub + 3.2, mat="black", z=-.4, deep=0)
    t.disc(cx, cy, hub, mat=mat, z=1., bev=1., deep=.8, dome=4.6, tone=.15)
    for a in range(4):
        c, s = np.cos(a * np.pi / 2), np.sin(a * np.pi / 2)
        t.groove(cx + c * (hub + 3.4), cy + s * (hub + 3.4), cx + c * (r - .3), cy + s * (r - .3), .7, 1.1, "joint", .5)


def spflr3(size):
    t = Tile(size, 23, bars=Mat((.120, .160, .235), (.065, .085, .130), (.200, .250, .340), metal=.35, rough=.5, paint=.6, wear=.12), dish=Mat((.330, .330, .325), (.190, .190, .188), (.480, .478, .468), metal=.75, rough=.42))
    grille(t, 0, 0, 128, 128, 26, 1.85, "bars")
    for x0, y0, x1, y1 in ((0, 0, 128, 5), (0, 122, 128, 128), (0, 0, 4.2, 128), (123.6, 0, 128, 128)):
        t.plate(x0, y0, x1, y1, "gun", z=1.1, gap=.5, bev=.6, deep=.5, tone=.1)
    for x0, y0, x1, y1 in ((58.4, 0, 60.6, 14), (63.6, 0, 65.8, 14), (59, 110, 61.2, 128), (63.8, 110, 66, 128), (0, 60, 14.5, 62), (0, 64.6, 14.5, 66.6), (110, 60, 128, 62), (110, 64.6, 128, 66.6)):
        t.plate(x0, y0, x1, y1, "bolt", z=1.6, gap=.15, bev=.6, deep=.45, tone=.2)
    for x in (4, 58, 66.5, 124):
        t.bolt(x, 3, .9); t.bolt(x, 125, .9)
    for y in (57, 69.5):
        t.bolt(2.2, y, .9); t.bolt(125.8, y, .9)
    dish(t, 62.2, 61.8, "dish")
    return t.finish(rust=.22, dirt=1., scratch=1.4)


def spflr4(size):
    """the machine hatch: four openings with rams, and the three-armed plate over them"""
    t = Tile(size, 24, frame=Mat((.330, .325, .325), (.200, .196, .198), (.460, .455, .450), metal=.7, rough=.45), pale=PALE, blue=Mat((.100, .150, .235), (.055, .085, .140), (.180, .245, .350), metal=.3, rough=.45, paint=.8),
             acid=Mat((.640, .800, .040), (.420, .540, .030), (.760, .900, .120), rough=.48, paint=1), lamp=Mat((.85, .78, .62), rough=.3, wear=0, dirt=.3))
    for q in ((0, 0, 69, 9), (69, 0, 128, 9), (0, 120, 44, 128), (44, 120, 128, 128), (0, 9, 10.5, 55), (0, 55, 10.5, 120), (118, 9, 128, 32), (118, 32, 128, 91), (118, 91, 128, 120)):
        t.plate(*q, "frame", z=1.6, gap=.3, bev=.7, deep=.6)
    for x, y in ((4, 4), (124, 4), (4, 124), (124, 124), (65, 4), (73, 4), (40, 124), (48, 124), (4, 51), (4, 59), (124, 28), (124, 36), (124, 87), (124, 95)):
        t.bolt(x, y, 1.2, kind="hex")
    t.plate(10.5, 8.5, 118, 120.5, "pale", z=.9, gap=.6, bev=.6, deep=.5, tone=.1)
    for sx in (0, 1):
        for sy in (0, 1):
            X_ = lambda x: 127 - x if sx else x
            Y_ = lambda y: 128 - y if sy else y
            t.shape([(X_(a), Y_(b)) for a, b in ((43, 10.4), (57.5, 21), (57.5, 64), (12, 64), (12, 30.5))], "black", z=-4.2, bev=.3, deep=0)
            for (ax, ay), (bx, by) in (((43, 18.6), (50, 42)), ((32.2, 24.4), (43, 44)), ((22, 31.2), (36, 46))):
                t.pipe(X_(ax), Y_(ay), X_(bx), Y_(by), .75, "bolt", z=-1.4, tone=.2)
                t.pipe(X_((ax + bx) / 2), Y_((ay + by) / 2), X_(bx), Y_(by), 1.5, "gun", z=-1.8, bands=(.05,))
                t.disc(X_(ax), Y_(ay), 1.7, mat="bolt", z=-.6, bev=.6, dome=.8, tone=.3)
            t.disc(X_(23), Y_(47.5), 5., 6., mat="gun", z=-2.4, bev=1., deep=.9)
            t.disc(X_(23), Y_(47.5), 3.4, 4.4, mat="lamp", z=-1.6, bev=1., dome=1.)
            for x, y in ((27, 15), (51, 11.5), (14.8, 25)):
                t.bolt(X_(x), Y_(y), 1.1)
    t.plate(57.5, 8, 70, 121, "blue", z=.5, gap=.4, bev=.6, deep=.5)
    for y in (11.5, 116.5):
        t.bolt(60.5, y, 1.2, "lamp"); t.bolt(66.8, y, 1.2, "lamp")
    for y in (28.6, 33.2, 37.6, 90.4, 95, 99.6):
        t.bolt(63.6, y, 1., "lamp")
    P = [(38, 30), (45, 31.5), (53, 37), (68, 42.5), (80, 47.5), (89, 56.5), (104, 57.5), (108, 61), (108, 72), (104, 75.5), (89, 76.5), (80, 82), (68, 86), (53, 92), (45, 99), (38, 99), (29.5, 89.5), (34.5, 81), (34.5, 49), (29.5, 40)]
    t.shape(P, "pale", z=2.8, bev=1.4, deep=1.3, tone=-.15, grow=.4)
    t.ring(61, 65.5, 9.6, 12.4, "gun", z=3.1, tube=.5)
    t.disc(61, 65.5, 10, mat="black", z=1.2, deep=0)
    for x, y in ((57, 60.8), (62, 60.8), (67.5, 61.8), (53, 65.6), (59, 65.6), (64, 65.6), (57, 70.6), (62, 70.6), (67.5, 69.6)):
        t.disc(x, y, 1.75, mat="lamp", z=2., bev=.7, dome=.9)
    for x, y in ((38.3, 38.6), (68.4, 49), (40.6, 64.6), (103.4, 65.6), (68.4, 80.4), (40.6, 88.6)):
        t.bolt(x, y, 1.9, "gun", kind="hex")
    t.plate(108.6, 56.4, 125.4, 75.6, "acid", z=3.1, gap=.2, bev=.6, deep=.5, tone=0)
    t.stripes(108.6, 56.4, 125.4, 75.6, 7.2, -1., .1, a="acid")
    return t.finish(rust=.15, dirt=.9, scratch=1.1)


# ---- bulkheads
def spwal1(size):
    t = Tile(size, 25, beam=VIOLET, olive=Mat((.200, .235, .130), (.105, .125, .065), (.285, .320, .190), rough=.66, paint=.6), blue=Mat((.230, .385, .620), (.115, .205, .370), (.330, .500, .730), rough=.52, paint=1), hole=Mat((.105, .120, .060), rough=.9, wear=0))
    t.plate(17, 7, 59, 121, "olive", z=-1.4, gap=0, deep=0, tone=0)
    t.plate(73, 7, 128, 121, "blue", z=-1.4, gap=0, deep=0, tone=0)
    for a, b in ((16.5, 26.5), (59.5, 69.5), (101, 111)):
        t.plate(41, a, 59, b, "gun", z=-.2, gap=.2, bev=.7, deep=.6, tone=-.2)
        t.groove(43, (a + b) / 2, 56, (a + b) / 2, .5, .4)
    t.plate(0, 7, 17.4, 121, "beam", z=.9, gap=.1, bev=.8, deep=.7)
    for y in (16.5, 48.5, 80.5, 112):
        t.disc(9.2, y, 5.6, 9.6, mat="beam", z=.5, bev=.8, deep=.6, tone=-.3)
        t.disc(9.2, y, 4.7, 8.6, mat="hole", z=-1.6, deep=0)
        t.bolt(2.4, y, .9)
    t.plate(59, 7, 73.4, 121, "beam", z=.7, gap=.1, bev=.8, deep=.7)
    t.plate(59.4, 41, 73, 87, "beam", z=1.15, gap=.1, bev=.7, deep=.5, tone=-.12)
    for y in (36, 49, 79, 91.5):
        t.bolt(62, y, .95); t.bolt(70.2, y, .95)
    for y in (13, 115):
        q = np.array([112.5, y]); e = np.array([77., 65.]); u = (e - q) / np.hypot(*(e - q)); n = np.array([-u[1], u[0]]) * 4.6
        t.shape([q - u * 6 + n, e + u * 3 + n, e + u * 3 - n, q - u * 6 - n], "beam", z=.6 + (y > 60) * .2, bev=.8, deep=.7, tone=.08)
        for s in (.10, .27, .44, .62, .82):
            t.bolt(*(q + (e - q) * s), .95)
    t.disc(77.2, 65, 4.8, mat="beam", z=1.2, bev=.9, deep=.7)
    t.bolt(77.2, 65, 1.5, kind="hex")
    for a, b in ((0, 7.4), (120.6, 128)):
        t.plate(0, a, 112.6, b, "beam", z=1.1, gap=.15, bev=.7, deep=.6)
        for x in (5.4, 31.5, 43, 69.6, 80.4, 107):
            t.bolt(x, (a + b) / 2 + .4, 1.05)
    for a, b in ((0, 17.6), (110.4, 128)):
        t.plate(112.6, a, 128, b, "beam", z=1.5, gap=.2, bev=.8, deep=.7, tone=.1)
        for x in (116, 125.4):
            t.bolt(x, 13.2 if a == 0 else 114.8, 1.15)
    return t.finish(rust=.18, dirt=1., scratch=1., run=.7)


BLUES = [(0, 0, 15.2, 14.8, 0, 0), (0, 14.8, 15.2, 69.4, 0, 0), (0, 69.4, 15.2, 110.4, 0, 0), (0, 110.4, 15.2, 128, 0, 0), (15.2, 0, 76.2, 14.8, 2, 2), (76.2, 0, 112.6, 14.8, 2, 2), (112.6, 0, 128, 14.8, 0, 0),
         (112.6, 14.8, 128, 110.4, 0, 0), (112.6, 110.4, 128, 128, 0, 0), (15.2, 14.8, 46.2, 55, 2, 3), (46.2, 14.8, 86.2, 55, 2, 3), (86.2, 14.8, 112.6, 55, 2, 3), (15.2, 55, 68.2, 110.4, 2, 2),
         (68.2, 55, 112.6, 90.4, 2, 2), (68.2, 90.4, 112.6, 110.4, 2, 2), (15.2, 110.4, 82, 128, 5, 2), (82, 110.4, 112.6, 128, 2, 2)]
EDGE = [(2.8, 18), (12, 12), (12, 66.4), (12, 72.6), (12, 107), (2.8, 113.4), (12, 125), (124.6, 3), (116, 18), (124.6, 18), (116, 66), (116, 107.4), (124.6, 107.4), (116, 113.6), (124.6, 113.6)]


def spwal2(size):
    t = Tile(size, 26, blue=BLUE, brass=BRASS)
    lay(t, BLUES, "blue", gap=.36, bev=.6, deep=.5, tilt=.08)
    screw(t, BLUES, 1., mat="brass")
    for x, y in EDGE:
        t.bolt(x, y, 1., "brass")
    return t.finish(rust=.16, dirt=.9, scratch=1.6, wear=1.05, run=.5)


HULK = [(0, 0, 71, 55.8, 0, 0), (71, 0, 128, 30.4, 0, 0), (71, 30.4, 128, 55.8, 0, 0), (0, 55.8, 42.2, 128, 0, 0), (42.2, 55.8, 71, 91.2, 0, 0), (71, 55.8, 128, 91.2, 0, 0), (42.2, 91.2, 128, 128, 0, 0)]
MOULD = [(105, 14, 22, 10), (100, 44, 26, 11), (36, 32, 13, 9), (32, 62, 10, 14), (58, 74, 14, 17), (94, 74, 20, 17), (9, 78, 8, 11), (22, 112, 15, 14), (72, 100, 14, 6), (108, 98, 14, 6)]


def welds(t, plates, mat, r=.45):
    """a thin bead of weld in the joints, broken here and there"""
    seen = set()
    for x0, y0, x1, y1, *_ in plates:
        for a in ((x0, y0, x1, y0), (x0, y0, x0, y1)):
            if a not in seen:
                seen.add(a)
                L = max(a[2] - a[0], a[3] - a[1]); s = 1.2
                while s < L - 2:
                    e = min(s + t.rng.uniform(6, 22), L - 1.2)
                    f = lambda q: (a[0] + (q if a[2] > a[0] else 0), a[1] + (q if a[3] > a[1] else 0))
                    t.pipe(*f(s), *f(e), r, mat, z=.62, flat=.9, rings=0, tone=t.rng.normal() * .3)
                    s = e + t.rng.uniform(.6, 4)


def hulk(size, seed, steel, joint, mould):
    t = Tile(size, seed, "gap", steel=steel, gap=joint, bead=Mat((.480, .440, .410), (.280, .230, .210), (.640, .610, .580), metal=.7, rough=.45))
    lay(t, HULK, "steel", gap=.75, bev=.7, deep=.6, tilt=.12)
    welds(t, HULK, "bead")
    X, Y = t.everywhere()
    if mould:
        t.tint.append((blobs(t, X, Y, MOULD, 63), mould, .80))
    return t


def spflr1d(size):
    t = hulk(size, 27, Mat((.300, .298, .296), (.205, .203, .203), (.400, .398, .392), metal=.55, rough=.52), Mat((.070, .066, .064), rough=.9, wear=0, dirt=0), None)
    return t.finish(rust=.16, dirt=.85, scratch=1.5)


def spwal2d(size):
    t = hulk(size, 28, Mat((.150, .212, .290), (.090, .130, .185), (.230, .300, .385), metal=.35, rough=.52, paint=.7, under=(.34, .35, .36)), Mat((.190, .062, .045), (.110, .035, .025), (.270, .100, .070), rough=.88, wear=0, dirt=.3), (.180, .200, .150))
    return t.finish(rust=.45, dirt=.8, scratch=1.5, run=.4, rust_colour=(.260, .090, .055))


def spwal3d(size):
    t = hulk(size, 29, Mat((.150, .212, .290), (.090, .130, .185), (.230, .300, .385), metal=.35, rough=.52, paint=.7, under=(.34, .35, .36)), Mat((.190, .062, .045), (.110, .035, .025), (.270, .100, .070), rough=.88, wear=0, dirt=.3), (.180, .200, .150))
    X, Y = t.everywhere()
    t.tint = [(m * ss(44, 47, np.hypot(X - 62, Y - 61.4)), c, a) for m, c, a in t.tint]
    t.ring(62, 61.4, 44.5, 47, "gap", z=.7, tube=.3)
    dish(t, 62, 61.4, "steel", 45, 23)
    return t.finish(rust=.45, dirt=.9, scratch=1.4, rust_colour=(.260, .090, .055))


# ---- the seal: a winged skull in a wreath
def emblem(t, cx, cy, s, wing="feather", wreath="bronze", bone="bone", dark="black", z=1.2):
    """drawn in a space where the wings reach from -30 to 30 and the skull stands about the middle; s scales it"""
    q = lambda P: [(cx + a * s, cy + b * s) for a, b in P]
    k = max(s, .45)
    for side in (-1, 1):
        f = lambda P: q([(a * side, b) for a, b in P])
        for i, P in enumerate((((9, -8.6), (29.8, -8), (28.8, -5.6), (26.8, -2.8), (9, -3.6)), ((9, -2.6), (27.4, -1.4), (26.6, .8), (24.4, 3.6), (9, 2.4)), ((9, 3.2), (23.8, 5.2), (23, 7.2), (20.8, 9.4), (8.6, 7.4)), ((8.4, 8.2), (18.8, 10.8), (17.8, 12.4), (15.4, 14), (6.6, 11.6)))):
            t.shape(f(P), dark, z=z - .1, bev=.2, deep=0, grow=.55 * k)
            t.shape(f(P), wing, z=z + 1.1 - .12 * i, bev=.7 * k, deep=.5 * k, tone=.85)
            t.shape(f(P), wing, z=z + .45 - .12 * i, bev=.5 * k, deep=-.35 * k, tone=-.30 - .10 * i, grow=-.75 * k)      # the vane, sunk in its bright rim
            a, d = np.array(f(P)[0]), np.array(f(P)[4])
            b, c = np.array(f(P)[1]), np.array(f(P)[3])
            for u in (.36, .66):
                e, g = a + (d - a) * u, b + (c - b) * u
                t.groove(*(e + (g - e) * .1), *(e + (g - e) * .84), .22 * k, .22 * k, None, .35 * k)
        t.shape(f(((1.5, 9.5), (4.2, 10.5), (7.4, 14.6), (5.8, 15.6), (2.4, 12.6))), wing, z=z + .4, bev=.5 * k, deep=.4 * k)
    t.disc(cx, cy, 11.4 * s, 13.4 * s, mat=dark, z=z + .3, deep=0)
    for i in range(26):
        a = (i + .5) / 26 * 2 * np.pi
        for off, turn in ((-1.0, .5), (1.0, -.5)):
            R = 1 + off * .055
            x, y = np.cos(a) * 9.9 * R, np.sin(a) * 11.9 * R
            d = a + np.pi / 2 * (1 if np.cos(a) < 0 else -1) + turn * (1 if np.cos(a) < 0 else -1)
            c_, s_ = np.cos(d), np.sin(d)
            P = [(x + c_ * u - s_ * v, y + s_ * u + c_ * v) for u, v in ((-1.7, 0), (-.5, .75), (.8, .6), (1.9, 0), (.8, -.6), (-.5, -.75))]
            t.shape(q(P), wreath, z=z + .9 + .2 * (off > 0), bev=.6 * k, deep=.5 * k, tone=t.rng.normal() * .3)
    t.disc(cx, cy + .2 * s, 8.3 * s, 10. * s, mat=dark, z=z + .5, deep=0)
    half = [(0, -10.8), (2.8, -10.4), (4.8, -8.4), (5.6, -5.4), (6., -3.2), (7.4, -.6), (7.3, 1.2), (5.6, 2.4), (4.3, 3.2), (4., 5.6), (2.6, 6.6), (0, 6.8)]
    t.shape(q(half + [(-a, b) for a, b in half[-2:0:-1]]), bone, z=z + 1.9, bev=2.4 * k, deep=1.7 * k, tone=.15)
    for side in (-1, 1):
        f = lambda P: q([(a * side, b) for a, b in P])
        t.shape(f(((.9, -.5), (2.4, -2.), (5., -3.4), (5.4, -1.6), (4.4, .2), (2., .8))), dark, z=z + .3, bev=.3 * k, deep=0)
        t.shape(f(((.3, -1.5), (2.2, -3.1), (5.9, -5.2), (6.4, -3.7), (4.8, -3.5), (2.3, -2.1), (.7, -.4))), bone, z=z + 2.5, bev=.7 * k, deep=.6 * k, tone=.55)      # brow
        t.shape(f(((4.4, .9), (6.9, -.2), (7.1, 1.), (5.2, 2.3), (3.6, 2.4))), bone, z=z + 2.3, bev=.7 * k, deep=.6 * k, tone=.45)      # cheekbone
        t.shape(f(((.25, 1.2), (.5, 1.1), (1.3, 3.2), (.4, 3.4))), dark, z=z + .4, bev=.2, deep=0)
        t.groove(*f(((3.9, 3.4),))[0], *f(((2.4, 5.2),))[0], .5 * k, .3 * k, None, -.6)
        t.shape(f(((2.3, 5.2), (3.9, 4.8), (3.7, 7.6), (2.9, 10.6), (2.5, 8))), dark, z=z + .4, bev=.2, deep=0, grow=.3 * k)
        t.shape(f(((2.3, 5.2), (3.9, 4.8), (3.7, 7.6), (2.9, 10.6), (2.5, 8))), bone, z=z + 1.9, bev=.6 * k, deep=.5 * k, tone=.6)      # fang
    for x in (-1.65, -.55, .55, 1.65):
        t.shape(q([(x - .48, 5.4), (x + .48, 5.4), (x + .38, 8.1), (x - .38, 8.1)]), dark, z=z + .4, bev=.2, deep=0, grow=.22 * k)
        t.shape(q([(x - .48, 5.4), (x + .48, 5.4), (x + .38, 8.1), (x - .38, 8.1)]), bone, z=z + 1.7, bev=.35 * k, deep=.3 * k, tone=.35)
    t.groove(*q([(-.6, -10.6)])[0], *q([(.5, -7.8)])[0], .22 * k, .25 * k, dark, 0)      # a crack in the crown
    t.groove(*q([(.5, -7.8)])[0], *q([(-.3, -6)])[0], .2 * k, .25 * k, dark, 0)


GLYPHS = ((((0, 0), (0, 1)), ((0, .5), (.7, 0)), ((.3, .45), (.8, 1))), (((.4, 0), (0, .5)), ((0, .5), (.8, .5)), ((.8, .5), (.3, 1))), (((0, .1), (.9, .1)), ((.5, .1), (.2, 1)), ((.1, .5), (.8, .5))), (((.8, 0), (.1, .9)), ((.4, .5), (.9, .9)), ((.1, .2), (.5, .2))),
          (((0, 0), (.1, .8)), ((.1, .8), (.7, .9)), ((.7, .9), (.8, 0))), (((.1, 0), (.8, .3)), ((.8, .3), (.1, .6)), ((.4, .4), (.6, 1))), (((0, 1), (.1, 0)), ((.1, 0), (.8, .8)), ((.8, .8), (.9, 0))), (((.1, 0), (.1, 1)), ((.1, .5), (.8, .5)), ((.8, 0), (.8, 1))))


def plaque(t, x0, y0, x1, y1, n, mat="bronze", z=1.3):
    """the bronze plate with the race's letters punched in"""
    t.plate(x0 - .7, y0 - .7, x1 + .7, y1 + .7, "black", z=z - .5, gap=0, deep=0, r=2.5)
    t.plate(x0, y0, x1, y1, mat, z=z, gap=0, bev=.8, deep=.7, r=2.2, tone=.05)
    h = (y1 - y0) * .56
    step = (x1 - x0 - h * 1.2) / n
    for i in range(n):
        x, y = x0 + h * .75 + step * i, (y0 + y1) / 2 - h / 2
        for (ax, ay), (bx, by) in GLYPHS[(i * 3 + 1) % len(GLYPHS)]:
            t.groove(x + ax * h * .8, y + ay * h, x + bx * h * .8, y + by * h, .13 * h, .45, "black", .25)
    for x in (x0 + 1.7, x1 - 1.7):
        t.bolt(x, (y0 + y1) / 2, .7)


def louvres(t, x0, y0, x1, y1, n, mat="pale", oval=False, share=.52):
    """a slotted opening with n bright slats before the dark"""
    w, X, Y = t.window(x0, y0, x1, y1)
    if oval:
        cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        rim, d = ellipse(X, Y, cx, cy, rx, ry), ellipse(X, Y, cx, cy, rx - .9, ry - .9)
    else:
        rim, d = box(X, Y, x0, y0, x1, y1, .4), box(X, Y, x0 + .9, y0 + .5, x1 - .9, y1 - .5, .3)
    t.put(w, rim, .1, "black", 0)
    p = (y1 - y0) / n
    v = ((Y - y0) / p) % 1
    slat = np.maximum(d, (np.abs(v - .5) - share / 2) * p)
    t.put(w, slat, -.2 + .9 * (v - .5) * p * .5 + t.bevel(slat, .35, .3), mat, .1)


def bulkhead(t, y_post=25.6):
    """what spwal5 and spwal6 share: the beam above, the posts, the slots between them and the feet below"""
    t.plate(0, 0, 128, 128, "wall", z=0, gap=0, deep=0, r=0, tone=0)
    for x0, x1 in ((3.6, 10.8), (117.2, 124.4)):
        louvres(t, x0, 20, x1, 108.5, 18)
    for x0, x1 in ((25.8, 40.2), (87.8, 102.2)):
        louvres(t, x0, 15, x1, 64, 10)
    for x in (33.4, 94.9):
        louvres(t, x - 6.2, 70.5, x + 6.2, 100, 8, oval=True)
    t.shape([(0, 128), (0, 120.5), (9, 118.5), (9, 128)], "foot", z=.9, bev=.8, deep=.7)
    t.shape([(24, 128), (24, 121.5), (50, 122.5), (55, 115.5), (74, 115.5), (79, 122.5), (105, 121.5), (105, 128)], "foot", z=.9, bev=.9, deep=.8, tone=.1)
    t.shape([(119, 128), (119, 118.5), (128, 120.5), (128, 128)], "foot", z=.9, bev=.8, deep=.7)
    t.plate(0, 0, 128, 14, "wall", z=1.2, gap=0, bev=.9, deep=.8, r=0, tone=.25)
    for x0 in (9.5, 103.6):
        t.plate(x0, 26, x0 + 15, 128, "wall", z=1.7, gap=.2, bev=.9, deep=.8, tone=-.12)
        t.plate(x0 - .6, 0, x0 + 15.6, y_post, "wall", z=2.2, gap=.2, bev=.9, deep=.8, tone=.05)
        for y in (3.6, 20, 31.6, 73, 123):
            t.bolt(x0 + 3.4, y, 1.25); t.bolt(x0 + 11.8, y, 1.25)


def spwal5(size):
    t = Tile(size, 30, wall=VIOLET, pale=PALE, foot=Mat((.440, .425, .455), metal=.5, rough=.5))
    bulkhead(t)
    t.plate(46.6, 19, 82.6, 111.5, "wall", z=.9, gap=0, bev=.9, deep=.8, tone=.12)
    t.plate(48.4, 21, 80.8, 109.4, "black", z=-.6, gap=0, deep=0, tone=0)
    t.plate(49, 21.6, 80.2, 108.8, "wall", z=-.1, gap=0, bev=1.2, deep=.9, tone=-.22)
    t.groove(52, 65, 77, 65, .3, .3)
    for y in (26, 104):
        t.bolt(53, y, .9); t.bolt(76.4, y, .9)
    return t.finish(rust=.2, dirt=1.15, scratch=.9, run=.9)


def spwal6(size):
    t = Tile(size, 31, wall=VIOLET, pale=PALE, foot=Mat((.440, .425, .455), metal=.5, rough=.5), feather=Mat((.500, .420, .380), (.330, .270, .240), (.640, .550, .500), metal=.4, rough=.48), bronze=BRONZE, bone=BONE)
    bulkhead(t)
    t.plate(43, 17, 85, 114, "wall", z=.35, gap=0, bev=.9, deep=.6, tone=-.05)
    emblem(t, 63.6, 54.5, .66, z=.6)
    plaque(t, 44.6, 76.6, 83.2, 87.4, 6, z=1.2)
    return t.finish(rust=.2, dirt=1.15, scratch=.9, run=.9)


def spwal4(size):
    """a bulkhead with louvres at its sides; down its middle the blue plates, a white band and the seal on it"""
    t = Tile(size, 32, frame=Mat((.095, .150, .190), (.050, .080, .105), (.160, .230, .280), metal=.4, rough=.5, paint=.6), pale=Mat((.560, .555, .545), (.360, .355, .345), (.720, .715, .700), metal=.6, rough=.42), blue=BLUE, brass=BRASS, white=Mat((.720, .720, .715), (.540, .540, .530), (.850, .850, .845), rough=.5, paint=1),
             band=Mat((.150, .148, .142), rough=.55, paint=1), green=Mat((.050, .230, .060), rough=.5, paint=1), feather=Mat((.560, .430, .270), (.370, .270, .160), (.690, .550, .370), metal=.3, rough=.5), bronze=Mat((.640, .400, .070), metal=.4, rough=.45), bone=BONE)
    t.plate(0, 0, 128, 128, "frame", z=0, gap=0, deep=0, r=0, tone=0)
    for side in (0, 1):
        f = lambda P: [(127.6 - a if side else a, b) for a, b in P]
        t.shape(f(((0, 18), (6, 18), (23, 28), (23, 98), (6, 108), (0, 108))), "black", z=-2.6, bev=.3, deep=0)
        for i in range(8):
            y = 16 + 12 * i
            t.shape(f(((0, y + .6), (22.4, y + .6 + (2 if i == 0 else 0)), (22.4, y + 10.6), (0, y + 10.6))), "pale", z=-.9, bev=2.2, deep=1.6, tone=.12)
        over = [((-1, 7.5), (6.4, 17.6), (23.4, 27.6), (33, 27), (33, 20), (12, 8), (0, 0)), ((-1, 120.5), (6.4, 108.4), (23.4, 98.4), (33, 99), (33, 106), (12, 119), (0, 128))]
        for P in over:
            t.shape(f(P), "frame", z=1.1, bev=1.1, deep=.9, tone=.15)
        t.shape(f(((23.2, 27), (33, 27), (33, 99), (23.2, 99))), "frame", z=.9, bev=.9, deep=.8, tone=-.1)
        for y in (32, 47, 79, 94):
            t.bolt(127.6 - 28 if side else 28, y, 1.)
    half = lambda v, o: o + v * .5
    for k in (0, 64):
        for x0, y0, x1, y1, nx, ny in BLUES:
            t.plate(half(x0, 33), half(y0, k), half(x1, 33), half(y1, k), "blue", z=1.6, gap=.22, bev=.42, deep=.36, r=.3)
            if nx:
                t.around(half(x0, 33), half(y0, k), half(x1, 33), half(y1, k), nx, ny, 1.7, .6, mat="brass")
        for x, y in EDGE:
            t.bolt(half(x, 33), half(y, k), .6, "brass")
    X, Y = t.everywhere()
    mid = (X > 33) & (X < 97)
    t.recolour(mid & (Y > 49.6) & (Y < 84), "band", "blue")
    t.recolour(mid & (Y > 55.4) & (Y < 78.6), "white", ["blue", "band"])
    t.plate(51, 58.6, 77.8, 74.2, "white", z=2.1, gap=0, bev=.4, deep=.3, r=.3, tone=.2)
    for P in (((58, 59), (71, 59), (68, 63), (61, 63)), ((51.3, 74), (51.3, 71.5), (60, 70), (62.5, 74)), ((77.5, 74), (77.5, 71.5), (69, 70), (66.5, 74))):
        t.shape(P, "green", z=2.14, bev=.2, deep=.05)
    for a in ((51, 58.6, 77.8, 59.1), (51, 73.7, 77.8, 74.2), (51, 58.6, 51.5, 74.2), (77.3, 58.6, 77.8, 74.2)):
        t.plate(*a, "green", z=2.4, gap=0, bev=.2, deep=.15, r=.1)
    emblem(t, 64.4, 66, .40, z=2.1)
    return t.finish(rust=.2, dirt=1., scratch=1.1, run=.8)


# ---- frames
def frame(t, x0, y0, x1, y1, wide, hole, mat="frame"):
    t.plate(x0, y0, x1, y1, mat, z=1.2, gap=.2, bev=1.1, deep=1., r=.6, tone=0)
    t.plate(x0 + wide - 2, y0 + wide - 2, x1 - wide + 2, y1 - wide + 2, mat, z=.8, gap=0, bev=.7, deep=.5, tone=-.2)


def sppip1(size):
    """a duct's mouth: three bars before the dark"""
    t = Tile(size, 33, frame=Mat((.215, .215, .265), (.120, .118, .150), (.320, .320, .380), metal=.55, rough=.46), wall=VIOLET)
    t.plate(0, 0, 128, 128, "wall", z=0, gap=0, deep=0, r=0, tone=-.1)
    frame(t, 5, 5, 123, 121, 15, None)
    t.plate(19, 21, 108, 105, "black", z=-6, gap=0, deep=0, r=.6)
    for x, a, b in ((42.4, 33.5, 100.5), (67, 32, 99.5), (89.2, 29, 95)):
        t.pipe(x, a, x, b, 4., "frame", z=-4.2, flat=.9, tone=.75)
        for y in (a, b):
            t.disc(x, y, 4., mat="frame", z=-4.2, bev=1.6, deep=1.4, dome=2.8, tone=.45)
    for x0, y0, x1, y1 in ((15.4, 14.6, 29.8, 47.2), (100, 12.4, 114.6, 44.2), (16, 81.6, 30.4, 114.4), (99.2, 81.6, 113.8, 114.8)):
        t.plate(x0, y0, x1, y1, "frame", z=2.4, gap=0, bev=1.2, deep=1.1, r=.8, tone=.25)
        t.around(x0, y0, x1, y1, 2, 2, 2.6, 1.1)
    for x in (38, 49.4, 76, 87):
        for y in (9, 17.6, 107.8, 116.4):
            t.bolt(x, y, 1.05)
    for y in (39.4, 49.8, 76.2, 87.6):
        for x in (8.6, 119):
            t.bolt(x, y, 1.05)
    for y in (49.8, 76.6):
        t.bolt(16.8, y, 1.05); t.bolt(110.6, y, 1.05)
    return t.finish(rust=.18, dirt=1., scratch=1., run=.4)


def split1(size):
    """a lamp in its frame; the pane itself is bright, whitest in the middle"""
    t = Tile(size, 34, frame=Mat((.200, .210, .225), (.110, .116, .126), (.310, .320, .335), metal=.55, rough=.46), wall=Mat((.250, .345, .410), (.150, .215, .265), (.350, .450, .520), rough=.55, paint=.8), pane=Mat((.95, .85, .35), (.95, .85, .35), (.95, .85, .35), rough=.3, wear=0, dirt=0, vary=0))
    t.plate(0, 0, 128, 128, "wall", z=0, gap=0, deep=0, r=0, tone=0)
    frame(t, 6, 4.6, 120.6, 121.6, 14, None)
    X, Y = t.everywhere()
    pane = np.minimum(box(X, Y, 22.6, 28.4, 105, 97.8, .6), box(X, Y, 44.6, 21.6, 82, 105.6, .6))
    t.put(np.ix_(np.arange(t.S), np.arange(t.S)), pane - 1.2, .2, "black", 0)
    t.put(np.ix_(np.arange(t.S), np.arange(t.S)), pane, .5 + t.bevel(pane, 1.6, .6), "pane", 0)
    white = np.exp(-(np.maximum(np.abs(X - 63.8) / 34, np.abs(Y - 63.5) / 36) ** 4 * .5 + ((X - 63.8) / 40) ** 2 + ((Y - 63.5) / 42) ** 2) * .62)[..., None]
    a, b = np.array((.95, .85, .30), np.float32), np.array((.97, .965, .93), np.float32)
    ribs = 1 - .05 * ss(.75, 1., np.abs((X / 3.2) % 1 - .5) * 2)[..., None]
    shine = (a + (b - a) * ss(.36, .88, white)) * ribs
    for x0, y0, x1, y1 in ((12, 13.6, 45, 28.4), (82, 14.4, 114.8, 29.2), (15, 97.8, 48, 113), (82, 97, 115, 112.4)):
        t.plate(x0, y0, x1, y1, "frame", z=2.2, gap=0, bev=1.2, deep=1.1, r=.8, tone=.15)
        t.around(x0, y0, x1, y1, 2, 2, 2.6, 1.)
    for x in (12.6, 39, 50.4, 76.8, 87.6, 114):
        t.bolt(x, 8.6, 1.); t.bolt(x, 119, 1.)
    for x in (50.4, 76.8):
        t.bolt(x, 17.4, 1.); t.bolt(x, 109.6, 1.)
    for y in (39.4, 50.8, 77.4, 88):
        for x in (9.8, 17.6, 109.4, 117.2):
            t.bolt(x, y, 1.)
    t.glow.append(((t.id == t.names.index("pane")) * 1., shine))
    return t.finish(rust=.18, dirt=1., scratch=1., run=.4)


LILAC = Mat((.420, .435, .530), (.275, .285, .365), (.550, .570, .665), metal=.45, rough=.48)


def spgfl1(size):
    t = Tile(size, 35, frame=LILAC, field=Mat((.375, .410, .440), (.230, .265, .270), (.500, .525, .575), metal=.35, rough=.55))
    t.plate(0, 0, 128, 128, "field", z=0, gap=0, deep=0, r=0, tone=0)
    X, Y = t.everywhere()
    t.tint.append((blobs(t, X, Y, [(26, 86, 16, 12), (45, 60, 22, 22), (34, 34, 14, 16), (60, 24, 14, 12), (95, 72, 14, 12), (84, 40, 10, 9)], 64, .7, .8) * ss(2, 24, np.minimum(X, Y)), (.230, .320, .240), .5))
    t.plate(0, 0, 128, 7.4, "frame", z=1.6, gap=.1, bev=1., deep=.9)
    t.plate(0, 0, 7.6, 128, "frame", z=1.6, gap=.1, bev=1., deep=.9)
    t.shape([(.2, .2), (25.4, .2), (25.4, 17.4), (18, 25.2), (.2, 25.2)], "frame", z=2., bev=1., deep=.9)
    for x in (28.6, 49.2, 73, 97, 120.6):
        t.bolt(x, 3.7, 1.5)
    for y in (40, 58.4, 72, 90.4, 104, 122.6):
        t.bolt(3.6, y, 1.5)
    for x, y in ((4.4, 4.8), (3.4, 22.4), (16.2, 22)):
        t.bolt(x, y, 1.5)
    return t.finish(rust=.15, dirt=1., scratch=1.4)


def spgfl2(size):
    """five lit tubes behind a window in the deck"""
    t = Tile(size, 36, frame=LILAC, tube=Mat((.290, .290, .280), (.160, .160, .155), (.430, .430, .415), metal=.7, rough=.4), glass=Mat((.8, .6, .2), rough=.3, wear=0, dirt=0))
    t.plate(0, 15, 128, 113, "frame", z=.2, gap=0, bev=1.2, deep=1., tone=-.25)
    for a, b in ((0, 14.6), (113, 128)):
        t.plate(0, a, 128, b, "frame", z=1.6, gap=.15, bev=1.1, deep=1.)
        for x in (18, 65.6, 112.8) if a == 0 else (15.2, 62.4, 110.2):
            t.bolt(x, (a + b) / 2, 2.6, "bolt")
    t.plate(9.4, 26.4, 119.4, 101, "black", z=-5.5, gap=0, deep=0, r=.6)
    X, Y = t.everywhere()
    inside = (np.maximum(np.maximum(10 - X, X - 119), np.maximum(27 - Y, Y - 100.4)) < 0)
    glow, halo = np.zeros_like(X), np.zeros_like(X)
    for x in (23.4, 44.6, 65.6, 86.4, 107.4):
        t.pipe(x, 27, x, 100.4, 7.2, "tube", z=-5, flat=.55, tone=.1)
        for y in (33, 35.6, 38.2, 94, 96.6):
            t.groove(x - 7, y, x + 7, y, .5, .5)
        w, X_, Y_ = t.window(x - 7.4, 45, x + 7.4, 87)
        d = ellipse(X_, Y_, x, 66.2, 7., 20.6)
        t.put(w, d - .7, -1.4, "black", 0)
        t.put(w, d, -1.2 + 2. * np.sqrt(np.clip(1 - ((X_ - x) / 7) ** 2, 0, 1)), "glass", 0)
        g = np.clip(.5 - ellipse(X, Y, x, 66.2, 7., 20.6) * t.k, 0, 1)
        glow = np.maximum(glow, g)
        halo += np.exp(-((X - x) / 9) ** 2 - ((Y - 66.2) / 15) ** 2)
    hot = np.clip(np.exp(-((Y - 66.2) / 11) ** 2) * (.62 + .38 * np.cos((((X - 23.4) / 20.95 + .5) % 1 - .5) * 20.95 * 2.1) ** 2), 0, 1)[..., None]
    t.glow.append((np.clip(halo, 0, 1) * inside * .42, (.62, .42, .08)))
    t.glow.append((glow * (.25 + .75 * np.exp(-((Y - 66.2) / 15) ** 2)), np.array((.46, .33, .10), np.float32) * (1 - hot) + np.array((.97, .90, .66), np.float32) * hot))
    return t.finish(rust=.15, dirt=1., scratch=1.)


def spet1(size):
    """the landing deck: blue plates in a ring of hazard stripes, the seal and its plaque in the middle"""
    t = Tile(size, 37, deck=SLATE, blue=Mat((.125, .150, .330), (.060, .075, .190), (.215, .250, .460), rough=.48, paint=1, under=(.45, .46, .50), vary=1.7), yellow=LEMON, brass=BRASS, feather=FEATHER, bronze=BRONZE, bone=BONE)
    G = []
    xs = [(0, 14.6), (14.6, 19.4), (19.4, 48.8), (48.8, 66.2), (66.2, 83.2), (83.2, 112.4), (112.4, 128)]
    for i, (a, b) in enumerate(xs):      # the outer plates run on under the ring
        for c, d in zip([0, 16.6, 43, 85, 110], [16.6, 43, 85, 110, 128]):
            G.append((a, c, b, d))
    for q in G:
        t.plate(*q, "deck", gap=.22, bev=.42, deep=.36, r=.3)
    for x in (2.4, 12.2, 17, 116, 125):
        for y in (2.4, 14, 19, 40, 88, 107, 113, 125.4):
            t.bolt(x, y, .6)
    X, Y = t.everywhere()
    R = np.hypot(X - 63.6, Y - 63.6)
    t.put(np.ix_(np.arange(t.S), np.arange(t.S)), R - 63.4, .6, "black", 0)
    inner = [(0, 16.6, 19.2, 38.6), (0, 38.6, 19.2, 65.8), (0, 65.8, 19.2, 86.6), (0, 86.6, 19.2, 110), (19.2, 0, 48.8, 16.6), (48.8, 0, 66.2, 16.6), (66.2, 0, 83, 16.6), (83, 0, 112.4, 16.6),
             (19.2, 16.6, 48.8, 38.6), (48.8, 16.6, 66.2, 51.4), (66.2, 16.6, 83, 23), (66.2, 23, 83, 38.6), (83, 16.6, 112.4, 38.6), (19.2, 38.6, 48.8, 51.4), (19.2, 51.4, 48.8, 65.8), (66.2, 38.6, 112.4, 51.4),
             (48.8, 51.4, 66.2, 65.8), (66.2, 51.4, 102, 65.8), (102, 51.4, 112.4, 65.8), (19.2, 65.8, 36.6, 80.6), (36.6, 65.8, 66.2, 80.6), (66.2, 65.8, 83, 86.6), (83, 65.8, 112.4, 80.6), (19.2, 80.6, 48.8, 103), (48.8, 80.6, 66.2, 115.4), (66.2, 86.6, 83, 103),
             (83, 80.6, 112.4, 103), (19.2, 103, 48.8, 128), (48.8, 115.4, 83, 128), (66.2, 103, 83, 115.4), (83, 103, 112.4, 128), (112.4, 0, 128, 38.6), (112.4, 38.6, 128, 65.8), (112.4, 65.8, 128, 86.6), (112.4, 86.6, 128, 128)]
    for x0, y0, x1, y1 in inner:
        w, X_, Y_ = t.window(x0, y0, x1, y1)
        d = np.maximum(box(X_, Y_, x0 + .22, y0 + .22, x1 - .22, y1 - .22, .3), np.hypot(X_ - 63.6, Y_ - 63.6) - 58.4)
        t.put(w, d, 1. + t.bevel(d, .5, .42), "blue", np.clip(t.rng.normal(), -1.6, 1.6) * .22)
    for x0, y0, x1, y1 in inner:
        for x, y in ((x0 + 1.8, y0 + 1.8), (x1 - 1.8, y0 + 1.8), (x0 + 1.8, y1 - 1.8), (x1 - 1.8, y1 - 1.8), ((x0 + x1) / 2, y0 + 1.8), ((x0 + x1) / 2, y1 - 1.8)):
            if np.hypot(x - 63.6, y - 63.6) < 56.6:
                t.bolt(x, y, .6)
    t.ring(63.6, 63.6, 59, 63, "yellow", z=1.5, bev=.5, deep=.4)
    t.stripes(0, 0, 128, 128, 1., a="yellow", where=lambda x, y: np.abs(np.hypot(x - 63.6, y - 63.6) - 61) < 2, along=lambda x, y: np.arctan2(y - 63.6, x - 63.6) / (2 * np.pi) * 46 + (np.hypot(x - 63.6, y - 63.6) - 61) * .12)
    emblem(t, 64, 54, 1., z=1.3)
    plaque(t, 33.6, 74.4, 94.8, 83.8, 8, z=1.7)
    return t.finish(rust=.2, dirt=1.25, scratch=1.7, wear=.95)


# ---- the red hull
RED = Mat((.480, .020, .016), (.230, .012, .010), (.640, .050, .036), rough=.44, paint=1, under=(.40, .36, .34))


def panel1(size):
    t = Tile(size, 38, red=RED)
    P = [(0, 0, 51.2, 21.6), (0, 21.6, 51.2, 105.2), (0, 105.2, 51.2, 128), (51.2, 0, 89.8, 34.6), (51.2, 34.6, 89.8, 92), (51.2, 92, 89.8, 128), (89.8, 0, 128, 16.8), (89.8, 16.8, 128, 83.6), (89.8, 83.6, 128, 128)]
    for q in P:
        t.plate(*q, "red", gap=.3, bev=.6, deep=.5, r=.6, tilt=.12)
    for x, y0, y1 in ((49.2, 24, 103), (53.2, 37, 90), (87.8, 37, 90), (91.8, 19, 81)):
        t.bolts(x, y0, x, y1, 9, .5)
    return t.finish(rust=.14, dirt=1.15, scratch=1.4, wear=.9)


def hull01(size):
    t = Tile(size, 39, red=RED)
    P = [(0, 0, 39.6, 12), (0, 12, 15.6, 25.4), (15.6, 12, 25.2, 25.4), (0, 25.4, 12.4, 37), (0, 37, 12.4, 87), (0, 87, 12.4, 100.4), (12.4, 25.4, 25.2, 100.4), (25.2, 12, 39.6, 100.4), (0, 100.4, 25.2, 114), (25.2, 100.4, 39.6, 114), (0, 114, 39.6, 128),
         (39.6, 0, 74.2, 25), (74.2, 0, 106, 25), (39.6, 25, 73.4, 46.4), (73.4, 25, 106, 46.4), (39.6, 46.4, 58.6, 80.2), (58.6, 46.4, 106, 80.2), (39.6, 80.2, 80, 91.2), (39.6, 91.2, 58, 106.6), (58, 91.2, 80, 106.6), (80, 80.2, 106, 106.6), (39.6, 106.6, 74.2, 128), (74.2, 106.6, 106, 128),
         (106, 0, 128, 16.2), (106, 16.2, 128, 41), (106, 41, 128, 67), (106, 67, 128, 89.2), (106, 89.2, 128, 111), (106, 111, 128, 128)]
    for q in P:
        t.plate(*q, "red", gap=.26, bev=.5, deep=.45, r=.4, tilt=.08)
    for a, b in ((12.6, 25), (101, 113.6)):      # cooling slots
        for x in (16.4, 18.6, 20.8, 23):
            t.groove(x, a + .6, x, b - .6, .7, .7, "joint", .3)
    for x0, y, step, n, up in ((86, 24.6, 3.6, 6, -1), (86, 46.8, 3.6, 6, 1), (86, 79.8, 3.6, 6, -1), (90, 107, 2.8, 6, 1)):      # the rakes
        for i in range(n):
            t.groove(x0 + i * step, y, x0 + i * step, y + up * (2 + 3.2 * ((i * 7) % 3) / 2), .4, .5, "joint", .25)
    for y in (45, 48, 51.4, 54.6, 57.8, 61):
        t.groove(25.4, y, 29, y, .4, .45, "joint", .25)
    for a in ((25.2, 44.6, 31.8, 44.6), (31.8, 44.6, 31.8, 62.6), (25.2, 62.6, 31.8, 62.6), (31.8, 53.4, 39.6, 53.4), (31.6, 98, 39.4, 98), (31.6, 98, 31.6, 113), (39.6, 50, 58.4, 50), (39.6, 60.4, 46, 60.4), (39.6, 74.4, 46, 74.4), (73.6, 36, 78, 36),
              (74.2, 47, 74.2, 54.6), (74.2, 54.6, 70.6, 54.6), (70.6, 54.6, 70.6, 69), (70.6, 69, 74.2, 69), (74.2, 69, 74.2, 80), (71.4, 47, 71.4, 55.4), (71.4, 55.4, 67.6, 55.4), (67.6, 55.4, 67.6, 71.4), (67.6, 71.4, 72, 71.4), (72, 71.4, 72, 79)):
        t.groove(*a, .4, .5, "joint", .25)
    for x, y in ((55.2, 19.4), (54, 112.4), (119.8, 61.4), (119.8, 71.4)):      # eyes for the lashings
        t.ring(x, y, 1.6, 2.6, "bolt", z=1.1, tube=.5)
        t.disc(x, y, 1.6, mat="black", z=.2, deep=0)
    return t.finish(rust=.14, dirt=1.1, scratch=1.5, wear=.9)
