"""The Widow by hand, after renders/concepts/endgame/widow/widow-c.png: the narrow head (rings of eight corners along x) with its two fangs under the eye box, one gun seat with the hose under it (the other by :flip),
the dark bellows towards the abdomen (hand-harvester/wleib), the small eight-cornered pelvis. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
from turm_teile import face
sys.path.insert(0, W + "hand-reaper"); from rteile import vent
sys.path.insert(0, W + "hand-harvester"); from hteile import Hull, hose, rost


def S(x, yt, zt, ys, zh, zl, yb, zb): return [V((x, y, z)) for y, z in ((yt, zt), (ys, zh), (ys, zl), (yb, zb), (-yb, zb), (-ys, zl), (-ys, zh), (-yt, zt))]


# sides: 0 brow slope right, 1 cheek right, 2 jaw right, 3 underneath, 4 jaw left, 5 cheek left, 6 slope left, 7 roof
H = Hull([S(.90, .20, .98, .47, .74, .16, .30, -.06), S(.52, .27, 1.42, .64, 1.02, .06, .40, -.22), S(-.12, .31, 1.70, .71, 1.16, .02, .44, -.28), S(-.72, .30, 1.62, .67, 1.16, .12, .42, -.14), S(-1.12, .24, 1.40, .54, 1.04, .26, .34, .06)], (0, 0, .7))


def head(k):
    k.group("rumpf", mirror=True); k.loft(H.R, "black", wh=.024); k.mid = H.mid; X = (1, -1)
    for a, b in (((7, .64, 1), (0, 0, .94)), ((6, .06, 1), (7, 0, .36))): k.skin(H.sheet(*a, .04, 2.92) + H.sheet(*b, .04, 2.92), .050, "red", inset=.008, wh=.018, fold=1.4)      # the hood: a long plate each side of the ridge, folded over its edge
    k.skin(H.sheet(7, .43, .57, .06, 1.30), .045, "yellow", inset=.004, wh=.010); k.skin(H.sheet(7, .42, .58, 1.36, 2.90), .040, "gun", inset=.004, wh=.010)
    k.skin([q for j in (5, 6, 7, 0, 1) for q in H.sheet(j, 0, 1, 3.10, 3.62)], .045, "yellow", inset=.006, wh=.012)      # the yellow band behind it
    for j in (0, 6):
        for u, v in ((.2, .30), (.8, .30), (.2, 1.75), (.8, 1.75), (.2, 2.72), (.8, 2.72)): k.bolts(H.fr(j, u if j == 0 else 1 - u, v), [(0, 0)], r=.022, h=.070)
        F = H.fr(j, .5, 2.26); u_ = F.u if F.u.x > 0 else -F.u; F = B.Frame(F.o, V((1, 0, 0)), F.n.cross(V((1, 0, 0))), F.n); k.rect(F, -.17, .17, -.12, .12, .066, "gun", h0=.02, cut=.03, wh=.010); rost(k, B.Frame(F.o + F.n * .064, F.u, F.v, F.n), -.125, .125, -.085, .085, 3)
    for j, s in ((1, 1), (5, -1)):
        k.skin(H.sheet(j, .05, .95, .05, 1.34), .050, "red", inset=.010, wh=.016, fold=1.2)
        F = B.Frame(H.P(j, .28 if s > 0 else .72, .74), (1, 0, 0), (0, 0, 1), (0, s, 0)); d = (H.P(j, .5, .9) - H.P(j, .5, .1)).normalized(); F = B.Frame(F.o, -d, (0, 0, 1), (0, s, 0))      # the amber side window, as on the picture
        k.plate(F, [(-.155, -.10), (.13, -.10), (.165, .01), (.10, .10), (-.155, .10)], .078, "gun", h0=.02, wh=.010); k.plate(F, [(-.115, -.062), (.105, -.062), (.125, .01), (.08, .062), (-.115, .062)], .084, "hole", h0=.04, low=False, wh=.006); k.plate(F, [(-.095, -.044), (.092, -.044), (.106, .008), (.068, .044), (-.095, .044)], .089, "lamp", h0=.05, low=False, wh=.004)
        k.skin(H.sheet(j, .06, .94, 1.42, 2.95), .032, "gun", inset=.010, wh=.012, low=False); F = B.Frame(H.P(j, .62 if s > 0 else .38, 2.2), (1, 0, 0), (0, 0, 1), (0, s, 0)); vent(k, F, -.28, .28, -.22, .16, 4, h=.050, mat="steel", w=.035)
        for u, v in ((.86, .28), (.86, 1.12), (.14, 1.18)): k.bolts(H.fr(j, u if s > 0 else 1 - u, v), [(0, 0)], r=.022, h=.070)
    for j in (2, 4): k.skin(H.sheet(j, .06, .94, .30, 1.90), .034, "gun", inset=.012, wh=.012); k.skin(H.sheet(j, .06, .94, 2.05, 3.60), .034, "gun", inset=.012, wh=.012, low=False)
    # the face: a dark frame the eye box stands in, the grille of the mouth, a fang each side of it
    k.loft([[V((x, y, z)) for y, z in ((-h, .10), (-h, .56), (-h + .08, .66), (h - .08, .66), (h, .56), (h, .10))] for x, h in ((.60, .58), (.86, .58), (.90, .54))], "gun", cap0=False, wh=.012)
    k.loft([[V((x, y, z)) for x, y, z in ((.60, -h, z1), (.90, -h * .9, z1), (.90, h * .9, z1), (.60, h, z1))] for h, z1 in ((.30, .12), (.24, -.26))], "black", cap0=False, wh=.012)
    for i in range(3): z = .06 - i * .10; k.box((.86, -.15, z - .026), (.945, .15, z + .026), "steel", wh=.008, low=False)
    for s in X:
        f = lambda x0, x1, y0, y1, z: [V((x, s * y, z)) for x, y in ((x0, y0), (x1, y0 + .03), (x1, y1 - .06), (x0, y1))]
        r = [f(.56, .985, .20, .565, .12), f(.58, 1.00, .20, .52, -.10), f(.66, .97, .185, .40, -.42), f(.74, .90, .17, .27, -.66)]; k.loft(r[:3] + [at(r[2], r[3], .35)], "red", cap1=False, wh=.018, fold=1.4); k.loft([at(r[2], r[3], .30), r[3], [V((.83 + .02 * a, s * (.205 + .015 * b), -.80)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], "steel", cap0=False, wh=.010)
        F = B.Frame((1.00, s * .365, -.08), (0, 1, 0), V((-.02, 0, 1)).normalized(), (1, 0, 0)); k.rect(F, -.065, .065, -.16, .10, .018, "gun", h0=-.03, low=False, wh=.006); k.rect(F, -.040, .040, -.13, .07, .022, "hole", h0=-.01, low=False, wh=.003); k.bolts(F, [(0, .15)], r=.020, h=.016)
    # the bellows to the abdomen, a steel hoop at its end
    C = lambda x, r, n: ringx(r, x, 0, .80 + min(.44, (-1.0 - x) * 1.6), n); L = [(-.98, .56), (-1.03, .66), (-1.10, .66), (-1.15, .60), (-1.20, .66), (-1.27, .66), (-1.32, .62), (-1.37, .68), (-1.62, .68)]
    k.loft([C(x, r, 16) for x, r in L], "gun", cap1=False, high=False); k.loft([C(x, r, 48) for x, r in L], "gun", cap1=False, low=False, wh=.010)
    k.hull([V((x, y, z)) for x, h, z0, z1 in ((-.60, .50, -.10, .60), (-1.30, .42, .32, .90)) for y in (-h, h) for z in (z0, z1)], "black", wh=.02, low=False)
    # the neck on the pelvis
    c = lambda r, z, n: [V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
    k.loft([c(.47, -.34, 16), c(.47, .02, 16)], "black", cap1=False, high=False); k.loft([c(.44, -.345, 48), c(.47, -.325, 48), c(.47, -.26, 48), c(.445, -.24, 48), c(.445, -.20, 48), c(.47, -.18, 48), c(.47, .02, 48)], "steel", cap1=False, low=False, wh=.006)


GY, GZ, GX = 1.133, .634, -.069


def arm(k):
    """the gun's seat: a round drum out of the head, closed by a dark plate with a steel hoop; a red shell over it; under it a hose from the cheek to the back of the head"""
    k.group("arm"); D = lambda y, r, n: [V((GX + math.cos(2 * math.pi * (i + .5) / n) * r, y, GZ + math.sin(2 * math.pi * (i + .5) / n) * r)) for i in range(n)]; L = [(.50, .36), (.70, .36), (.73, .43), (.84, .43), (.885, .39)]
    k.loft([D(y, r, 14) for y, r in L], "steel", cap0=False, high=False); k.loft([D(y, r, 42) for y, r in L], "steel", cap0=False, low=False, wh=.012); F = B.Frame((GX, .885, GZ), (1, 0, 0), (0, 0, 1), (0, 1, 0)); disc(k, F, 0, 0, .33, .012, "gun", n=36, low=False, wh=.004); hoop(k, F, 0, 0, .16, .22, .022, "steel", n=30, low=False, wh=.006); k.bolts(F, [(.275 * math.cos(t), .275 * math.sin(t)) for t in (.4, 1.44, 2.49, 3.54, 4.58, 5.63)], r=.026, h=.026)
    q = [[V((GX + math.cos(t) * r, y, GZ + math.sin(t) * r)) for t in (math.radians(v) for v in (18, 54, 90, 126, 162))] for r, y in ((.555, .66), (.555, .90))]; k.mid = V((GX, .8, GZ))
    k.skin([[q[0][i], q[0][i + 1], q[1][i + 1], q[1][i]] for i in range(4)], .045, "red", inset=0, h0=-.02, wh=.014, fold=1.4); k.loft([[V((GX + x, y, GZ + z)) for x, z in ((-.10, .30), (.10, .30), (.10, .55), (-.10, .55))] for y in (.60, .82)], "gun", cap0=False, wh=.010)
    p = [(.48, .60, .10), (.40, 1.02, -.14), (-.55, 1.12, -.10), (-.86, .52, .36)]; h_ = hose(k, p, .098, .118, 20, "gun", n=8, m=9)
    for f, g in ((0., .06), (.94, 1.)):
        a, d = h_(f); b, _ = h_(g); a, b = (a - d * .10, b) if f == 0 else (a, b + d * .08); k.tube(a, b, .145, "steel", n=9, high=False, cap0=f > 0, cap1=f == 0); k.tube(a, b, .145, "steel", n=27, low=False, wh=.010)


