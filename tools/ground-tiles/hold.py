"""The prison ship (kidnap, sat): tread plate, worn coating, hatches, the hull's fittings, the walls of the hold."""
import numpy as np
from kit import Mat, Tile, box, ellipse, polygon, segment, ss
from space import blobs, louvres

ACID = Mat((.790, .800, .050), (.520, .520, .035), (.880, .890, .160), rough=.48, paint=1)
SOOTY = Mat((.115, .102, .112), (.062, .054, .060), (.185, .170, .180), metal=.6, rough=.46)
HULL = Mat((.480, .500, .500), (.330, .348, .350), (.610, .628, .622), metal=.55, rough=.48)


def smooth(P):
    """the polygon with its corners rounded off (cut again and again)"""
    P = np.array(P, float)
    for _ in range(4):
        Q = np.roll(P, -1, 0)
        P = np.stack([P * .75 + Q * .25, P * .25 + Q * .75], 1).reshape(-1, 2)
    return [tuple(q) for q in P]


def cross(size):
    """tread plate: three bars one way, three the other, in a plain rim"""
    t = Tile(size, 61, plate=SOOTY, bar=Mat((.300, .285, .295), (.150, .140, .148), (.700, .700, .660), metal=.75, rough=.36))
    t.plate(0, 0, 128, 128, "plate", z=1., gap=.25, bev=.5, deep=.4, tone=0)
    w, X, Y = t.window(1.9, 1.9, 126.1, 126.1)
    edge = box(X, Y, 1.9, 1.9, 126.1, 126.1, .4)
    t.h[w] -= .22 * (1 - ss(-.5, 0, edge))
    top = np.zeros_like(X)
    for i in range(-1, 8):
        for j in range(-1, 7):
            for cx, cy, lean, trio in ((12 + 19.93 * i, 9.5 + 22.93 * j, 1, ((-3.6, -4.), (0, 0), (3.7, 3.8))), (22.2 + 19.93 * i, 20 + 22.93 * j, -1, ((4.2, -3.6), (0, 0), (-4., 3.7)))):
                for ox, oy in trio:
                    x, y = cx + ox, cy + oy
                    if not (-6 < x < 134 and -6 < y < 134):
                        continue
                    # a lens of steel, bowed a little, thick in its middle
                    q, p = t.window(max(x - 7, 1.9), max(y - 7, 1.9), min(x + 7, 126.1), min(y + 7, 126.1))[0], None
                    gy, gx = q[0].ravel(), q[1].ravel()
                    U_, V_ = np.meshgrid((gx + .5) / t.k - x, (gy + .5) / t.k - y)
                    a = .76
                    s = U_ * np.cos(a) - V_ * lean * np.sin(a)
                    v = U_ * np.sin(a) * lean + V_ * np.cos(a)
                    v = v + .020 * s * s - .25
                    d = np.hypot(np.maximum(np.abs(s) - 4.6, 0), v) - .92 * np.sqrt(np.clip(1 - (s / 6.6) ** 2, .02, 1))
                    inside = np.maximum(np.maximum(1.9 - U_ - x, U_ + x - 126.1), np.maximum(1.9 - V_ - y, V_ + y - 126.1))
                    d = np.maximum(d, inside)
                    h = .78 + .62 * ss(.10, -.85, d)
                    t.h[q] = np.maximum(t.h[q], np.where(d < .10, h, -9))
                    i_ = t.id[q]; i_[d < -.22] = t.names.index("bar"); t.id[q] = i_
                    k = t.tone[q]; k[d < -.22] = .75; t.tone[q] = k
    t.finish(rust=.18, dirt=1., scratch=1.1, cloud=.6, edge=1.)
    return t


