"""The Harvester by hand, after renders/concepts/endgame/harvester/harvester-a.png: a deep faceted hull (rings of eight corners) under few big plates, raised armour scales on the brow, one shoulder box with its
yellow panes and hose (the other by :flip), the eight-cornered pelvis. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
from turm_teile import face
sys.path.insert(0, W + "hand-reaper"); from rteile import vent
sys.path.insert(0, W + "hand-thresher"); from tteile import rimmed
sys.path.insert(0, W + "hand-harvester"); from hteile import hose, rost


def RG(z, xf, yf, xs, ys, xt, xb, yb): return [V((x, y, z)) for x, y in ((xf, yf), (xs, ys), (-xt, ys), (-xb, yb), (-xb, -yb), (-xt, -ys), (xs, -ys), (xf, -yf))]


# sides: 0 front right, 1 right, 2 back right, 3 back, 4 back left, 5 left, 6 front left, 7 front
R = [RG(.10, .92, .50, .42, 1.05, .66, 1.05, .50), RG(.52, 1.25, .76, .66, 1.48, .98, 1.62, .84), RG(1.30, 1.36, 1.02, .78, 1.90, 1.32, 2.30, 1.18), RG(2.25, 1.24, 1.14, .70, 2.06, 1.36, 2.40, 1.32), RG(2.98, .90, 1.18, .44, 1.98, 1.18, 2.10, 1.28), RG(3.62, .36, 1.02, .04, 1.50, .86, 1.34, 1.02)]
MID = V((-.3, 0, 1.7))


def P(j, u, v):
    i = min(int(v), len(R) - 2); f = v - i; a, b = R[i][j].lerp(R[i + 1][j], f), R[i][(j + 1) % 8].lerp(R[i + 1][(j + 1) % 8], f); return a.lerp(b, u)


def sheet(j, u0, u1, v0, v1):
    """the hull's side j between u0 and u1, from ring v0 to v1, in quads that end at the rings"""
    v = [v0] + [i for i in range(1, 5) if v0 < i < v1] + [v1]; return [[P(j, u0, a), P(j, u1, a), P(j, u1, b), P(j, u0, b)] for a, b in zip(v, v[1:])]


def fr(j, u, v):
    """frame on the hull: a along the side, b up"""
    i = min(int(v), len(R) - 2); a, b = (P(j, 1, v) - P(j, 0, v)).normalized(), (P(j, u, i + 1 - 1e-4) - P(j, u, i)).normalized(); n = a.cross(b).normalized(); return B.Frame(P(j, u, v), a, b, n if n.dot(P(j, u, v) - MID) > 0 else -n)


