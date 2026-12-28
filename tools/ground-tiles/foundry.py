"""The command deck (control, m_contrl) and the foundry (midian): rusted plates, walkways between pipes, combs, copper pipes, pits."""
import numpy as np
from home import plant, seam
from kit import Mat, Tile, ellipse, ss

RUST = Mat((.330, .255, .140), (.165, .115, .060), (.510, .430, .245), metal=.30, rough=.66)
UMBER = Mat((.265, .260, .205), (.150, .142, .105), (.420, .415, .335), metal=.45, rough=.60)
PIPE = Mat((.330, .300, .215), (.160, .140, .090), (.500, .465, .345), metal=.6, rough=.48)
AMBER = Mat((.560, .310, .130), (.330, .160, .060), (.740, .460, .220), metal=.5, rough=.45)
COMB = Mat((.300, .245, .150), (.160, .125, .070), (.450, .380, .250), metal=.55, rough=.5)
BROWN, OCHRE = (.150, .075, .034), (.480, .390, .180)


def corroded(t, amount=1.):
    """rust that has eaten the plates: brown fields, ochre bloom, bare places rubbed by traffic, pits; all of even strength, so no one mark shows"""
    a, b, c = t.even(t.noise(7, seed=71, oct=6, gain=.68)), t.even(t.noise(9, seed=72, oct=6, gain=.7)), t.even(t.noise(30, seed=73, oct=4, gain=.7))
    t.tint.append((ss(.56, .80, a * .75 + c * .25), BROWN, .55 * amount))
    t.tint.append((ss(.66, .88, b * .7 + c * .3), OCHRE, .55 * amount))
    d, _, who = t.cells(70, 9)
    pit = np.sqrt(np.clip(1 - (d / (.10 + .30 * who)) ** 2, 0, 1)) * (who > .62) * ss(.45, .7, a)
    t.h -= .13 * pit
    t.h += .05 * ss(.60, .72, b * .7 + c * .3) - .06 * ss(.60, .72, a * .75 + c * .25)      # the scale stands up, its edges broken


def quarter(size, seed, mat):
    t = Tile(size, seed, plate=mat)
    for x in (0, 64):
        for y in (0, 64):
            t.plate(x, y, x + 64, y + 64, "plate", gap=.24, bev=.55, deep=.45, tone=t.rng.normal() * .10)
    for q in (0, 64):
        seam(t, q, 0, q, 128, 3.2, .66, 1.85)
        seam(t, 0, q, 128, q, 3.2, .66, 1.85)
    return t


def rust(size):
    t = quarter(size, 41, RUST)
    corroded(t)
    return t.finish(rust=.55, dirt=.9, scratch=1.3, cloud=.75, rust_colour=(.285, .140, .050))


def rust_control(size):
    t = quarter(size, 42, UMBER)
    corroded(t, .38)
    return t.finish(rust=.30, dirt=.9, scratch=1.3, cloud=.8, rust_colour=(.230, .160, .090))


# ---- the walkway and the walls under it
def teeth(t, x0, y0, x1, y1, n, mat="comb", z=.4, up=False, taper=.45):
    """a comb: n teeth to the tile, across a band that runs down it (or along it with up)"""
    p = 128 / n
    for i in range(n):
        c = (i + .5) * p
        a, b = p * .34, p * .34 * taper
        P = [(c - a, y0), (c + a, y0), (c + b, y1), (c - b, y1)] if up else [(x0, c - a), (x1, c - b), (x1, c + b), (x0, c + a)]
        t.shape(P, mat, z=z, bev=.8, deep=.7, tone=t.rng.normal() * .12)