def floor3(size):
    """a gritty coating, worn through in places, up to the kerb: a chequered line and a steel channel"""
    t = Tile(size, 62, coat=Mat((.415, .475, .455), (.285, .335, .320), (.520, .580, .560), metal=.05, rough=.78, wear=.6, dirt=.9), channel=Mat((.055, .085, .105), (.030, .048, .060), (.110, .155, .180), metal=.6, rough=.42), acid=ACID)
    t.plate(0, 0, 128, 128, "coat", z=1., gap=0, deep=0, r=0, tone=0)
    X, Y = t.everywhere()
    d1, e1, w1 = t.cells(84, 5)
    d2, e2, w2 = t.cells(170, 6)
    worn = t.even(t.noise(5, seed=86, oct=4))
    g = .55 + .45 * ss(.2, .7, worn)
    grit = np.sqrt(np.clip(1 - d1 ** 2 * 1.7, 0, 1)) * (.35 + .65 * w1)
    fine = np.sqrt(np.clip(1 - d2 ** 2 * 1.8, 0, 1)) * (.3 + .7 * w2)
    patch = t.even(t.noise(26, seed=98, oct=3, gain=.6))
    t.h += (.20 * grit * g + .12 * fine) - .16 + .10 * patch
    t.tone += .85 * (grit - .4) * g + .55 * (fine - .4) + .75 * (patch - .5)
    t.tone += .22 * (worn - .5) - .25 * ss(104, 117, X)
    lane = (X > 117.6)
    t.h = np.where(lane, 1., t.h)
    t.tone = np.where(lane, 0, t.tone)
    t.plate(117.7, 0, 122.3, 128, "acid", z=1.35, gap=0, bev=.4, deep=.35, r=0, tone=0)
    w, X_, Y_ = t.window(117.7, 0, 122.3, 128)
    i = t.id[w]
    i[(X_ > 117.7) & (X_ < 122.3) & (((X_ > 120).astype(int) + np.floor(Y_ / (128 / 24)).astype(int)) % 2 == 0)] = t.names.index("stripe")
    t.id[w] = i
    t.plate(122.3, 0, 123.1, 128, "bolt", z=1.6, gap=0, bev=.3, deep=.25, r=0, tone=.4)
    t.plate(123.1, 0, 126.9, 128, "channel", z=.3, gap=0, bev=.4, deep=.3, r=0, tone=0)
    t.plate(126.9, 0, 128, 128, "bolt", z=1.4, gap=0, bev=.3, deep=.25, r=0, tone=.1)
    return t.finish(rust=.14, dirt=1., scratch=.7, cloud=.6, dents=.6, dirt_colour=(.110, .115, .095))


def strip(size):
    t = Tile(size, 63, acid=ACID, bed=Mat((.066, .052, .046), (.034, .027, .024), (.120, .098, .088), metal=.35, rough=.62))
    t.plate(0, 0, 128, 128, "bed", z=.6, gap=0, deep=0, r=0, tone=0)
    t.plate(0, 0, 31.7, 128, "acid", z=1.2, gap=0, bev=.7, deep=.6, r=0, tone=0)
    w, X, Y = t.window(0, 0, 31.7, 128)
    y = Y - X * .46
    i = t.id[w]
    i[(X < 31.7) & ((y / 32) % 1 < .5)] = t.names.index("stripe")
    t.id[w] = i
    return t.finish(rust=.2, dirt=1.1, scratch=1.3, wear=1.1)


def strip4(size):
    """the wall by the lift: dark green ducts between two rows of stripes, streaked concrete below"""
    t = Tile(size, 64, acid=ACID, green=Mat((.030, .105, .040), (.012, .040, .017), (.070, .200, .080), rough=.42, paint=1, under=(.20, .25, .20), wear=.62, vary=1.4), wall=Mat((.340, .365, .415), (.210, .225, .260), (.460, .490, .545), rough=.74, wear=.4))
    t.plate(0, 86, 128, 128, "wall", z=.4, gap=0, deep=0, r=0, tone=0)
    t.plate(0, 7, 128, 84, "black", z=-2.4, gap=0, deep=0, r=0, tone=0)
    for y0, y1, tone in ((7, 24.4, -.55), (24.6, 40, -.75), (46.5, 83.5, .1)):
        w, X, Y = t.window(0, y0, 128, y1)
        c, r = (y0 + y1) / 2, (y1 - y0) / 2
        q = (Y - c) / r
        t.put(w, np.abs(Y - c) - r, -1.8 + 2.8 * np.sqrt(np.clip(1 - q * q * .98, 0, 1)), "green", tone - .5 * np.abs(q) ** 3)
    for y, x0, x1 in ((8.2, 28, 66), (24.5, 0, 15), (24.5, 72, 128)):
        t.groove(x0, y, x1, y, .3, .3)
    for x, a, b in ((66.4, 9, 24), (74.4, 27, 40), (20.4, 47, 83), (55.4, 47, 83), (87.4, 47, 83), (102.6, 47, 83)):
        t.groove(x, a, x, b, .4, .5, "joint")
        t.bolt(x - 1.6, b - 4, .7); t.bolt(x + 1.6, b - 4, .7)
    t.pipe(-1, 43.2, 129, 43.2, 1.3, "gun", z=-2, tone=-.5, bands=(.2, .5, .8))
    for a, b in ((0, 6.2), (83.6, 86.8)):
        t.plate(0, a, 128, b, "acid", z=1.3, gap=0, bev=.6, deep=.5, r=0, tone=0)
        w, X, Y = t.window(0, a, 128, b)
        i = t.id[w]
        i[(Y > a) & (Y < b) & (((X + (Y - a) * 1.6) / 16 + (.45 if a else .12)) % 1 < .5)] = t.names.index("stripe")
        t.id[w] = i
    X, Y = t.everywhere()
    down = ss(86.6, 88, Y)
    drip = t.even(t.noise(40, 1, seed=87, oct=3))
    long_ = 96 + 20 * t.even(t.noise(24, 1, seed=88, oct=2))
    t.tint.append((down * ss(.45, .85, drip) * ss(long_, long_ - 14, Y), (.055, .050, .048), .85))
    t.tint.append((down * ss(103, 88, Y), (.120, .112, .110), .60))
    t.tint.append((down * np.maximum(np.exp(-((X - 9) / 5) ** 2), np.exp(-((X - 110) / 9) ** 2)) * ss(112, 94, Y), (.018, .017, .017), .95))
    return t.finish(rust=.25, dirt=1., scratch=1.1, run=.6)


