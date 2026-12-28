"""The temple's ground (planets home and joust): steel plates with rivets along their seams, the moss that grew over them, the roads
and the channel; and the pipes of the great plant (also midian's)."""
import numpy as np
from kit import Mat, Tile, polygon, ss

MOSS = ((.034, .052, .024), (.088, .160, .046), (.170, .310, .075), (.350, .490, .130))
STEEL = dict(steel=Mat((.440, .475, .475), (.275, .305, .312), (.610, .650, .645), metal=.72, rough=.44))
ROAD = Mat((.330, .275, .265), (.245, .200, .195), (.395, .335, .320), rough=.82, wear=.4, dirt=.6)
CONCRETE = Mat((.520, .555, .545), (.420, .455, .450), (.620, .655, .645), rough=.84, wear=.35, dirt=.55, vary=.75)
STONE = Mat((.330, .300, .230), (.230, .205, .155), (.420, .385, .300), rough=.86, wear=.4, dirt=.9)


def seam(t, ax, ay, bx, by, step=3.0, r=.62, off=1.75):
    """a seam's two rows of rivets"""
    L = np.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    n = int(round(L / step))
    for i in range(n):
        s = (i + .5) / n * L
        for side in (-off, off):
            t.bolt(ax + ux * s - uy * side, ay + uy * s + ux * side, r)


def fine(t, *a):
    seam(t, *a, 2.9, .5, 1.5)


def grid(t, xs, ys, x0=0., y0=0., x1=128., y1=128., mat="steel", **k):
    xs, ys = [x0, *xs, x1], [y0, *ys, y1]
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            t.plate(a, c, b, d, mat, gap=.22, bev=.5, deep=.4, **k)


def lines(X, Y, xs, ys, wide):
    """how near a pixel is to any of the seams, 1 on it (wrapping); wide: how far it reaches"""
    f = lambda d: np.clip(1 - np.abs((d + 64) % 128 - 64) / wide, 0, 1)
    o = np.zeros_like(X)
    for x in xs:
        o = np.maximum(o, f(X - x))
    for y in ys:
        o = np.maximum(o, f(Y - y))
    return o


def steel(size):
    t = Tile(size, 11, **STEEL)
    grid(t, [64], [64])
    for q in (0, 64):
        seam(t, q, 0, q, 128)
        seam(t, 0, q, 128, q)
    return t.finish(rust=.16, dirt=.85, scratch=1.6, cloud=1.35)


def msteel(size):
    t = Tile(size, 12, **STEEL)
    xs, ys = [44, 87], [43.5, 85]
    grid(t, xs, ys)
    for x in (0, *xs):
        fine(t, x, 0, x, 128)
    for y in (0, *ys):
        fine(t, 0, y, 128, y)
    X, Y = t.everywhere()
    n = t.even(t.noise(5, seed=60, oct=4))
    up, across, rim = lines(X, Y, xs, [], 9.5), lines(X, Y, [], ys, 6), lines(X, Y, [0], [0], 9)
    t.moss(np.maximum(np.maximum(up * .92, across * .60), rim * .74) * (.62 + .55 * n), 3, .9, MOSS)
    return t.finish(rust=.14, dirt=.9, scratch=1.3, cloud=1.35)


def mstbor(size):
    t = Tile(size, 13, **STEEL)
    grid(t, [66], [64])
    for q in (0, 66):
        seam(t, q, 0, q, 128)
    for q in (0, 64):
        seam(t, 0, q, 128, q)
    X, Y = t.everywhere()
    n = t.even(t.noise(5, seed=60, oct=4))
    wave = 100 + 7 * t.noise(3, 2, seed=61, oct=2) - 11 * np.exp(-((X - 68) / 16) ** 2)
    m = np.maximum(lines(X, Y, [66], [], 11) * .85, lines(X, Y, [], [64], 6) * .55)
    m = np.maximum(m, lines(X, Y, [0], [], 10) * .72) * (.62 + .55 * n)
    m = np.maximum(m, ss(-9, 13, Y - wave) * .95)
    m = np.maximum(m, .60 * np.clip(1 - Y / 6, 0, 1) * (.6 + .6 * n))
    t.moss(m, 4, 1.2, MOSS)
    return t.finish(rust=.14, dirt=1., scratch=1.2, cloud=1.35)