def floor(size):
    t = Tile(size, 43, "black", z=-7, plate=RUST, pipe=PIPE, amber=AMBER, comb=COMB, hot=Mat((.700, .590, .470), (.450, .340, .250), (.880, .790, .680), metal=.5, rough=.42), rim=Mat((.115, .110, .085), metal=.4, rough=.6))
    r = np.random.default_rng(6)
    for side in (0, 1):
        f = lambda x: 127.4 - x if side else x
        for i in range(12):      # small lines down in the dark
            y = r.uniform(2, 116)
            t.pipe(f(r.uniform(1, 21)), y, f(r.uniform(1, 21)), y, .35, "pipe", z=-6.4, tone=-.8)
            x = f(r.uniform(1, 21))
            t.pipe(x, y, x, y + r.uniform(6, 30), .35, "pipe", z=-6.4, tone=-.8)
        for a, b in ((-1, 31), (32.4, 62), (66, 95), (97, 129)):
            t.pipe(f(16.4), a, f(16.4), b, 1.7, "hot", z=-4.5, rings=9.8, tone=.1)
            t.pipe(f(5.2), a + 3, f(5.2), b - 3, 2., "hot", z=-5.4, rings=3.4, tone=-.45, bands=(.06, .94))
        for y in (31.7, 62.6, 65.6, 96):
            t.pipe(f(1), y, f(21), y, .75, "amber", z=-3.6, tone=-.35)
        a, b = sorted((f(20.2), f(27)))
        teeth(t, f(26.8), 0, f(20.4), 0, 40, z=-1.)
        t.pipe(f(28.9), -2, f(28.9), 130, 1.25, "amber", z=-.4, rings=8, tone=.05)
        a, b = sorted((f(30.4), f(37.4)))
        t.plate(a, -5, b, 133, "rim", z=.55, gap=0, bev=.6, deep=.5, tone=0)
    ys = [0, 32, 64, 96, 128]
    for a, b in zip(ys, ys[1:]):
        t.plate(36.6, a, 95, b, "plate", z=1., gap=.24, bev=.55, deep=.45, tone=t.rng.normal() * .1)
    for y in (32, 96):
        seam(t, 38, y, 93.6, y, 2.9, .62, 1.8)
    for y in (0, 64):
        seam(t, 38, y, 93.6, y, 2.9, .5, 1.5)
    keep = t.h.copy()
    corroded(t, .9)
    X, _ = t.everywhere()
    on = (X > 37) & (X < 94.6)
    t.h = np.where(on, t.h, keep)
    t.tint = [(m * on, c, a) for m, c, a in t.tint]
    return t.finish(rust=.45, dirt=.9, scratch=1., cloud=.75, rust_colour=(.285, .140, .050))


def skirting(t):
    """the foot of the wall: rusted plates with square openings, hazard stripes along the ground"""
    t.plate(0, 97.7, 128, 99.4, "amber", z=1.6, gap=0, bev=.6, deep=.5, tone=0)
    t.plate(0, 99.4, 128, 105, "black", z=-3, gap=0, deep=0, tone=0)
    for a, b in ((0, 32), (32, 64), (64, 96), (96, 128)):
        t.plate(a, 105, b, 128, "plate", z=1., gap=.2, bev=.5, deep=.42, tone=t.rng.normal() * .1)
    for x in (32, 96):
        seam(t, x, 105.6, x, 124, 2.6, .55, 1.6)
    for x in (8, 41.6, 73, 104.4):
        t.plate(x - .9, 105.8, x + 15.9, 123.8, "plate", z=1.5, gap=0, bev=.6, deep=.5, tone=-.35)
        t.plate(x, 106.7, x + 15, 122.9, "black", z=-4, gap=0, deep=0, r=.2)
        for i in range(3):
            t.pipe(x + .2, 110 + i * 4.8, x + 14.8, 110 + i * 4.8, .55, "plate", z=-3., tone=-.75)
    t.stripes(0, 124.4, 128, 128, 8, -1.)


def rust_only(t, y0):
    keep, seen = t.h.copy(), len(t.tint)
    corroded(t, .8)
    X, Y = t.everywhere()
    on = (Y > y0) & (Y < 124.4) & (t.id == t.names.index("plate"))
    t.h = np.where(on, t.h, keep)
    t.tint[seen:] = [(m * on, c, a) for m, c, a in t.tint[seen:]]


WALL = dict(plate=RUST, pipe=PIPE, amber=AMBER, comb=COMB, pale=Mat((.540, .515, .440), (.320, .295, .235), (.720, .700, .630), metal=.65, rough=.42))