def pelvis(k):
    k.group("becken", mirror=True); O = lambda f, z: [V((x * f, y * f, z)) for x, y in ((1.20, -.46), (1.20, .46), (.56, 1.0), (-.56, 1.0), (-1.20, .46), (-1.20, -.46), (-.56, -1.0), (.56, -1.0))]
    r = [O(.12, -.72), O(.88, -.02), O(1., .04), O(1., .28), O(.92, .345)]; k.loft(r, "black", wh=.022); k.mid = V((0, 0, 0)); F = B.Frame((0, 0, .345), (1, 0, 0), (0, 1, 0), (0, 0, 1)); q = lambda f: [(v.x, v.y) for v in O(f, 0)]; a, b, m, i_ = q(.90), q(.86), q(.83), q(.50)
    for i in range(8):
        j = (i + 1) % 8; k.plate(F, [a[i], a[j], b[j], b[i]], .012, "yellow", low=False, wh=.004); k.panel([F(*m[i]), F(*m[j]), F(*i_[j]), F(*i_[i])], "gun", inset=.010, h=.028, wh=.010, bolts=.020, bolt_in=.050, out=(0, 0, 1), low=False)
        wrap(k, at(r[2], r[3], .05), at(r[2], r[3], .95), (i,), .042, "red", inset=.014, wh=.014); f, w0, w1, h = face(at(r[2], r[3], .05), at(r[2], r[3], .95), i); i % 4 and k.bolts(f, [(w0 - .09, 0), (.09 - w0, 0)], r=.026, h=.060)
        wrap(k, at(r[0], r[1], .34), at(r[0], r[1], .95), (i,), .026, "gun", inset=.03, wh=.014, low=False)
    for s in (1, -1): k.hull([V((s * x, y, z)) for x, h, z0, z1 in ((1.05, .40, -.18, .30), (1.36, .30, -.10, .25)) for y in (-h, h) for z in (z0, z1)], "red", wh=.016); F = B.Frame((s * 1.36, 0, .075), (0, 1, 0), (0, 0, 1), (s, 0, 0)); rost(k, F, -.22, .22, -.12, .12, 3)      # the small grille box before and behind
    C = lambda r, z, n: [V((r * math.cos(2 * math.pi * (i + .5) / n), r * math.sin(2 * math.pi * (i + .5) / n), z)) for i in range(n)]; L = [(.62, .345), (.61, .40), (.40, .44), (.40, .64)]
    k.loft([C(a_, z, 16) for a_, z in L], "black", cap0=False, cap1=False, high=False); k.loft([C(a_, z, 48) for a_, z in L], "black", cap0=False, cap1=False, low=False, wh=.010); k.loft([C(.615, .375, 48), C(.605, .41, 48), C(.56, .418, 48), C(.56, .40, 48)], "steel", cap0=False, cap1=False, low=False, wh=.005)


def build(k): head(k); arm(k); pelvis(k)


main("aggressor-6-assassin-hand", "hand-harvester/wrumpf", build, edge=.024, ao=.28)