def moss(size):
    t = Tile(size, 14, **STEEL)
    grid(t, [64], [64])
    for q in (0, 64):
        seam(t, q, 0, q, 128)
        seam(t, 0, q, 128, q)
    X, Y = t.everywhere()
    # the overgrown part: full below a line that climbs to a peak right of the middle; clean plate upper left and right
    top = np.interp(X[0], [0, 14, 30, 42, 50, 58, 68, 74, 80, 88, 98, 112, 122, 128], [42, 40, 44, 34, 14, 10, 22, 44, 54, 60, 84, 98, 60, 42])[None]
    n = t.noise(6, seed=62, oct=4, gain=.65)
    m = ss(-11, 11, Y - top + 9 * n) * .93
    m = m * (1 - .55 * np.exp(-(((X - 62) / 20) ** 2 + ((Y - 74) / 16) ** 2)))
    m = np.maximum(m, ss(-10, 10, Y - 104 + 5 * n) * .98)
    t.moss(m, 5, 1.6, ((.030, .044, .020), (.076, .140, .040), (.150, .285, .066), (.345, .465, .115)))
    return t.finish(rust=.14, dirt=1.1, scratch=1.2, cloud=1.35)


# ---- the roads
def stripe_v(t, x0, x1, n, lean, y0=0., y1=128., z=1.25):
    """a raised kerb with hazard stripes down the tile, n to its whole length"""
    t.plate(x0, y0, x1, y1, "yellow", z=z, gap=0, bev=.45, deep=.35, r=.2, tone=0)
    t.stripes(x0, y0, x1, y1, 128 / n, lean)


def stripe_h(t, y0, y1, n, lean, x0, x1, z=1.25):
    t.plate(x0, y0, x1, y1, "yellow", z=z, gap=0, bev=.45, deep=.35, r=.2, tone=0)
    t.stripes(x0, y0, x1, y1, 128 / n, lean)


def kerb(t, x0, x1, y0=0., y1=128., n=17):
    """the row of small worn stones between a road and the plates"""
    for i in range(n):
        t.plate(x0, y0 + (y1 - y0) * i / n, x1, y0 + (y1 - y0) * (i + 1) / n, "stone", z=.9, gap=.16, bev=.8, deep=.5, r=.9)


def tracks(t, X, middle, half, amount):
    """where the traffic runs: two darker lanes along a road"""
    n = .5 + .5 * t.noise(40, 2, seed=81, oct=3)
    lanes = np.exp(-((np.abs(X - middle) - half * .52) / (half * .24)) ** 2)
    t.tint.append((np.clip(lanes * (.35 + .8 * n), 0, 1), (.20, .195, .190), amount))


def sroad(size):
    t = Tile(size, 15, road=CONCRETE, stone=STONE, **STEEL)
    t.plate(0, -10, 57, 138, "road", z=.95, gap=0, deep=0, tone=0)
    grid(t, [86.5], [43.5, 85], x0=66)
    fine(t, 86.5, 0, 86.5, 128)
    t.bolts(126.5, 1.5, 126.5, 126.5, 44, .5)
    for y in (0, 43.5, 85):
        fine(t, 67, y, 126, y)
    kerb(t, 60.5, 66)
    stripe_v(t, 56.5, 60.5, 17, .9)
    X, Y = t.everywhere()
    tracks(t, X, 0, 56, .20)
    n = t.even(t.noise(5, seed=60, oct=4))
    m = np.maximum(lines(X, Y, [87], [], 9) * .92, lines(X, Y, [], [0, 43.5, 85], 6) * .58)
    m = np.maximum(np.maximum(m, ss(9, 0, 128 - X) * .74), np.exp(-((X - 65.5) / 4) ** 2) * .62) * (.62 + .55 * n) * ss(61.5, 64, X)
    t.moss(m, 6, .9, MOSS)
    return t.finish(rust=.14, dirt=.9, scratch=1.1, cloud=1.2)