def clutter(t, seed, n, x0, y0, x1, y1, mat="pipe", z=-7):
    r = np.random.default_rng(seed)
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if i % 5 == 0:
            t.plate(x, y, min(x + r.uniform(2, 7), x1), min(y + r.uniform(1.5, 5), y1), mat, z=z + .5, gap=0, bev=.4, deep=.35, tone=-.95)
        elif i % 2:
            t.pipe(x, y, min(x + r.uniform(3, 16), x1), y, r.uniform(.25, .5), mat, z=z, tone=-.6)
        else:
            t.pipe(x, y, x, min(y + r.uniform(3, 14), y1), r.uniform(.25, .5), mat, z=z, tone=-.6)


def spine(size):
    t = Tile(size, 44, "black", z=-9, **WALL)
    clutter(t, 7, 46, 2, 34, 22, 97)
    clutter(t, 8, 30, 58, 30, 76, 97)
    clutter(t, 9, 36, 98, 34, 114, 97)
    teeth(t, 0, 2, 0, 14.5, 40, z=-1.2, up=True, taper=.35)
    t.plate(0, 0, 128, 2.2, "amber", z=-.4, gap=0, bev=.7, deep=.6, tone=-.2)
    for x, a in ((28, 21), (54, 19.5), (91, 20), (117, 19)):      # valves over the pipe
        t.plate(x - 3.6, a, x + 3.6, a + 4, "pipe", z=-4, gap=0, bev=.7, deep=.6, tone=-.3)
        t.pipe(x, a + 3, x, 27, 1.2, "pipe", z=-5, tone=-.4)
    t.pipe(-1, 27.6, 53.4, 27.6, 3.3, "pipe", z=-4.5, rings=9, bands=(.985,), tone=-.05)
    t.pipe(56.6, 27.6, 129, 27.6, 3.3, "pipe", z=-4.5, rings=9, bands=(.02,), tone=-.05)
    for x in (28, 92.6):
        t.pipe(x, 34, x, 88, 4.6, "pipe", z=-4.2, rings=5.6, bands=(.03, .97), tone=.15)
        t.plate(x - 6.6, 86.8, x + 6.6, 91, "pipe", z=-2.6, gap=0, bev=.7, deep=.6, tone=-.35)
        t.pipe(x, 90, x, 98, 5.4, "pipe", z=-5, tone=-.5)
    for x in (54, 118.4):
        t.pipe(x, 38, x, 62, 4., "pipe", z=-4.2, r2=3.3, rings=8, bands=(.04,), tone=.1)
        t.pipe(x, 62, x, 85, 3.3, "pipe", z=-4.2, r2=2., rings=7.7, tone=0)
        t.pipe(x, 85, x, 98, 1.7, "pipe", z=-4.6, bands=(.1, .8), tone=-.2)
    t.pipe(79.6, 37, 79.6, 71, 3.8, "pale", z=-3.6, rings=6.8, tone=.25)
    t.plate(74.6, 70.4, 84.6, 72.4, "amber", z=-1.6, gap=0, bev=.6, deep=.5, tone=.1)
    t.pipe(79.6, 74, 79.6, 91.6, 2.9, "pipe", z=-4, r2=2.4, rings=5, bands=(.04, .96), tone=.1)
    t.pipe(13.6, 58, 13.6, 88, .55, "pale", z=-5, tone=.2)
    for x in (4.2, 45.6, 48, 64.6, 104.4):
        t.pipe(x, 36, x, 97, .5, "pipe", z=-6.4, tone=-.45, bands=(.2, .6))
    skirting(t)
    rust_only(t, 105)
    return t.finish(rust=.32, dirt=.9, scratch=.9, run=.3, rust_colour=(.285, .140, .050))


