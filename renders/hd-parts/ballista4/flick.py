"""Retouches on a drawing before Gemini smooths them (coordinates as seen at 1932 px).   blender -b -P flick.py -- a|b"""
import bpy, sys, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/ballista4/"; which = sys.argv[-1]; F = 2048 / 1932
i = bpy.data.images.load(W + which + ".png"); w, h = i.size; p = np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy()
Y, X = np.mgrid[:h, :w].astype(np.float32); X /= F; Y /= F
rng = np.random.default_rng(1)
def poly(q):
    m = np.zeros((h, w), bool); q = np.array(q, float); j = len(q) - 1
    for k in range(len(q)):
        (x0, y0), (x1, y1) = q[k], q[j]
        if y0 != y1: m ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
        j = k
    return m
def steel(q, f=.5):  # what is yellow or orange in the area becomes dark gunmetal, its light and shade stay
    r, g, b = p[..., 0], p[..., 1], p[..., 2]; k = np.clip((np.minimum(r, g * 1.9) - b) / np.maximum(r, .02) * 2.2, 0, 1) * np.clip((g / np.maximum(r, .02) - .5) * 8, 0, 1) * poly(q); l = (r * .5 + g * .5) * f
    for c, t in ((0, .92), (1, .98), (2, 1.06)): p[..., c] = p[..., c] * (1 - k) + l * t * k
def louvres(q, n):  # quad: top left, top right, bottom right, bottom left
    a, b, c, d = np.array(q, float); m = poly(q); p[m, :3] = .06
    for k in range(n):
        t0, t1 = (k + .18) / n, (k + .72) / n; L, R = (lambda t: a + (d - a) * t), (lambda t: b + (c - b) * t); e = .05
        s0, s1 = L(t0) + (R(t0) - L(t0)) * e, R(t0) + (L(t0) - R(t0)) * e; s2, s3 = R(t1) + (L(t1) - R(t1)) * e, L(t1) + (R(t1) - L(t1)) * e
        p[poly([s0, s1, s2, s3]), :3] = (.36, .37, .39); mid = (s0 + s3) / 2, (s1 + s2) / 2; p[poly([s0, s1, mid[1], mid[0]]), :3] = (.52, .53, .55)
def disc(x, y, rx, ry, sx, sy):  # laid over with the armour beside it
    d = ((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2; k = np.clip((1.15 - d) / .15, 0, 1)[..., None]; dx, dy = round(sx * F), round(sy * F); s = np.roll(p, (-dy, -dx), (0, 1))[..., :3]
    p[..., :3] = p[..., :3] * (1 - k) + s * k
def red(x, y, rx, ry):
    d = ((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2; edge = (d > 1.05) & (d < 1.35); c = np.median(p[edge, :3], 0); k = np.clip((1.08 - d) / .1, 0, 1)[..., None]
    p[..., :3] = p[..., :3] * (1 - k) + c * k
if which == "a":
    red(282, 418, 50, 82); red(1240, 382, 52, 86); red(1391, 1337, 86, 86)
    p[(X > 800) & (X < 830) & (Y > 1235) & (Y < 1390) & poly([(806, 1235), (830, 1235), (830, 1392), (812, 1392)]), :3] = 1; p[poly([(140, 1235), (163, 1240), (157, 1392), (140, 1392)]), :3] = 1
    # the bays beside the nose and the louvre blocks of the flanks in black steel
    steel([(150, 1390), (240, 1390), (345, 1590), (150, 1590)], .55); steel([(725, 1390), (815, 1390), (815, 1590), (625, 1590)], .55)
    steel([(357, 545), (510, 565), (575, 672), (530, 660), (395, 695), (355, 680)], .55); steel([(1566, 1400), (1705, 1400), (1700, 1575), (1566, 1575)], .55)
    steel([(1100, 408), (1147, 432), (1147, 520), (1125, 500)], .55)
    louvres([(1145, 1635), (1222, 1635), (1222, 1757), (1145, 1757)], 5); louvres([(1300, 1635), (1382, 1635), (1382, 1757), (1300, 1757)], 5)
    louvres([(153, 597), (180, 617), (190, 690), (163, 667)], 5); louvres([(212, 643), (240, 662), (252, 740), (225, 718)], 5)
    louvres([(1226, 665), (1251, 684), (1266, 760), (1240, 740)], 5); louvres([(1303, 720), (1333, 742), (1352, 828), (1321, 804)], 5)
    louvres([(1406, 622), (1438, 640), (1438, 732), (1406, 712)], 5); louvres([(1482, 668), (1524, 690), (1524, 782), (1482, 760)], 5); louvres([(1735, 596), (1765, 606), (1768, 702), (1735, 688)], 5)
else:
    steel([(140, 1585), (830, 1585), (830, 1840), (140, 1840)], .5); steel([(335, 690), (620, 690), (620, 830), (335, 830)], .5); steel([(1610, 1560), (1710, 1560), (1710, 1620), (1500, 1795), (1510, 1770)], .5)
o = bpy.data.images.new("o", w, h); o.pixels.foreach_set(p[::-1].ravel()); o.filepath_raw = W + which + "-flick.png"; o.file_format = "PNG"; o.save()