def diag(size):
    """four steel pyramids"""
    t = Tile(size, 65, steel=Mat((.430, .425, .440), (.250, .245, .258), (.640, .635, .645), metal=.85, rough=.34))
    X, Y = t.everywhere()
    u, v = (X % 64) - 32, (Y % 64) - 32
    d = np.maximum(np.abs(u), np.abs(v))
    t.id[:] = t.names.index("steel")
    t.h = 1 + (32 - d) * .42 - .55 * (1 - np.clip((32 - d) / .7, 0, 1)) - 1.0 * np.exp(-((32 - d) / .45) ** 2)
    ridge = np.abs(np.abs(u) - np.abs(v))
    t.h -= .20 * (1 - ss(0, .9, ridge))
    face = np.where(np.abs(v) > np.abs(u), np.where(v < 0, .60, -.62), np.where(u < 0, .10, -.10))
    t.tone = face.astype(np.float32) + .30 * (1 - ss(.1, .7, ridge))
    brush = t.even(np.where(np.abs(v) > np.abs(u), t.noise(130, 9, seed=89, oct=3), t.noise(9, 130, seed=90, oct=3)))
    t.tone += .30 * (brush - .5)
    t.h += .015 * brush
    return t.finish(rust=.14, dirt=.9, scratch=2.2, cloud=.9)


def centr2(size):
    """the hold's hatch: a frame of plates round a middle in which moss and grime have settled"""
    t = Tile(size, 66, plate=Mat((.300, .322, .285), (.195, .212, .185), (.400, .425, .385), metal=.40, rough=.60), rim=Mat((.330, .355, .325), metal=.45, rough=.55))
    t.plate(0, 0, 128, 128, "rim", z=.6, gap=0, deep=0, r=0, tone=0)
    P = [(4, 4, 40, 40), (40, 4, 62.6, 28.6), (62.6, 4, 88.6, 28.6), (88.6, 4, 124.6, 40), (4, 40, 29, 62), (4, 62, 29, 88), (4, 88, 40, 123.6), (40, 99, 66, 123.6), (66, 99, 88.6, 123.6), (88.6, 88, 124.6, 123.6), (96, 40, 124.6, 64), (96, 64, 124.6, 88)]
    for q in P:
        t.plate(*q, "plate", z=1., gap=.3, bev=.6, deep=.5)
    t.shape([(40.4, 29), (88.2, 29), (95.6, 40.6), (95.6, 87.6), (88.2, 98.6), (40.4, 98.6), (29.4, 87.6), (29.4, 40.6)], "plate", z=.75, bev=.7, deep=.6, tone=-.15)
    for x0, y0, x1, y1 in P:
        for x, y in ((x0 + 2.6, y0 + 2.6), (x1 - 2.6, y0 + 2.6), (x0 + 2.6, y1 - 2.6), (x1 - 2.6, y1 - 2.6)):
            t.bolt(x, y, .8)
    for a in ((48, 58.6, 48, 65), (48, 65, 62.4, 65), (62.4, 65, 62.4, 80), (52, 60.6, 66, 60.6), (66, 60.6, 66, 67), (64.8, 48, 64.8, 58), (72.6, 48, 72.6, 60), (74.4, 55.4, 95, 55.4)):
        t.groove(*a, .5, .45, "joint", .3)
    X, Y = t.everywhere()
    t.tint.append((blobs(t, X, Y, [(26, 26, 9, 9), (101, 27, 9, 9), (26, 100, 9, 9), (101, 100, 9, 9), (64, 60, 15, 17), (86, 72, 13, 13), (54, 40, 10, 8), (68, 88, 8, 9), (40, 62, 8, 6)], 65, .75, .5), (.375, .385, .165), .50))
    return t.finish(rust=.16, dirt=1.1, scratch=1.2, cloud=1.)