def spine2(size):
    t = Tile(size, 45, "black", z=-6, slate=Mat((.315, .325, .350), (.200, .208, .228), (.430, .440, .468), metal=.55, rough=.52), **WALL)
    t.pipe(-1, 2.4, 129, 2.4, 3.3, "comb", z=-1.5, rings=32, tone=.2)
    t.pipe(-1, 6.6, 129, 6.6, 1.4, "comb", z=-2.6, tone=-.2)
    t.pipe(-1, 22.8, 129, 22.8, 2., "pale", z=-3.5, rings=16, bands=(.12, .37, .62, .87), tone=.1)
    for a, b, q in ((38, 65.6, (0, 32, 64, 96, 128)), (65.6, 98, (0, 32, 96, 128))):
        for x0, x1 in zip(q, q[1:]):
            t.plate(x0, a, x1, b, "slate", z=.8, gap=.2, bev=.5, deep=.42)
    seam(t, 0, 65.6, 128, 65.6, 2.67, .5, 1.5)
    for x in (32, 96):
        seam(t, x, 67.5, x, 97, 2.9, .5, 1.5)
    X, Y = t.everywhere()
    t.veil.append(((1 - ss(33, 56, Y)) * (Y > 26), (.012, .012, .013)))      # the wall rises into the dark
    t.tint.append((ss(.62, .85, t.even(t.noise(5, seed=74, oct=5, gain=.62))) * (Y < 97.6) * (Y > 38), (.255, .205, .160), .5))
    skirting(t)
    rust_only(t, 105)
    return t.finish(rust=.30, dirt=.9, scratch=1.1, run=.5)


def tiles(size):
    """composite flooring: four tiles, their weave pressed in small oblong fields"""
    t = Tile(size, 46, tile=Mat((.455, .490, .460), (.345, .375, .350), (.555, .575, .550), metal=.15, rough=.60, wear=.7, dirt=.8))
    for x in (0, 64):
        for y in (0, 64):
            t.plate(x, y, x + 64, y + 64, "tile", gap=.20, bev=.45, deep=.38, r=.4, tone=t.rng.normal() * .06)
    r = np.random.default_rng(12)
    for i in range(760):
        L, W = r.gamma(2.2, 2.) + 1, r.uniform(.35, 3.2)
        w_, h_ = (L, W) if r.random() < .5 else (W, L)
        x, y = r.uniform(0, 128), r.uniform(0, 128)
        w, X, Y = t.window(x, y, x + w_, y + h_)
        on = np.clip(.5 - np.maximum(np.abs(X - x - w_ / 2) - w_ / 2, np.abs(Y - y - h_ / 2) - h_ / 2) * t.k, 0, 1)
        q = r.normal() if i % 5 else -2.6
        t.tone[w] += on * q * .19
        t.h[w] += on * np.clip(q, -1, 1) * .06
    n = t.even(t.noise(4, seed=75, oct=4))
    t.tint.append((ss(.55, .98, n), (.480, .445, .435), .42))
    t.tint.append((ss(.55, .95, t.even(t.noise(5, seed=95, oct=4))), (.330, .420, .345), .55))
    X, Y = t.everywhere()
    t.h += .018 * np.sign(np.sin(X * 2 * np.pi * 1.5)) * np.sign(np.sin(Y * 2 * np.pi * 1.5))      # a fine weave underfoot
    return t.finish(rust=.08, dirt=.8, scratch=1.7, cloud=.55, dents=.6)


# ---- the foundry
def catg(size):
    """a grating of toothed rungs between two brass rails"""
    t = Tile(size, 47, "black", z=-6, rail=Mat((.460, .390, .230), (.250, .200, .110), (.640, .570, .380), metal=.6, rough=.46), rung=Mat((.400, .425, .440), (.220, .240, .250), (.590, .620, .635), metal=.75, rough=.4))
    t.plate(8, -5, 120, 133, "black", z=-6, gap=0, deep=0)
    for i in range(6):
        y = 14.6 + 21.5 * i
        t.plate(10, y - 2.6, 114.5, y + 2.2, "rung", z=-.4, gap=0, bev=.6, deep=.5, r=.4, tone=-.15)
        for k in range(9):
            x = 13 + k * 11.2
            t.shape([(x, y + 1), (x + 1.8, y - 5.2), (x + 5.4, y - 5.8), (x + 8.6, y + 1)], "rung", z=.6, bev=1.2, deep=1.1, tone=.25)
            t.disc(x + 4.2, y - 2.2, 1.5, mat="black", z=-2, deep=0)
        t.plate(9.6, y + 1.2, 115, y + 3., "rung", z=.3, gap=0, bev=.5, deep=.45, tone=.15)
        for x in (11.8, 116.6):
            t.pipe(x, y - 13, x, y + 3, .9, "rung", z=-1.4, tone=-.1)
    for x0, x1, xh in ((0, 7.6, 3.6), (119.8, 128, 124)):
        t.plate(x0, -5, x1, 133, "rail", z=1., gap=.2, bev=.7, deep=.6, tone=0)
        for i in range(16):
            y = 4 + 8 * i
            t.plate(xh - 1.7, y - 1.9, xh + 1.7, y + 1.9, "black", z=-2, gap=0, deep=0, r=.6)
    return t.finish(rust=.35, dirt=1., scratch=.8)