def hull(k):
    k.group("rumpf", mirror=True); k.loft(R, "black", wh=.035); k.mid = MID; X = (1, -1)
    for j, q in ((0, 0), (6, 1)):      # the front corners: one big folded plate from the chin to the shoulder, a yellow edge along the dark channel beside the brow
        m = (lambda a, b: (a, b)) if not q else (lambda a, b: (1 - b, 1 - a)); s = -1 if q else 1; c = m(.60, .60)[0]
        k.skin(sheet(j, *m(.23, .97), .80, 3.92), .075, "red", inset=.012, wh=.024, fold=1.2); k.skin(sheet(j, *m(.085, .20), .95, 3.92), .075, "yellow", inset=.008, wh=.014)
        F = fr(j, c, 2.62)      # two windows one over the other, as on the picture
        for z in (.17, -.20): vent(k, F, -.17, .17, z - .11, z + .11, 2, h=.105, mat="gun", w=.045)
        F = fr(j, c, 1.45); k.rect(F, -.30, .30, -.13, .13, .104, "gun", h0=.03, cut=.05, low=False, wh=.012); k.rect(F, -.24, .24, -.08, .08, .112, "hole", h0=.05, cut=.03, low=False, wh=.004)
        for u, v in ((.32, 1.12), (.88, 1.12), (.32, 1.92), (.88, 1.92), (.32, 3.75), (.86, 3.75)): k.bolts(fr(j, m(u, u)[0], v), [(0, 0)], r=.040, h=.108)
        k.skin(sheet(j, *m(.10, .94), 4.08, 4.90), .050, "gun", inset=.012, wh=.016); F = fr(j, m(.52, .52)[0], 4.46)      # above it the dark shoulder with its row of slots
        for i in range(4):
            x = -.27 + i * .18; g = s * .05; k.plate(F, [(x - .055, -.17), (x + .045, -.17), (x + .045 + g, .17), (x - .055 + g, .17)], .072, "steel", h0=.03, wh=.008, low=False); k.plate(F, [(x - .036, -.145), (x + .026, -.145), (x + .026 + g, .145), (x - .036 + g, .145)], .078, "hole", h0=.05, low=False, wh=.003)
        k.skin(sheet(j, *m(.10, .92), .10, .70), .040, "gun", inset=.02, wh=.016, low=False)
    for j in (1, 5):      # flanks: dark, slots above the shoulder boxes; a red cheek over them
        k.skin(sheet(j, .04, .96, 3.06, 3.94), .045, "gun", inset=.012, wh=.016); vent(k, fr(j, .5, 3.5), -.52, .52, -.16, .16, 3, h=.07, mat="steel", w=.05)
        k.skin(sheet(j, .06, .94, 4.08, 4.92), .060, "red", inset=.012, wh=.018); k.skin(sheet(j, .06, .94, .25, 1.6), .04, "gun", inset=.02, wh=.016, low=False)
    for j in (2, 4):      # back corners
        k.skin(sheet(j, .05, .95, .85, 2.55), .070, "red", inset=.014, wh=.022, fold=1.2); k.skin(sheet(j, .05, .95, 2.66, 3.94), .070, "red", inset=.014, wh=.022, fold=1.2); k.skin(sheet(j, .08, .92, 4.06, 4.92), .050, "gun", inset=.012, wh=.016)
        for u, v in ((.16, 1.15), (.84, 1.15), (.16, 2.36), (.84, 2.36), (.16, 2.82), (.84, 2.82), (.16, 3.78), (.84, 3.78)): k.bolts(fr(j, u, v), [(0, 0)], r=.038, h=.102)
        k.skin(sheet(j, .10, .90, .12, .72), .04, "gun", inset=.02, wh=.016, low=False)
    # the back: a ribbed cooler below, a yellow bar, a big red plate over the hump
    k.skin(sheet(3, .06, .94, .85, 2.16), .050, "gun", inset=.012, wh=.018)
    for v in (.98, 1.20, 1.42, 1.64, 1.86): k.loft([[p + d for p in (P(3, .16, v), P(3, .84, v), P(3, .84, v + .13), P(3, .16, v + .13))] for d in (V((0, 0, 0)), V((-.13, 0, -.02)))], "steel", cap0=False, wh=.018)
    k.skin(sheet(3, .06, .94, 2.22, 2.40), .075, "yellow", inset=.010, wh=.014); k.skin(sheet(3, .05, .95, 2.46, 3.94), .075, "red", inset=.014, wh=.022, fold=1.2); k.skin(sheet(3, .10, .90, .10, .74), .04, "gun", inset=.02, wh=.016, low=False)
    for u, v in ((.12, 2.62), (.88, 2.62), (.12, 3.80), (.88, 3.80)): k.bolts(fr(3, u, v), [(0, 0)], r=.040, h=.108)
    # the crown: one red plate from the brow over the top to the back; the closed seat of a top weapon in it
    k.skin([sheet(7, .06, .94, 4.10, 5)[0], [P(7, .06, 5), P(7, .94, 5), P(3, .06, 5), P(3, .94, 5)], sheet(3, .06, .94, 4.08, 5)[0]], .070, "red", inset=.010, wh=.022, fold=1.4)
    F = B.Frame((0, 0, 3.62), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for lo, n in ((True, 12), (False, 36)): hoop(k, F, 0, 0, .20, .29, .115, "steel", n=n, low=lo, high=not lo, wh=.012); disc(k, F, 0, 0, .21, .088, "gun", n=n, low=lo, high=not lo, wh=.006)
    k.bolts(F, [(.12 * math.cos(t), .12 * math.sin(t)) for t in (.8, 2.37, 3.94, 5.5)], r=.026, h=.108)
    # the brow: two raised scales, the upper over the lower one
    def scale(rows, **kw): return rimmed(k, [[P(7, u, v) + (P(7, .5, v) - V((-.6, 0, 1.6))).normalized() * (d - (0 if 0 < i < len(U) - 1 else .05)) for i, u in enumerate(U)] for v, d, U in rows], (1, 0, .5), back=False, **kw)
    f = scale([(2.02, .10, (.86, .72, .28, .14)), (2.50, .15, (.95, .76, .24, .05)), (3.02, .10, (.92, .74, .26, .08))], rim=.085, h=.040, th=.13, wh=.018)
    g = scale([(2.86, .27, (.92, .75, .25, .08)), (3.44, .27, (.98, .77, .23, .02)), (4.16, .13, (.84, .72, .28, .16))], rim=.100, h=.048, th=.15, wh=.020)
    for F, L in ((f, ((.4, .35), (.4, 2.65), (.35, 1.5))), (g, ((.35, .35), (.35, 2.65), (1.55, .4), (1.55, 2.6)))):
        for r, c in L: k.bolts(F(r, c), [(0, 0)], r=.042, h=.040)
    # the dark seat of the eye box
    k.loft([[V((x, y, z)) for y, z in ((-h, z0 + .1), (-h, z1 - .1), (-h + .1, z1), (h - .1, z1), (h, z1 - .1), (h, z0 + .1), (h - .1, z0), (-h + .1, z0))] for x, h, z0, z1 in ((1.10, .84, .38, 1.14), (1.38, .84, .38, 1.14), (1.44, .79, .43, 1.09))], "gun", cap0=False, wh=.018)
    k.bolts(B.Frame((1.44, 0, .76), (0, 1, 0), (0, 0, 1), (1, 0, 0)), [(s * .745, z) for s in X for z in (-.2, .2)], r=.022, h=.022)
    # the neck: a round collar, four dark lugs on it
    c = lambda r, z, n: [V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
    k.loft([c(.93, -.50, 16), c(.93, .20, 16)], "black", cap1=False, high=False); k.loft([c(.89, -.505, 48), c(.93, -.48, 48), c(.93, -.36, 48), c(.90, -.33, 48), c(.90, -.27, 48), c(.93, -.24, 48), c(.93, .20, 48)], "steel", cap1=False, low=False, wh=.010)
    for t in range(4):
        a = math.radians(45 + 90 * t); u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); k.loft([[u * (r + e) + w * (y * f) + V((0, 0, z)) for r, y in ((.70, -.24), (1.02, -.24), (1.02, .24), (.70, .24))] for z, e, f in ((-.30, 0, .8), (-.12, .06, 1), (.16, .10, 1))], "gun", cap1=False, wh=.018)


# ---- the shoulder box: cross-section round the gun's axis (y, z), its roof reaching further forward
CY, CZ = 2.63, 1.246; Q8 = [(.97, -.44), (.97, .40), (.62, .98), (-.55, 1.12), (-.90, .84), (-.90, -.56), (-.62, -.88), (.56, -.88)]


def O8(x, g=0., f=1., lean=.20): return [V((x + lean * z, CY + y * (f + g / .95), CZ + z * (f + g / .95))) for y, z in Q8]


def arm(k):
    k.group("arm"); A = [O8(-1.38, f=.61), O8(-1.02, f=.95), O8(.40)]; k.loft(A, "black", cap1=False, wh=.034); k.mid = V((-.3, CY, CZ))
    for q in ((1, 2), (7, 0)): wrap(k, at(A[1], A[2], .015), at(A[1], A[2], .955), q, .070, "red", inset=.012, wh=.024)      # one plate over the roof, one round the outside
    for q in ((3, 4), (5, 6)): wrap(k, at(A[1], A[2], .015), at(A[1], A[2], .955), q, .030, "gun", inset=.02, wh=.018, low=False)
    wrap(k, at(A[0], A[1], .10), at(A[0], A[1], .92), range(8), .050, "red", inset=.02, wh=.016)
    F, w0, w1, h = face(at(A[1], A[2], .20), at(A[1], A[2], .80), 1); F = B.Frame(F.o, F.v, F.u, F.n)      # two long slots over the edge of the roof
    for b in (-.10, .16): k.rect(F, -.42, .22, b - .075, b + .075, .092, "gun", h0=.05, cut=.03, wh=.012, low=False); k.rect(F, -.37, .17, b - .038, b + .038, .097, "hole", h0=.06, cut=.02, low=False, wh=.004); k.rect(F, -.33, .13, b - .022, b + .022, .103, "lamp", h0=.08, cut=.012, low=False, wh=.003)
    F, w0, w1, h = face(at(A[1], A[2], .20), at(A[1], A[2], .80), 0); vent(k, B.Frame(F.o, F.v, F.u, F.n), -.36, .20, -.20, .16, 4, h=.098, mat="steel", w=.05)
    for r in (at(A[1], A[2], .08), at(A[1], A[2], .88)):
        for i, j, f in ((0, 1, .10), (0, 1, .90), (1, 2, .88), (2, 3, .10), (2, 3, .90), (7, 0, .5)): p = r[i].lerp(r[j], f); d = (r[j] - r[i]).cross(V((1, 0, 0))).normalized(); d = d if d.dot(p - V((p.x, CY, CZ))) > 0 else -d; k.tube(p, p + d * .108, .044, "steel", n=6, r2=.039, low=False, wh=.006)
    c = A[0]; o = sum(c, V()) / 8; F = B.Frame(o, (0, 1, 0), (.20, 0, 1), (-1, 0, .2)); q = [((p - o).y, (p - o).z) for p in c]; k.plate(F, [(a * .86, b * .86) for a, b in q], .030, "red", wh=.014, low=False); k.plate(F, [(a * .70, b * .70) for a, b in q], .060, "gun", wh=.014); rost(k, B.Frame(o + F.n * .058, F.u, F.v, F.n), -.27, .27, -.30, .26, 5, h=.040)
    # the thick steel rim, the yellow panes sunk into it with dark bars between them, the closed dark seat of the gun
    S = [O8(x, g) for x, g in ((.34, 0), (.37, .10), (.74, .10), (.81, .035), (.81, -.050), (.67, -.080))]; k.loft(S, "steel", cap0=False, cap1=False, high=False); k.loft(S, "steel", cap0=False, cap1=False, low=False, wh=.014)
    p0, p1 = O8(.69, -.135), O8(.98, -.340, lean=.10); k.loft([O8(.66, -.040), p0, p1, O8(.98, -.40, lean=.1), O8(.80, -.42, lean=.1)], "yellow", cap0=False, wh=.012)
    for i in (0, 2, 4, 6):      # bars over the panes
        a0, a1 = p0[i].lerp(p0[i + 1], .5), p1[i].lerp(p1[i + 1], .5); w = (p0[i + 1] - p0[i]).normalized() * .055; n = w.cross(a1 - a0).normalized(); n = n if n.x > 0 else -n
        k.loft([[a0 - w - n * .02, a0 + w - n * .02, a1 + w - n * .02, a1 - w - n * .02], [a0 - w * .8 + n * .045, a0 + w * .8 + n * .045, a1 + w * .8 + n * .045, a1 - w * .8 + n * .045]], "gun", cap0=False, wh=.012)
    F = B.Frame((.80, CY, CZ), (0, 1, 0), (0, 0, 1), (1, 0, 0)); disc(k, F, 0, 0, .40, .05, "gun", n=24, low=False, wh=.01); hoop(k, F, 0, 0, .26, .36, .09, "steel", n=24, low=False, wh=.012)
    # the dark arm it sits on, out of the hull
    k.loft([[V((-.22 + x * f, y, 1.32 + z * f)) for x, z in ((.62, -.50), (.62, .48), (.42, .70), (-.55, .70), (-.80, .48), (-.80, -.50), (-.58, -.72), (.42, -.72))] for y, f in ((1.35, .92), (1.90, 1.))], "gun", cap0=False, cap1=False, wh=.024)
    # the hose from its back up and over into the hull
    q = P(2, .45, 4.40); n = fr(2, .45, 4.40).n; p = [(-.90, 2.66, 2.08), (-1.95, 3.15, 3.35), q + n * 1.30 + V((-.10, .25, .45)), q - n * .10]; h_ = hose(k, p, .212, .250, 24, "gun")
    for f, g, r in ((0., .06, .330), (.94, 1., .330)):
        a, d = h_(f); b, _ = h_(g); a, b = (a - d * .18, b) if f == 0 else (a, b + d * .10); k.tube(a, b, r, "steel", n=10, high=False, cap0=f > 0, cap1=f == 0); k.tube(a, b, r, "steel", n=30, low=False, wh=.020)


def pelvis(k):
    k.group("becken", mirror=True); H = lambda f, z: [V((x * f, y * f, z)) for x, y in ((2.06, -.88), (2.06, .88), (1.00, 1.76), (-1.00, 1.76), (-2.06, .88), (-2.06, -.88), (-1.00, -1.76), (1.00, -1.76))]
    r = [H(.16, -1.06), H(.90, -.10), H(1., .0), H(1., .50), H(.94, .585)]; k.loft(r, "black", wh=.034); k.mid = V((0, 0, .1))
    F = B.Frame((0, 0, .585), (1, 0, 0), (0, 1, 0), (0, 0, 1)); q = lambda f: [(v.x, v.y) for v in H(f, 0)]; a, b, m, i_ = q(.92), q(.885), q(.86), q(.54)
    for i in range(8):
        j = (i + 1) % 8; k.plate(F, [a[i], a[j], b[j], b[i]], .016, "yellow", low=False, wh=.005); k.panel([F(*m[i]), F(*m[j]), F(*i_[j]), F(*i_[i])], "gun", inset=.014, h=.040, wh=.016, bolts=.032, bolt_in=.080, out=(0, 0, 1), low=False)
        wrap(k, at(r[2], r[3], .05), at(r[2], r[3], .95), (i,), .070, "red", inset=.020, wh=.022); wrap(k, at(r[0], r[1], .30), at(r[0], r[1], .95), (i,), .035, "gun", inset=.05, wh=.020, low=False)
        f, w0, w1, h = face(at(r[2], r[3], .05), at(r[2], r[3], .95), i); k.bolts(f, [(s * (w0 - .11), t * .14) for s in (1, -1) for t in (1, -1)], r=.036, h=.100)
        if i % 2: k.rect(f, -.25, .25, -.17, .17, .135, "gun", h0=.03, cut=.06, wh=.014); k.rect(f, -.17, .17, -.10, .10, .140, "hole", h0=.08, cut=.03, low=False, wh=.004)
    C = lambda r, z, n: [V((r * math.cos(2 * math.pi * (i + .5) / n), r * math.sin(2 * math.pi * (i + .5) / n), z)) for i in range(n)]
    k.loft([C(1.16, .585, 18), C(1.14, .66, 18), C(.80, .72, 18), C(.80, .90, 18)], "black", cap0=False, cap1=False, high=False); k.loft([C(1.16, .585, 54), C(1.16, .65, 54), C(1.09, .68, 54), C(.83, .72, 54), C(.80, .74, 54), C(.80, .90, 54)], "black", cap0=False, cap1=False, low=False, wh=.014)
    k.loft([C(1.15, .63, 54), C(1.135, .67, 54), C(1.09, .688, 54), C(1.09, .66, 54)], "steel", cap0=False, cap1=False, low=False, wh=.006)


def build(k): hull(k); arm(k); pelvis(k)


main("aggressor-5-assassin-hand", "hand-harvester/rumpf", build, edge=.036, ao=.38)