def lines(size):
    """the hold's wall: sooty plates with odd seams, rust and damp coming down from above"""
    t = Tile(size, 67, wall=Mat((.190, .182, .190), (.095, .090, .094), (.300, .290, .300), metal=.4, rough=.62))
    G = [(0, 0, 51.5, 27.5), (51.5, 0, 100.5, 33), (100.5, 0, 128, 44), (0, 27.5, 16.5, 71), (16.5, 27.5, 57, 71), (57, 33, 100.5, 71), (100.5, 44, 128, 83), (0, 71, 39.6, 104), (39.6, 71, 100.5, 92), (39.6, 92, 53.5, 128), (0, 104, 39.6, 128), (53.5, 92, 60, 128), (60, 92, 128, 105), (60, 105, 128, 128), (100.5, 83, 128, 92)]
    for q in G:
        t.plate(*q, "wall", z=1. + t.rng.uniform(-.12, .12), gap=.26, bev=.5, deep=.42)
    for a in ((51.5, 8, 51.5, 20), (7, 50, 7, 70), (39.6, 85, 39.6, 102), (60, 80, 60, 122), (28, 27.5, 48, 27.5), (57, 22, 75, 22), (64, 33, 86, 33), (10, 71, 46, 71), (16, 81.5, 39, 81.5), (104, 83, 128, 83), (95, 97, 118, 97), (72, 105, 116, 105), (69, 112, 80, 112), (16.5, 45, 16.5, 70), (100.5, 68, 100.5, 83)):
        t.pipe(*a, .42, "bolt", z=.85, tone=.3)
    X, Y = t.everywhere()
    t.tint.append((blobs(t, X, Y, [(28, 6, 12, 10), (48, 3, 22, 9), (92, 8, 22, 11), (90, 26, 14, 16), (34, 18, 6, 12)], 66, .85, .5) * (Y < 90), (.215, .165, .090), .60))
    t.tint.append((ss(.3, .75, blobs(t, X, Y, [(38, 50, 16, 34), (92, 40, 10, 16), (60, 72, 16, 9), (60, 90, 6, 10)], 67, .8, .5)), (.045, .042, .040), .72))
    return t.finish(rust=.15, dirt=1.1, scratch=1.2, run=.8, cloud=1.3)


# ---- the hull's fittings (wpipe2 lies left of wpipe: what runs out of the one runs into the other)
def wpipe2(size):
    t = Tile(size, 68, hull=HULL, pale=Mat((.660, .655, .690), (.450, .445, .480), (.840, .835, .860), metal=.6, rough=.34), dim=Mat((.170, .150, .170), (.080, .070, .080), (.270, .245, .270), metal=.6, rough=.42))
    t.plate(0, 0, 128, 128, "hull", z=1., gap=0, deep=0, r=0, tone=0)
    for P in ([(150, 11.4), (84, 11.4), (73, 14), (64, 21), (60.4, 31), (62, 41), (69, 53), (83, 71.8), (150, 71.8)], [(150, 107.8), (102, 107.8), (93, 104), (87, 97), (85, 86.4), (150, 86.4)]):
        w, X, Y = t.window(58, 9, 128, 110)
        d = polygon(X, Y, smooth(P))
        t.put(w, d - 1.8, 1.5 + t.bevel(d - 1.8, 1.4, .6), "hull", .15)
        t.put(w, d, -4, "black", 0)
        for y, r, mat, z, tone in (((40.6, 6.4, "dim", -4.5, 0), (59, 7.2, "pale", -4., .15), (67.6, 2.8, "pale", -3., -.25), (28.6, 1.2, "dim", -4.8, -.4)) if P[0][1] < 50 else ((92.8, 1.3, "pale", -3.4, .2), (100, 2.4, "dim", -4.6, -.4))):
            q = Y - y
            t.put(w, np.maximum(np.abs(q) - r, d + .4), z + .8 * np.sqrt(np.clip(r * r - q * q, 0, None)), mat, tone - .4 * np.abs(q / r) ** 3)
        if P[0][1] < 50:
            for x in (95.6, 125.6):
                t.put(w, np.maximum(np.maximum(np.abs(X - x) - 3, np.abs(Y - 59) - 7.8), d + .4), -3.7 + .8 * np.sqrt(np.clip(61 - (Y - 59) ** 2, 0, None)), "pale", -.05)
    t.plate(82, 72.6, 128, 86, "hull", z=1.9, gap=0, bev=1.6, deep=1.2, r=2, tone=.45)
    t.groove(86, 81.6, 128, 81.6, .5, .4)
    t.plate(0, 0, 128, 6.4, "hull", z=1.35, gap=0, bev=.9, deep=.6, r=0, tone=.25)
    t.disc(50.4, 68.6, 6.6, 5.4, mat="hull", z=1.4, bev=1., deep=.6, tone=.2)
    t.disc(50.4, 68.6, 4.8, 3.7, mat="black", z=-1.4, deep=0)
    X, Y = t.everywhere()
    t.tint.append((blobs(t, X, Y, [(64, 86, 9, 10), (26, 24, 12, 8), (54, 112, 12, 9)], 68, .8), (.330, .430, .430), .4))
    return t.finish(rust=.2, dirt=1.15, scratch=1.5, cloud=1.3)