def centr(size):
    """a quarter of the round hatch: rust, a dark trough, the hazard ring, the steel dome"""
    t = Tile(size, 48, plate=RUST, dome=Mat((.255, .265, .275), (.090, .092, .096), (.400, .415, .425), metal=.75, rough=.34))
    for x in (0, 60):
        for y in (0, 64):
            t.plate(x, y, 60 if x == 0 else 128, y + 64, "plate", gap=.24, bev=.55, deep=.45, tone=t.rng.normal() * .1)
    for q in (0, 60):
        seam(t, q, 1, q, 127, 3.2, .66, 1.85)
    for q in (0, 64):
        seam(t, 1, q, 127, q, 3.2, .66, 1.85)
    X, Y = t.everywhere()
    R = np.hypot(X - 128, Y)
    keep = t.h.copy()
    corroded(t, .9)
    t.h = np.where(R > 94, t.h, keep)
    t.tint = [(m * ss(92, 98, R), c, a) for m, c, a in t.tint]
    w = np.ix_(np.arange(t.S), np.arange(t.S))
    t.put(w, R - 94, 1.6 + t.bevel(R - 94, .9, .7), "plate", -.6)
    t.put(w, R - 92, -2.6, "black", 0)
    ring = np.abs(R - 79) - 5.6
    t.put(w, ring, 1.6 + t.bevel(ring, 1.2, 1.), "yellow", 0)
    i = t.id[w]
    a = np.degrees(np.arctan2(Y, 128 - X))
    i[(ring < 0) & (((a / 90 * 21 + (R - 79) * .02) % 1) < .52)] = t.names.index("stripe")
    t.id[w] = i
    t.put(w, R - 73, -1.6, "black", 0)
    t.put(w, R - 70.6, 1.2 + t.bevel(R - 70.6, 2., 1.6) + 7 * np.sqrt(np.clip(1 - (R / 72) ** 2, 0, 1)), "dome", .75 - 1.35 * ss(8, 62, R))
    for r_ in (30, 52):
        t.h -= .35 * (1 - ss(.15, .55, np.abs(R - r_)))
    return t.finish(rust=.35, dirt=.95, scratch=1.3, cloud=.75, rust_colour=(.285, .140, .050))


COPPER = Mat((.560, .270, .130), (.310, .125, .055), (.760, .430, .235), metal=.70, rough=.42)


def chrm(size):
    """the great copper pipe, unrolled: its welds run across, one seam along it"""
    t = Tile(size, 49, copper=COPPER, soot=Mat((.140, .050, .025), rough=.8, wear=.2))
    ys = [17.6, 42, 77, 111]
    for a, b in ((-17, 17.6), (17.6, 42), (42, 77), (77, 111)):
        t.plate(0, a, 128, b, "copper", z=.8, gap=.35, bev=.9, deep=.6, r=.1, tone=t.rng.normal() * .12)
    for y in ys:
        t.pipe(-1, y, 129, y, .42, "copper", z=.62, tone=-.55)
    for x, z in ((3.4, .5), (15.6, .4)):
        t.pipe(x, -2, x, 130, .8, "copper", z=z, rings=3.2, tone=-.35)
    X, Y = t.everywhere()
    t.tint.append((np.exp(-((X - 77) / 15) ** 2), (.80, .52, .30), .50))      # worn bright along its back
    t.tint.append((ss(.62, .92, t.even(t.noise(6, seed=76, oct=5, gain=.65))) * ss(22, 52, np.abs(X - 77)), (.270, .110, .055), .55))
    t.tint.append((ss(.90, .98, t.even(t.noise(11, seed=77, oct=5, gain=.7))), (.290, .420, .340), .30))
    return t.finish(rust=.25, dirt=.8, scratch=1.3, cloud=1.)