def sroad2(size):
    t = Tile(size, 16, road=ROAD, stone=STONE, **STEEL)
    t.plate(46, -10, 82, 138, "road", z=.7, gap=0, deep=0, tone=0)
    ys = [43.5, 86.5]
    grid(t, [], ys, x0=0, x1=40.5)
    grid(t, [], ys, x0=87, x1=128)
    for y in (0, *ys):
        fine(t, 1, y, 40, y)
        fine(t, 87, y, 127, y)
    fine(t, 0, 0, 0, 128)
    kerb(t, 40, 44.5)
    kerb(t, 83, 87.5)
    stripe_v(t, 44.5, 48.5, 17, .9)
    stripe_v(t, 79, 83, 17, .9)
    X, Y = t.everywhere()
    tracks(t, X, 63.7, 15, .42)
    n = t.even(t.noise(5, seed=60, oct=4))
    m = np.maximum(lines(X, Y, [], ys, 7.5) * .85, lines(X, Y, [0], [0], 8) * .72)
    m = np.maximum(m, (np.exp(-((X - 41) / 4) ** 2) + np.exp(-((X - 86.5) / 4) ** 2)) * .60) * (.62 + .55 * n)
    t.moss(m * (1 - ss(41, 43.5, X) + ss(84, 86.5, X)), 7, .9, MOSS)
    return t.finish(rust=.14, dirt=.9, scratch=1.1, cloud=1.2)


def sroad3(size):
    t = Tile(size, 17, road=CONCRETE, branch=ROAD, stone=STONE, **STEEL)
    t.plate(0, -10, 57, 138, "road", z=.95, gap=0, deep=0, tone=0)
    for a, b in ((0, 45), (83, 128)):
        t.plate(66, a, 86, b, gap=.22)
        t.plate(86, a, 128, b, gap=.22)
        fine(t, 86, a, 86, b)
        t.bolts(126.5, a + 1.5, 126.5, b - 1.5, 15, .5)
        kerb(t, 60.5, 66, a, b, 6)
    fine(t, 67, 0, 126, 0)
    w, U_, V_ = t.window(52, 47, 128, 81)
    t.put(w, np.maximum(np.maximum(55.6 - U_ + 1.6 * t.noise(16, seed=84, oct=4)[w], U_ - 128), np.abs(V_ - 64) - 17), .97, "branch", 0)
    stripe_v(t, 56.5, 60.5, 17, .9, 0, 45)
    stripe_v(t, 56.5, 60.5, 17, .9, 83, 128)
    stripe_h(t, 44.5, 48.5, 17, .9, 57.5, 128)
    stripe_h(t, 79, 83, 17, .9, 57.5, 128)
    X, Y = t.everywhere()
    t.tint.append((ss(60, 54, X + 2.5 * t.noise(24, seed=82, oct=3)) * ss(49, 54, X) * ss(17, 12, np.abs(Y - 64)), (.34, .30, .285), .75))
    n = t.even(t.noise(5, seed=60, oct=4))
    m = np.maximum(lines(X, Y, [86], [], 9) * .92, np.maximum(ss(8, 0, 128 - X), lines(X, Y, [], [0], 8)) * .72)
    m = np.maximum(m, (np.exp(-((Y - 43) / 4) ** 2) + np.exp(-((Y - 85) / 4.5) ** 2)) * .66) * (.62 + .55 * n)
    t.moss(m * ss(61.5, 64, X) * (1 - ss(42, 44.5, Y) * (1 - ss(83, 85.5, Y))), 8, .9, MOSS)
    return t.finish(rust=.14, dirt=.9, scratch=1.1, cloud=1.2)