def wpipe(size):
    t = Tile(size, 69, hull=HULL, pale=Mat((.660, .655, .690), (.450, .445, .480), (.840, .835, .860), metal=.6, rough=.34), hose=Mat((.330, .520, .530), (.120, .230, .240), (.640, .790, .790), metal=.55, rough=.36), brass=Mat((.450, .380, .230), metal=.6, rough=.4))
    t.plate(0, 0, 128, 128, "hull", z=1., gap=0, deep=0, r=0, tone=.05)
    w, X, Y = t.window(0, 6, 72, 116)
    d = ellipse(X, Y, -4, 59.6, 66.5, 48.2)
    t.put(w, d - 2.6, 1.7 + t.bevel(d - 2.6, 2., .8), "hull", .25)
    t.put(w, d, -4.6, "black", 0)
    clip = lambda e: np.maximum(e, d + .3)
    # the hub, half of it here: a dished ring, the shaft in its middle, an arm with a gauge, two blades
    for P, tone in (([(12, 34), (28, 28), (40, 36), (21, 47)], -.7), ([(13, 81), (23, 73), (44, 84), (37, 93), (27.6, 98.4)], -.05)):
        e = polygon(X, Y, P)
        t.put(w, clip(e), -2. + t.bevel(e, 1., .8), "hull", tone)
    R = np.hypot(X, Y - 61)
    t.put(w, clip(R - 25), .4 + t.bevel(R - 25, 3.4, 2.4), "pale", -.05)
    t.put(w, clip(R - 13), -.4 + t.bevel(R - 13, 1., .8), "brass", -.2)
    t.put(w, R - 11.2, -3, "black", 0)
    e = box(X, Y, -4, 52.6, 8, 69.4, .8)
    t.put(w, e, .9 + t.bevel(e, .9, .8), "pale", .2)
    for y in (57, 61, 65):
        t.groove(1, y, 6, y, .5, .5)
    e = box(X, Y, 21, 54.6, 46, 67.4, .8)
    t.put(w, e, 1.2 + t.bevel(e, 1., .9), "pale", -.15)
    e = box(X, Y, 23.4, 56.6, 25.6, 65.4, 1)
    t.put(w, e, -.6, "black", 0)
    e = box(X, Y, 29.6, 56, 44.8, 66, .4)
    t.put(w, e, .7, "black", 0)
    for i in range(5):
        t.pipe(31 + i * 2.8, 58 + (i * 7 % 4), 31 + i * 2.8, 64.6 - (i * 5 % 3), .5, "hose", z=.6, tone=.3)
    for a, b in ((92, 5), (96.4, 4.2)):      # the bright runs that come in from the left
        t.put(w, np.maximum(clip(np.abs(Y - a) - 1.2), X - 18), -2.6 + .8 * np.sqrt(np.clip(1.44 - (Y - a) ** 2, 0, None)), "pale", 0)
    # the hose between its two sockets
    for cy, rx, ry in ((25, 18.4, 19.6), (90.6, 18.8, 20.4)):
        t.disc(89.6, cy, rx + 1.8, ry + 1.8, mat="hull", z=1.8, bev=1.6, deep=1., tone=.35)
    for cy, rx, ry in ((25, 18.4, 19.6), (90.6, 18.8, 20.4)):
        t.disc(89.6, cy, rx, ry, mat="black", z=-4.4, deep=0)
    w, X, Y = t.window(70, 14, 106, 104)
    trough = np.maximum(np.abs(X - 88.6) - 14.6, np.maximum(25 - Y, Y - 90))
    t.put(w, trough, -3., "black", 0)
    for i in range(12):
        y = 21.6 + 7.15 * i
        half = 12.6 - 2.6 * (abs(i - 5.5) / 5.5) ** 2
        v = Y - y - .016 * (X - 88) ** 2 * (1 if i < 6 else -1) * abs(i - 5.5) / 5.5
        e = np.maximum(np.abs(X - 88) - half, np.abs(v) - 2.5)
        t.put(w, e, -2.4 + 3.4 * np.sqrt(np.clip(1 - ((X - 88) / (half + .5)) ** 2, 0, 1)) + .9 * np.sqrt(np.clip(1 - (v / 2.6) ** 2, 0, 1)), "hose", .1 - .7 * (abs(i - 5.5) / 5.5) ** 3)
    X, Y = t.everywhere()
    t.tint.append((np.exp(-((ellipse(X, Y, 90, 92, 20, 22)) / 7) ** 2) * (Y > 58) * (.4 + .6 * t.even(t.noise(9, seed=91, oct=4))), (.120, .330, .340), .75))
    t.tint.append((blobs(t, X, Y, [(122, 60, 8, 10), (66, 118, 12, 7)], 69, .8), (.330, .430, .430), .35))
    return t.finish(rust=.2, dirt=1.15, scratch=1.4, cloud=1.2)