def chrm2(size):
    """the pit's wall: a rusted grating at its lip, then the dark with the pipes going down"""
    t = Tile(size, 50, "black", z=-8, plate=RUST, copper=COPPER, dim=Mat((.330, .150, .060), (.120, .050, .020), (.520, .260, .110), metal=.5, rough=.5))
    for x, a, b, q, r in ((34, 51, 100, -1., .8), (47, 48, 105, .1, 1.), (53, 60, 98, -.7, .9), (59.8, 48, 106, .5, 1.2), (66.4, 48, 100, -1.2, .8), (72.4, 49, 104, .1, 1.), (96.4, 18, 92, -.3, .9), (106.4, 18, 34, -.5, .8), (106.2, 57, 104, -.2, 1.1), (14, 52, 104, -.2, 1.2)):
        t.pipe(x, a, x, b, r, "dim", z=-6, tone=q, bands=(.02, .5))
    t.pipe(6, 53, 16, 53, .8, "dim", z=-5.6, tone=.1)
    t.pipe(108, 53, 115, 53, .7, "dim", z=-5.6, tone=-.1)
    t.pipe(3, 20, 3, 118, 4., "copper", z=-5, rings=14, tone=-.75)
    t.pipe(118, 24, 118, 118, 4.2, "copper", z=-5.4, rings=14, tone=-.55)
    t.pipe(125.4, 13, 125.4, 118, 4.6, "copper", z=-4.6, rings=12, tone=.15)
    X, Y = t.everywhere()
    t.veil.append((ss(66, 108, Y) + .0, (.012, .008, .006)))
    t.veil.append((.55 * ss(.35, .9, t.even(t.noise(6, 4, seed=78, oct=3))) * (Y > 14), (.012, .008, .006)))
    t.plate(-2, 0, 130, 11, "plate", z=.6, gap=0, bev=.9, deep=.8, r=0, tone=-.35)
    for i in range(16):
        t.plate(1.6 + 8 * i, 2.6, 6.4 + 8 * i, 8.4, "black", z=-2, gap=0, deep=0, r=.8)
    t.pipe(-1, 11, 129, 11, .8, "plate", z=.3, tone=.1)
    return t.finish(rust=.35, dirt=.8, scratch=.6)


def glss(size):
    """a round window in the rust; behind its glass the sun over a far planet"""
    t = Tile(size, 51, plate=RUST, brass=Mat((.560, .420, .210), (.340, .235, .110), (.740, .600, .350), metal=.75, rough=.36), glass=Mat((.02, .03, .04), rough=.12, wear=0, dirt=0, vary=0))
    t.plate(0, 0, 128, 128, "plate", z=1., gap=.2, bev=.5, deep=.4, tone=0)
    for q in ((0, 0, 128, 0), (0, 0, 0, 128)):
        seam(t, *q, 3.2, .66, 1.85)
    keep = t.h.copy()
    corroded(t, .8)
    X, Y = t.everywhere()
    R = np.hypot(X - 63.6, Y - 63.2)
    t.h = np.where(R > 62, t.h, keep)
    t.tint = [(m * (R > 62), c, a) for m, c, a in t.tint]
    t.disc(63.6, 63.2, 60.2, mat="black", z=.2, deep=0)
    t.disc(63.6, 63.2, 58.4, mat="glass", z=-.6, deep=0, dome=1.6)
    t.ring(63.6, 63.2, 58.4, 61, "brass", z=1.2, tube=.9, bev=.5, deep=.4)
    d = np.hypot(X - 43, Y - 82.5)
    n1, n2 = t.noise(3, seed=79, oct=4), t.noise(4, seed=80, oct=5)
    sea = np.stack([.012 + .010 * n2, .060 + .035 * n1, .080 + .035 * n1], -1) * np.clip(1.25 - Y / 200 - .4 * ss(84, 128, X) - .5 * ss(64, 0, Y), .15, 1)[..., None]
    sky = np.clip(sea, .004, 1)
    for c, r_, p, q in (((.10, .34, .36), 66, 2.2, .75), ((.36, .80, .86), 45, 2.6, .80), ((.97, 1., 1.), 30, 4.2, 1.)):
        g = np.exp(-(d / r_) ** p)[..., None] * q
        sky = sky * (1 - g) + np.array(c, np.float32) * g
    for c, x, y, r_, q in (((.22, .40, .12), 79, 47, 11, .30), ((.42, .24, .08), 80, 41, 5, .30), ((.30, .24, .34), 74, 108, 26, .45)):      # veils of gas
        g = np.clip(np.exp(-(np.hypot(X - x, Y - y) / r_) ** 2) * (.7 + .6 * n2) * q, 0, 1)[..., None]
        sky = sky * (1 - g) + np.array(c, np.float32) * g
    e = np.hypot(X - 75, Y - 20.4)
    ray = np.exp(-np.abs(X - 75) / .5 - np.abs(Y - 20.4) / 6) + np.exp(-np.abs(Y - 20.4) / .5 - np.abs(X - 75) / 6)
    star = np.clip(np.exp(-(e / 2.4) ** 2) + .55 * np.exp(-e / 4) + .5 * ray, 0, 1)[..., None]
    sky = sky * (1 - star) + np.array((.93, .95, 1.), np.float32) * star
    r = np.random.default_rng(3)
    for i in range(90):      # stars, faint near the sun
        x, y = r.uniform(5, 122), r.uniform(5, 122)
        if np.hypot(x - 43, y - 82) > 46:
            s = np.clip(1.3 - np.hypot(X - x, Y - y) / r.uniform(.12, .3), 0, 1) * r.uniform(.25, .9)
            sky = np.maximum(sky, s[..., None] * np.array((.8, .88, .95), np.float32))
    t.glow.append((np.clip(.5 - (R - 58.2) * t.k, 0, 1), sky.astype(np.float32)))
    return t.finish(rust=.45, dirt=.95, scratch=1., cloud=.75, rust_colour=(.285, .140, .050))