def river(size):
    """a channel in the plates, with a rack beside each bank; what stands in it is black and oily"""
    t = Tile(size, 18, tar=Mat((.085, .080, .080), (.040, .038, .040), (.150, .142, .138), rough=.30, wear=0, dirt=.2), **STEEL)
    grid(t, [], [65], tone=0)
    seam(t, 0, 0, 0, 128)
    for y in (0, 65):
        seam(t, 0, y, 128, y)
    for x in (45, 84):
        t.bolts(x, 1.8, x, 126.2, 42, .55)
    for a, b, foot, tip in ((16, 23.4, 23.4, 18.6), (105, 112, 105, 109.6)):
        t.plate(a, -10, b, 138, "black", z=-1.2, gap=0, deep=0, tone=0)
        for i in range(26):
            y = (i + .5) * 128 / 26
            P = [(tip, y - .75), (foot, y - 1.35), (foot, y + 1.35), (tip, y + .75)]
            t.shape(P if foot > tip else P[::-1], "bolt", z=.55, bev=.45, deep=.4)
    t.stripes(36, 0, 42, 128, 128 / 18, -.35)
    t.stripes(86, 0, 92, 128, 128 / 18, .35)
    for a, b in ((48.6, 50.2), (76.8, 78.4)):
        t.plate(a, -10, b, 138, "steel", z=1.35, gap=0, bev=.5, deep=.45, tone=.25)
    t.plate(50, -10, 77, 138, "tar", z=-3.4, gap=0, deep=0, r=0, tone=0)
    X, Y = t.everywhere()
    wall = np.minimum(X - 50, 77 - X)
    t.h += np.where(wall > 0, 2.6 * (1 - ss(0, 4.5, wall)), 0)
    t.h += np.where(wall > 0, .10 * t.noise(5, 3, seed=83, oct=3) * ss(3, 6, wall), 0)
    return t.finish(rust=.16, dirt=1., scratch=1.2, cloud=1.3)


def gate(size):
    """a gate's leaf: three slots go right through it (cut out by the picture's alpha), each in a thick frame"""
    t = Tile(size, 19, **STEEL)
    t.plate(0, 0, 128, 128, z=1., gap=0, deep=0, r=0, tone=0)
    X, Y = t.everywhere()
    slots = [(81 + 14 * i, 17 + 26 * i, 38 + 26 * i) for i in range(3)]
    outline = lambda x, a, b: [(x, a + 6.5), (x + 6.5, a), (150, a), (150, b), (x + 6.5, b), (x, b - 6.5)]
    for grow, z, tone in ((4.6, 1.9, -.45), (1.3, 1.3, -.2)):
        for x, a, b in slots:
            w, U_, V_ = t.window(x - grow, a - grow, 128, b + grow)
            d = polygon(U_, V_, outline(x, a, b)) - grow
            t.put(w, d, z + t.bevel(d, 1.1, .8), "steel", tone)
    hole = np.minimum.reduce([polygon(X, Y, outline(*s)) for s in slots])
    for (x, a, b), n in zip(slots, (6, 5, 3)):
        t.bolts(x + 12, a - 3, 125, a - 3, n, .6)
    t.h -= 1.2 * (1 - ss(0, 1.2, hole))
    t.alpha = np.clip(.5 + hole * t.k, 0, 1)
    return t.finish(rust=.14, dirt=.8, scratch=1.5, cloud=1.5)


# ---- the great plant
def ladder(t, x, y0, y1, metal, wide=2.6, z=2.):
    for q in (-wide / 2, wide / 2):
        t.pipe(x + q, y0, x + q, y1, .28, metal, z=z, tone=.1)
    for y in np.arange(y0 + 1, y1, 2.3):
        t.pipe(x - wide / 2, y, x + wide / 2, y, .22, metal, z=z, tone=.1)


def deck(t, x0, x1, y, metal, z=6.):
    """a catwalk seen from the side: its edge, the rail above it on posts"""
    for q in (-8.4, -4.9):
        t.pipe(x0 + .6, y + q, x1 - .6, y + q, .28, metal, z=z - .4, tone=-.1)
    for x in np.linspace(x0 + .7, x1 - .7, max(3, int((x1 - x0) / 6))):
        t.pipe(x, y - 8.6, x, y, .3, metal, z=z - .4, tone=-.1)
    t.plate(x0, y - 1.1, x1, y + 1.1, metal, z=z, gap=0, bev=.4, deep=.35, r=.3, tone=-.35)