def rock(size):
    """broken stone at the bottom of a shaft, seen where a little light falls"""
    t = Tile(size, 70, "black", z=-6, stone=Mat((.270, .225, .165), (.110, .090, .065), (.420, .370, .280), rough=.90, wear=.3, dirt=.8))
    X, Y = t.everywhere()
    n = t.noise(9, seed=92, oct=4, gain=.6)
    left, right = np.interp(Y[:, 0], [30, 60, 90, 128], [52, 38, 30, 20])[:, None], np.interp(Y[:, 0], [30, 60, 80, 128], [82, 86, 97, 105])[:, None]
    d = np.maximum(np.maximum(left - X, X - right), 33 - Y) + 5 * n
    heap = ss(3, -6, d)
    a, e, w1 = t.cells(17, 3, 1.)
    b, f, w2 = t.cells(41, 4, 1.)
    big = ss(.02, .16, e) * (.55 + .8 * w1)
    small = ss(.03, .22, f) * (.4 + .6 * w2)
    coarse = ss(.40, .60, w1 + .25 * n)
    h = coarse * (big * 2.6 + .25 * t.noise(26, seed=93, oct=4)) + (1 - coarse) * (small * 1.3 + .4)
    t.h = np.where(heap > .02, -6 + heap * (3.2 + h) + 1.6 * heap, t.h).astype(np.float32)
    t.id[heap > .25] = t.names.index("stone")
    t.tone = (np.where(coarse > .5, .9 * (w1 - .5), .9 * (w2 - .5)) - .8 * (1 - ss(36, 84, Y))).astype(np.float32)
    t.tint.append((heap * ss(.70, .88, t.even(t.noise(12, seed=94, oct=4))), (.230, .250, .150), .5))
    t.veil.append((1 - ss(.05, .7, heap), (.010, .010, .010)))
    t.veil.append((ss(66, 34, Y) * .75, (.010, .010, .010)))
    return t.finish(rust=.2, dirt=1.1, scratch=0, cloud=.8, dents=1.5, grain=3)