def grid(size):
    """the drain: a flaking flange round an opening with five bars"""
    t = Tile(size, 52, plate=Mat((.215, .165, .090), (.105, .072, .038), (.390, .320, .180), metal=.35, rough=.6), flange=Mat((.330, .380, .390), (.150, .170, .175), (.560, .580, .570), metal=.6, rough=.42), red=Mat((.270, .045, .032), (.120, .022, .016), (.400, .085, .060), rough=.5, paint=1, under=(.40, .44, .45)),
             bar=Mat((.560, .455, .455), (.330, .260, .260), (.720, .620, .615), metal=.45, rough=.45))
    t.plate(0, 0, 128, 128, "plate", z=1., gap=.2, bev=.5, deep=.4, tone=0)
    for q in ((0, 0, 128, 0), (0, 0, 0, 128)):
        seam(t, *q, 3.2, .66, 1.85)
    X, Y = t.everywhere()
    R = np.hypot(X - 64.4, Y - 63.4)
    keep = t.h.copy()
    corroded(t, .8)
    t.h = np.where(R > 60, t.h, keep)
    t.tint = [(m * (R > 60), c, a) for m, c, a in t.tint]
    t.disc(64.4, 63.4, 60, mat="plate", z=.2, bev=1.4, deep=1., tone=-.75)
    t.ring(64.4, 63.4, 59, 60.6, "plate", z=1., tube=.4, tone=.3)
    t.ring(64.4, 63.4, 41.4, 49.6, "flange", z=1.3, bev=1.1, deep=.9, tone=-.1)
    t.ring(64.4, 63.4, 33, 42.4, "flange", z=2., bev=1.3, deep=1.1, tone=.15)
    a = np.degrees(np.arctan2(Y - 63.4, X - 64.4)) % 360
    n = t.noise(10, seed=85, oct=5, gain=.66)
    old = np.maximum.reduce([1 - np.abs((a - m + 180) % 360 - 180) / w for m, w in ((232, 48), (20, 62), (62, 40), (196, 14), (300, 18))])
    t.recolour((R > 40) & (R < 49.6) & (old + .45 * n > .12), "red", "flange")
    for i in range(16):
        q = np.radians(22.5 * i + 8)
        t.bolt(64.4 + 45.4 * np.cos(q), 63.4 + 45.4 * np.sin(q), 1.5, kind="hex")
    t.disc(64.4, 63.4, 33.2, mat="black", z=-6, deep=0)
    for y, w_, h_ in ((40, 18, 2.4), (52.2, 28, 2.5), (63.8, 29.6, 2.8), (75.2, 28.4, 2.5), (87.4, 18, 2.4)):
        t.disc(64.2, y, w_, h_, mat="bar", z=-1.2, bev=1.4, deep=1.1, dome=.5, tone=.1)
    return t.finish(rust=.45, dirt=1., scratch=1., cloud=.8, rust_colour=(.285, .140, .050))