def plant(t, metal, top):
    """tall vessels with their welds, catwalks and ladders, and thin lines behind them, from the height top down"""
    r = np.random.default_rng(5)
    for i in range(34):      # far lines in the dark
        x, y = r.uniform(0, 128), r.uniform(top, 128)
        if i % 2:
            t.pipe(x, y, x, min(y + r.uniform(12, 45), 128), r.uniform(.35, .7), metal, z=-7, tone=-1.1)
        else:
            t.pipe(x, y, min(x + r.uniform(8, 30), 128), y, r.uniform(.35, .7), metal, z=-7, tone=-1.1)
    for y in (48.5, 60, 110, 121):
        t.pipe(70, y, 128, y, .55, metal, z=-4.5, tone=-.55, bands=(.2, .55, .9))
    for x in (57.5, 60, 72, 79, 84.5, 104, 107.5):
        t.pipe(x, max(top, 24), x, 128, .5, metal, z=-4.5, tone=-.55, bands=(.3, .8))
    for y in np.arange(max(88, top), 128, 9.):
        t.pipe(58, y, 72, y, .4, metal, z=-4.6, tone=-.6)
    t.pipe(5.5, max(top, 31), 5.5, 129, 3.4, metal, z=-3, rings=11, bands=(.30, .74), tone=.05)
    t.pipe(17, max(top, 17), 17, 96, 3.5, metal, z=-2, rings=9.5, bands=(.55, .97), tone=.1)
    t.bend(29, 96, 12, 3.5, 90, 180, metal, z=-2, rings=3.1, tone=.1)
    t.pipe(28.8, 108, 34, 108, 3.5, metal, z=-2, tone=.1)
    t.pipe(45, top - 2, 45, 72, 12.6, metal, z=-7, rings=8.2)
    t.pipe(45, 72, 45, 131, 13.9, metal, z=-7, rings=9.3)
    ladder(t, 53.5, 78, 128, metal, z=5.2)
    deck(t, 19, 67.5, 72.3, metal)
    t.shape([(41.5, 73.5), (48.5, 73.5), (46, 79), (44, 79)], metal, z=5.6, tone=-.3)
    t.plate(68.6, 53.5, 76.6, 85.5, metal, z=1.2, gap=0, bev=.6, deep=.5, tone=.35)
    t.around(68.6, 53.5, 76.6, 85.5, 2, 4, 1.4, .5)
    t.groove(70, 69.5, 75.2, 69.5, .3, .3)
    t.pipe(94, max(top, 10), 94, 113, 5.2, metal, z=-4, rings=7.6, bands=(.36, .80), tone=.05)
    ladder(t, 97, max(top, 48), 113, metal, z=.8)
    t.pipe(94, 113, 94, 130, 3.8, metal, z=-4, rings=7, tone=-.1)
    t.pipe(120, max(top, 5), 120, 122, 4.6, metal, z=-4, rings=8.4, bands=(.62, .93), tone=.05)
    t.pipe(120, 122, 120, 131, 3.4, metal, z=-4, tone=-.1)
    deck(t, 101, 128, 65.5, metal, z=1.6)
    t.shape([(117.5, 66.5), (122.5, 66.5), (121, 72), (119, 72)], metal, z=1.4, tone=-.3)


def stpip(size):
    t = Tile(size, 20, "black", z=-9, works=Mat((.350, .390, .405), (.170, .200, .210), (.500, .545, .560), metal=.78, rough=.38), **STEEL)
    plant(t, "works", 30)
    X, Y = t.everywhere()
    t.plate(0, 17.8, 128, 20, z=1.5, gap=0, bev=.5, deep=.4, r=0, tone=.2)
    t.plate(0, 0, 65, 18, gap=.22)
    t.plate(65, 0, 128, 18, gap=.22)
    for x in (0, 65):
        seam(t, x, 1, x, 17)
    t.bolts(5, 15.6, 60, 15.6, 14, .5)
    t.bolts(70, 15.6, 123, 15.6, 14, .5)
    t.veil.append((1 - ss(26, 58, Y) * (Y > 20) - (Y <= 20), (.006, .008, .009)))      # they rise into the dark under the deck
    return t.finish(rust=.14, dirt=.7, scratch=.8, run=.4)