def inside(size):
    """the ship's inner wall, one picture for many places: lamps, shells, a vent, stripes, the row of keys and small plates"""
    t = Tile(size, 71, "gun", z=0, wall=Mat((.560, .555, .580), (.400, .395, .420), (.680, .675, .700), metal=.35, rough=.50), pale=Mat((.760, .760, .755), (.560, .560, .555), (.880, .880, .875), rough=.48, paint=1, under=(.45, .45, .45), wear=.6), acid=ACID, brown=Mat((.215, .145, .025), (.130, .085, .015), (.310, .215, .055), rough=.6, paint=.8),
             navy=Mat((.250, .250, .400), rough=.5, paint=1), green=Mat((.085, .165, .075), (.040, .085, .035), (.150, .270, .130), rough=.5, paint=1), jade=Mat((.130, .300, .185), (.070, .170, .100), (.210, .420, .270), rough=.45, paint=1, under=(.22, .22, .16), wear=.7), copper=Mat((.560, .330, .130), metal=.7, rough=.4), lampbox=Mat((.620, .620, .610), metal=.4, rough=.45), pane=Mat((.95, .95, .90), rough=.3, wear=0, dirt=0))
    X, Y = t.everywhere()
    t.plate(0, 0, 128, 30, "gun", z=0, gap=0, deep=0, r=0, tone=.1)
    glow = np.zeros_like(X)
    for x0 in (3.6, 45.4, 87):
        t.plate(x0 - .6, 1, x0 + 38, 29, "black", z=.4, gap=0, bev=.6, deep=.5, tone=0)
        t.plate(x0, 1.6, x0 + 37, 27.2, "lampbox", z=1.6, gap=0, bev=.8, deep=.7, tone=0)
        t.plate(x0 + 2.4, 4, x0 + 34.6, 25, "pane", z=1.1, gap=0, bev=.4, deep=.3, r=.8, tone=0)
        for x in (x0 + 1.3, x0 + 35.7):
            for y in (3, 25.8):
                t.bolt(x, y, .7)
        d = box(X, Y, x0 + 2.4, 4, x0 + 34.6, 25, .8)
        glow = np.maximum(glow, np.clip(.5 - d * t.k, 0, 1))
    lens = .5 + .5 * np.cos(X * 2 * np.pi / 1.6) * np.cos(Y * 2 * np.pi / 1.6)      # the prisms pressed into the glass
    middle = np.max([np.exp(-((X - c) / 13.5) ** 2 - ((Y - 14.4) / 8.4) ** 2) for c in (22.6, 64.2, 105.8)], 0)
    shine = np.clip(.60 + .46 * middle - .10 * lens * (1 - middle), 0, 1)[..., None]
    t.glow.append((glow, np.array((.99, .985, .91), np.float32) * shine))
    t.h += glow * .10 * lens
    t.plate(0, 29.6, 128, 62.4, "wall", z=.2, gap=0, deep=0, r=0, tone=-.7)
    for x0, x1 in ((.8, 43.6), (44.4, 85.6), (86.4, 127.2)):      # the shells
        w, U_, V_ = t.window(x0, 30, x1, 62)
        c, r = (x0 + x1) / 2, (x1 - x0) / 2
        top = 30.6 + 5 * np.clip(np.abs(U_ - c) / r - .55, 0, 1) ** 2 * 5
        d = np.maximum(np.abs(U_ - c) - r, np.maximum(top - V_, V_ - 61.6))
        t.put(w, d, .5 + t.bevel(d, 3.2, 1.8) + 2. * (1 - ((U_ - c) / r) ** 2), "wall", .05)
        for x in (x0 + 3, x1 - 3):
            t.bolt(x, 58.6, .8)
    t.plate(0, 62.2, 128, 63.6, "black", z=-.6, gap=0, deep=0, r=0)
    t.plate(0, 63.6, 128, 83, "wall", z=1., gap=0, bev=.5, deep=.4, r=0, tone=.05)
    t.plate(1.6, 64, 126.4, 67, "pale", z=1.4, gap=0, bev=.4, deep=.3, tone=.1)
    for i in range(58):
        t.plate(3 + i * 2.12, 64.6, 4.1 + i * 2.12, 66.4, "black", z=-.6, gap=0, deep=0, r=.1)
    for x in (32, 64, 96):
        t.groove(x, 68, x, 82.6, .4, .4)
        t.bolt(x - 2, 70, .7); t.bolt(x + 2, 70, .7); t.bolt(x - 2, 80.6, .7); t.bolt(x + 2, 80.6, .7)
    t.plate(0, 83, 128, 85.4, "acid", z=1.3, gap=0, bev=.4, deep=.3, r=0, tone=0)
    t.stripes(0, 83, 128, 85.4, 128 / 31, 1.1, a="acid")
    t.plate(0, 85.4, 128, 86.8, "navy", z=.8, gap=0, bev=.3, deep=.25, r=0, tone=.1)
    t.plate(0, 86.8, 128, 97, "brown", z=.6, gap=0, bev=.4, deep=.3, r=0, tone=0)
    t.plate(0, 97, 128, 128, "black", z=-1.2, gap=0, deep=0, r=0)
    for i in range(3):      # keys
        x = .8 + 15.8 * i
        t.plate(x, 97.6, x + 14.4, 111.6, "pale", z=1., gap=0, bev=1.3, deep=1., r=1.4, tone=.05)
        t.plate(x, 113.2, x + 14.4, 127.4, "pale", z=1., gap=0, bev=1.3, deep=1., r=1.4, tone=-.05)
    for x in (3, 11.4):
        t.plate(x, 102.2, x + 1.7, 107, "copper", z=1.3, gap=0, bev=.3, deep=.2, tone=-.2)
        t.plate(x + .4, 102.7, x + 1.3, 106.5, "black", z=.6, gap=0, deep=0, r=.1)
    for a, b in ((4.8, 11.2), (16.8, 30.6)):
        t.groove(a, 104.4, b, 104.4, .35, .3, "copper")
    t.groove(1, 127, 15, 113.6, 2.2, 1.4, "black", .4)
    t.plate(18, 115, 29.6, 125.6, "copper", z=1.25, gap=0, bev=.3, deep=.2, r=1.6, tone=-.3)
    t.plate(18.7, 115.7, 28.9, 124.9, "pale", z=1.25, gap=0, bev=.3, deep=.2, r=1.2, tone=.1)
    for a in ((20.6, 118, 25.4, 117.4), (25.4, 117.4, 23, 120), (23, 120, 26, 121.4), (26, 121.4, 21.4, 123.6)):
        t.groove(*a, .7, .35, "black", .2)
    t.plate(34, 114.6, 45, 126, "copper", z=1.2, gap=0, bev=.2, deep=.1, r=.2, tone=-.3)
    t.plate(34.5, 115.1, 44.5, 125.5, "pale", z=1.2, gap=0, bev=.2, deep=.1, r=.2, tone=.1)
    for a in ((36, 123, 36.6, 117.6), (36.6, 117.6, 39.6, 123), (39.6, 123, 39.8, 117.8), (43, 118, 41.4, 121), (41.4, 121, 43.4, 124)):
        t.groove(*a, .7, .35, "black", .2)
    for i in range(4):      # small green plates, gone mouldy; below them the arrow plates
        x = 48.6 + 15.9 * i
        t.plate(x, 97.8, x + 14.4, 111.2, "jade" if i else "green", z=.8, gap=0, bev=.6, deep=.5, tone=0)
        t.plate(x + 6, 101, x + 9.6, 108, "gun", z=1.1, gap=0, bev=.4, deep=.3, tone=-.2)
        for px, py in ((x + 1.7, 99.6), (x + 12.7, 99.6), (x + 1.7, 109.4), (x + 12.7, 109.4)):
            t.bolt(px, py, .55)
        t.plate(x, 113, x + 14.6, 127.6, "green", z=.8, gap=0, bev=.6, deep=.5, tone=-.1)
        f = (lambda q: x + 14.6 - q) if i % 2 else (lambda q: x + q)
        t.shape([(f(1), 127), (f(8), 118), (f(14), 114), (f(14), 118.6), (f(8.6), 124), (f(6.4), 127)], "black", z=.2, bev=.2, deep=0)
        t.shape([(f(9.6), 126.6), (f(14), 121.6), (f(14), 126.6)], "jade", z=1., bev=.4, deep=.3)
        t.shape([(f(1.4), 114.4), (f(8), 114.4), (f(1.4), 122)], "jade", z=1., bev=.4, deep=.3, tone=-.4)
    t.tint.append((blobs(t, X, Y, [(72, 107, 9, 4), (88, 108, 9, 4), (104, 104, 8, 6), (55, 104, 7, 6)], 72, .9) * (Y > 97.5) * (Y < 111.5) * (X > 48) * (X < 112), (.235, .195, .110), .7))
    for y in (100.4, 104, 107.6):
        t.pipe(115, y, 124.6, y, .5, "copper", z=-.4, tone=.1)
    t.plate(113.6, 113.6, 127.2, 121.4, "pale", z=1., gap=0, bev=.7, deep=.6, tone=-.25)
    t.plate(113.6, 121.6, 127.2, 127.6, "acid", z=1., gap=0, bev=.5, deep=.4, tone=0)
    t.stripes(113.6, 121.6, 127.2, 127.6, 7.6, .9, a="acid")
    return t.finish(rust=.16, dirt=.85, scratch=1.1, run=.35)