def rdrip(size):
    """the wall under a ledge: two combs with the amber line between them, then pipes in the dark"""
    t = Tile(size, 53, "black", z=-9, plate=RUST, pipe=PIPE, amber=AMBER, comb=COMB)
    clutter(t, 14, 90, 1, 60, 127, 82, z=-7.5)
    teeth(t, 0, 11.6, 0, 4.6, 52, z=-1.2, up=True, taper=.4)
    teeth(t, 0, 19.6, 0, 30.6, 52, z=-1.2, up=True, taper=.35)
    t.plate(0, 12, 128, 19.4, "comb", z=-.8, gap=0, bev=1., deep=.8, r=0, tone=-.1)
    t.pipe(-1, 16.6, 129, 16.6, 1.2, "amber", z=-.4, rings=8, tone=0)
    t.pipe(-1, 45, 54, 45, 3.5, "pipe", z=-5, rings=9, bands=(.985,), tone=-.30)
    t.pipe(57.6, 45, 129, 45, 3.5, "pipe", z=-5, rings=9, bands=(.02,), tone=-.30)
    t.pipe(2, 88.6, 118, 88.6, 5.6, "pipe", z=-6, rings=7.4, bands=(.13, .34, .53, .7), tone=-.15)
    t.pipe(-1, 88.6, 3, 88.6, 3, "pipe", z=-6.5, tone=-.5)
    t.pipe(117, 88.6, 129, 88.6, 3, "pipe", z=-6.5, tone=-.5)
    t.pipe(4, 115.6, 62, 114.4, 3.2, "pipe", z=-6, rings=10.4, bands=(.1, .62), tone=-.35)
    t.pipe(65.5, 113.6, 122, 112.4, 4.7, "pipe", z=-5.4, rings=8, bands=(.015, .26, .5, .98), tone=.05)
    t.pipe(-1, 116, 5, 116, 1.6, "pipe", z=-6.6, tone=-.6)
    t.pipe(121, 112.4, 129, 112.4, 1.8, "pipe", z=-6.6, tone=-.6)
    for x in (3.6, 9.6, 118.6, 125):
        t.pipe(x, 66, x, 122, .7, "pipe", z=-4.6, tone=-.35, bands=(.1, .9))
    for y in (101.4, 105):
        t.pipe(40, y, 64, y, .4, "pipe", z=-6.8, tone=-.5)
    t.plate(0, -1.8, 128, 1.8, "plate", z=.8, gap=0, bev=.6, deep=.5, r=0, tone=-.1)
    t.bolts(2, 0, 126, 0, 32, .6)
    return t.finish(rust=.35, dirt=.9, scratch=.7, run=.3, rust_colour=(.285, .140, .050))


def spip(size):
    t = Tile(size, 54, "black", z=-9, works=Mat((.470, .250, .145), (.190, .085, .042), (.730, .500, .350), metal=.78, rough=.36, vary=1.35))
    plant(t, "works", 0)
    t.pipe(5.5, -2, 5.5, 14, 2.4, "works", z=-4, tone=-.1, bands=(.9,))
    for y in (2.4, 6.2):
        t.pipe(84, y, 128, y, .7, "works", z=-1, tone=-.2, bands=(.2, .6))
    X, Y = t.everywhere()
    on = t.id != t.names.index("black")
    t.tint.append((on * ss(.55, .88, t.even(t.noise(5, 9, seed=96, oct=5, gain=.62))), (.150, .070, .042), .62))
    t.tint.append((on * ss(.62, .92, t.even(t.noise(7, 5, seed=97, oct=4))), (.520, .440, .370), .50))
    return t.finish(rust=.22, dirt=.95, scratch=.9, run=.4)
