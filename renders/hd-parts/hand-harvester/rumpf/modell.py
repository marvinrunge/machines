"""The Harvester by hand, after renders/concepts/endgame/harvester/harvester-a.png: a broad low wedge (rings of eight corners) under few big plates, a raised spine with the low ring of the top weapon, raised armour scales on the brow, one shoulder box with its
yellow panes and hose (the other by :flip), the eight-cornered pelvis. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
from turm_teile import face
sys.path.insert(0, W + "hand-reaper"); from rteile import vent
sys.path.insert(0, W + "hand-thresher"); from tteile import rimmed
sys.path.insert(0, W + "hand-harvester"); from hteile import hose, rost


def RG(F, S, T, Q): return [V(p) for p in (F, S, T, Q)] + [V((x, -y, z)) for x, y, z in (Q, T, S, F)]


# rings of eight corners from below to the roof, each corner with its own height: a wedge, low in front, reaching far back over the pelvis
# sides: 0 front right, 1 right, 2 back right, 3 back, 4 back left, 5 left, 6 front left, 7 front
ZR = lambda x: 2.42 - .085 * (x - .3)      # the roof
R = [RG((.85, .50, -.20), (.35, 1.02, -.20), (-.85, 1.00, -.06), (-1.25, .55, .08)), RG((1.22, .80, .32), (.75, 1.72, .40), (-1.60, 1.62, .74), (-2.62, 1.02, 1.02)), RG((1.30, 1.05, 1.02), (.85, 2.10, 1.12), (-2.05, 2.12, 1.34), (-3.25, 1.42, 1.56)),
     RG((1.12, 1.12, 1.58), (.62, 2.16, 1.86), (-2.05, 2.18, 2.06), (-3.20, 1.46, 2.16)), RG((.30, 1.00, ZR(.30)), (.08, 1.55, ZR(.08)), (-1.85, 1.62, ZR(-1.85)), (-2.72, 1.18, ZR(-2.72)))]
MID = V((-.8, 0, 1.2))


def P(j, u, v):
    i = min(int(v), len(R) - 2); f = v - i; a, b = R[i][j].lerp(R[i + 1][j], f), R[i][(j + 1) % 8].lerp(R[i + 1][(j + 1) % 8], f); return a.lerp(b, u)


def sheet(j, u0, u1, v0, v1):
    """the hull's side j between u0 and u1, from ring v0 to v1, in quads that end at the rings"""
    v = [v0] + [i for i in range(1, 4) if v0 < i < v1] + [v1]; return [[P(j, u0, a), P(j, u1, a), P(j, u1, b), P(j, u0, b)] for a, b in zip(v, v[1:])]


def fr(j, u, v):
    """frame on the hull: a along the side, b up"""
    i = min(int(v), len(R) - 2); a, b = (P(j, 1, v) - P(j, 0, v)).normalized(), (P(j, u, i + 1 - 1e-4) - P(j, u, i)).normalized(); n = a.cross(b).normalized(); return B.Frame(P(j, u, v), a, b, n if n.dot(P(j, u, v) - MID) > 0 else -n)


def hull(k):
    k.group("rumpf", mirror=True); k.loft(R, "black", wh=.035); k.mid = MID; X = (1, -1); roof = lambda x, y: V((x, y, ZR(x)))
    for j, q in ((0, 0), (6, 1)):      # the front corners: one big folded plate from the chin to the shoulder, a yellow edge along the dark channel beside the brow
        m = (lambda a, b: (a, b)) if not q else (lambda a, b: (1 - b, 1 - a)); s = -1 if q else 1; one = lambda u: m(u, u)[0]
        k.skin(sheet(j, *m(.23, .97), .90, 2.94), .075, "red", inset=.012, wh=.024, fold=1.2); k.skin(sheet(j, *m(.085, .20), 1.0, 2.94), .075, "yellow", inset=.008, wh=.014)
        F = fr(j, one(.46), 2.42)      # two windows one over the other, as on the picture
        for z in (.125, -.155): vent(k, F, -.16, .16, z - .095, z + .095, 2, h=.105, mat="gun", w=.04)
        F = fr(j, one(.50), 1.45); k.rect(F, -.26, .26, -.12, .12, .104, "gun", h0=.03, cut=.05, low=False, wh=.012); k.rect(F, -.20, .20, -.07, .07, .112, "hole", h0=.05, cut=.03, low=False, wh=.004)
        for u, v in ((.32, 1.14), (.88, 1.14), (.32, 1.90), (.32, 2.84), (.86, 2.84)): k.bolts(fr(j, one(u), v), [(0, 0)], r=.040, h=.108)
        k.skin(sheet(j, *m(.08, .95), 3.08, 3.94), .055, "gun", inset=.012, wh=.016); F = fr(j, one(.50), 3.44)      # above it the dark shoulder with its row of slots
        for i in range(4):
            x = -.29 + i * .19; g = s * .06; k.plate(F, [(x - .055, -.20), (x + .045, -.20), (x + .045 + g, .20), (x - .055 + g, .20)], .076, "steel", h0=.03, wh=.008, low=False); k.plate(F, [(x - .036, -.172), (x + .026, -.172), (x + .026 + g, .172), (x - .036 + g, .172)], .082, "hole", h0=.05, low=False, wh=.003)
        k.skin(sheet(j, *m(.10, .92), .10, .80), .040, "gun", inset=.02, wh=.016, low=False)
    for j, s in ((1, 1), (5, -1)):      # the flanks; u from the front to the back on both sides
        m = (lambda a, b: (a, b)) if s > 0 else (lambda a, b: (1 - b, 1 - a)); one = lambda u: m(u, u)[0]
        def over(u0, u1):      # from the shoulder up and round the roof's edge to the raised spine
            q = sheet(j, *m(u0, u1), 3.07, 4); a, b = P(j, m(u0, u1)[0], 4), P(j, m(u0, u1)[1], 4); return q + [[a, b, roof(b.x, s * .86), roof(a.x, s * .86)]]
        k.skin(over(.03, .25), .055, "gun", inset=.012, wh=.016); k.skin(over(.28, .97), .075, "red", inset=.014, wh=.024, fold=1.4)
        F = fr(j, one(.14), 3.5); vent(k, F, -.15, .15, -.24, .24, 4, h=.082, mat="steel", w=.035)
        for u, v in ((.33, 3.18), (.92, 3.18), (.92, 3.86), (.33, 3.86)): k.bolts(fr(j, one(u), v), [(0, 0)], r=.040, h=.108)
        k.skin(sheet(j, *m(.05, .60), 2.06, 2.94), .045, "gun", inset=.012, wh=.016, low=False); k.skin(sheet(j, *m(.63, .97), 1.06, 2.94), .070, "red", inset=.012, wh=.022, fold=1.2); vent(k, fr(j, one(.80), 2.5), -.28, .28, -.15, .15, 3, h=.10, mat="gun", w=.045)
        for u, v in ((.67, 1.16), (.93, 1.16), (.67, 2.84), (.93, 2.84)): k.bolts(fr(j, one(u), v), [(0, 0)], r=.038, h=.104)
        k.skin(sheet(j, *m(.05, .60), 1.06, 1.94), .045, "gun", inset=.02, wh=.016, low=False); k.skin(sheet(j, .06, .94, .12, .92), .04, "gun", inset=.02, wh=.016, low=False)
    for j in (2, 4):      # back corners
        k.skin(sheet(j, .04, .96, 1.06, 2.94), .070, "red", inset=.014, wh=.022, fold=1.2); k.skin(sheet(j, .05, .95, 3.07, 3.94), .055, "gun", inset=.012, wh=.016)
        for u, v in ((.14, 1.16), (.86, 1.16), (.14, 2.84), (.86, 2.84)): k.bolts(fr(j, u, v), [(0, 0)], r=.038, h=.102)
        vent(k, fr(j, .5, 2.42), -.26, .26, -.13, .13, 3, h=.10, mat="gun", w=.045); k.skin(sheet(j, .10, .90, .12, .92), .04, "gun", inset=.02, wh=.016, low=False)
    # the back: a ribbed cooler, a yellow bar over it, a big red plate folded over the roof's edge
    k.skin(sheet(3, .05, .95, 1.06, 2.14), .050, "gun", inset=.012, wh=.018)
    for v in (1.16, 1.36, 1.56, 1.76): k.loft([[p + d for p in (P(3, .13, v), P(3, .87, v), P(3, .87, v + .12), P(3, .13, v + .12))] for d in (V((0, 0, 0)), V((-.13, 0, -.03)))], "steel", cap0=False, wh=.018)
    k.skin(sheet(3, .05, .95, 2.20, 2.40), .075, "yellow", inset=.010, wh=.014); a, b = P(3, .04, 4), P(3, .96, 4); k.skin(sheet(3, .04, .96, 2.47, 4) + [[a, b, roof(-2.06, b.y * .80), roof(-2.06, a.y * .80)]], .075, "red", inset=.014, wh=.022, fold=1.4); k.skin(sheet(3, .10, .90, .10, .92), .04, "gun", inset=.02, wh=.016, low=False)
    for u, v in ((.11, 2.62), (.89, 2.62), (.11, 3.80), (.89, 3.80)): k.bolts(fr(3, u, v), [(0, 0)], r=.040, h=.108)
    # the raised spine: a flat second storey of armour from the brow to the back; it carries the low ring of the top weapon
    zt = lambda x: 3.03 - .05 * x; o8 = lambda x0, x1, y, c, z: [V((x, w, z(x))) for x, w in ((x0, -y + c), (x0, y - c), (x0 - c, y), (x1 + c, y), (x1, y - c), (x1, -y + c), (x1 + c, -y), (x0 - c, -y))]
    r = [o8(1.00, -2.02, .92, .30, lambda x: min(ZR(x) - .05, 2.42 - .85 * (x - .3)) - .06), o8(.76, -1.84, .80, .28, lambda x: zt(x) - .06), o8(.71, -1.80, .76, .26, zt)]; r[0] = [V((p.x, math.copysign(.80 + .22 * (zt(p.x) - .06 - p.z), p.y), p.z)) if i in (2, 3, 6, 7) else p for i, p in enumerate(r[0])]; k.loft(r, "black", cap0=False, wh=.030); k.mid = V((-.7, 0, 2.3))
    t = r[2]; c = lambda p, f: V((-.545, 0, zt(-.545))).lerp(p, f); k.panel([c(p, .985) for p in t], "red", inset=.012, h=.060, wh=.024, out=(0, 0, 1))
    F = B.Frame((-1.30, 0, zt(-1.30)), (0, 1, 0), (-1, 0, .05), (0, 0, 1)); vent(k, F, -.34, .34, -.16, .20, 4, h=.090, mat="gun", w=.05); k.bolts(F, [(s_ * .50, z) for s_ in X for z in (-.12, .34)], r=.036, h=.090); a, b, c_, d = r[0][0], r[0][1], r[1][1], r[1][0]; k.panel([a.lerp(d, .42), b.lerp(c_, .42), c_.lerp(b, .02), d.lerp(a, .02)], "red", inset=.03, h=.055, wh=.020, out=(1, 0, .4))
    for i in range(8):
        i1 = (i + 1) % 8; L = (r[0][i1] - r[0][i]).length
        if L > 1.4 and abs(r[0][i].y) > .8 and abs(r[0][i1].y) > .8:      # its long sides: slits in a dark field
            q = lambda f, g: r[0][i].lerp(r[0][i1], f).lerp(r[1][i].lerp(r[1][i1], f), g); G = B.Frame(q(.5, .55), (r[0][i1] - r[0][i]).normalized(), (q(.5, 1) - q(.5, 0)).normalized(), (0, r[0][i].y, .3)); h2 = (q(.5, 1) - q(.5, 0)).length / 2
            k.rect(G, -L / 2 + .10, L / 2 - .10, -h2 * .70, h2 * .74, .035, "gun", wh=.014, low=False)
            for x in (-.75, -.45, -.15, .15, .45, .75): k.rect(G, x - .10, x + .10, -h2 * .48, h2 * .52, .048, "steel", h0=.02, wh=.008, low=False); k.rect(G, x - .075, x + .075, -h2 * .36, h2 * .40, .054, "hole", h0=.03, wh=.003, low=False)
    # the ring of the top weapon: a low cone, a collar, the closed seat at the height the rig asks for
    C = lambda r_, z, n: [V((r_ * math.cos(2 * math.pi * i / n), r_ * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
    k.loft([C(.74, 2.95, 16), C(.72, 3.24, 16), C(.56, 3.38, 16)], "gun", cap0=False, high=False); k.loft([C(.74, 2.95, 48), C(.74, 3.16, 48), C(.70, 3.20, 48), C(.70, 3.26, 48), C(.56, 3.38, 48)], "gun", cap0=False, low=False, wh=.014)
    k.loft([C(.52, 3.34, 14), C(.52, 3.63, 14), C(.46, 3.70, 14)], "steel", cap0=False, high=False); k.loft([C(.52, 3.34, 42), C(.52, 3.44, 42), C(.49, 3.47, 42), C(.49, 3.53, 42), C(.52, 3.56, 42), C(.52, 3.63, 42), C(.46, 3.695, 42)], "steel", cap0=False, low=False, wh=.010)
    F = B.Frame((0, 0, 3.62), (1, 0, 0), (0, 1, 0), (0, 0, 1)); disc(k, F, 0, 0, .36, .088, "gun", n=30, low=False, wh=.006); k.bolts(F, [(.27 * math.cos(t_), .27 * math.sin(t_)) for t_ in (.8, 2.37, 3.94, 5.5)], r=.026, h=.104)
    k.mid = MID
    # the brow: two raised scales, the upper over the lower one
    def scale(rows, **kw): return rimmed(k, [[P(7, u, v) + (P(7, .5, v) - V((-.6, 0, .5))).normalized() * (d - (0 if 0 < i < len(U) - 1 else .05)) for i, u in enumerate(U)] for v, d, U in rows], (1, 0, .5), back=False, **kw)
    f = scale([(2.16, .09, (.86, .72, .28, .14)), (2.55, .15, (.95, .76, .24, .05)), (3.00, .10, (.92, .74, .26, .08))], rim=.085, h=.040, th=.13, wh=.018)
    g = scale([(2.80, .25, (.92, .75, .25, .08)), (3.16, .26, (.98, .77, .23, .02)), (3.74, .15, (.86, .73, .27, .14))], rim=.100, h=.048, th=.15, wh=.020)
    for F, L in ((f, ((.4, .35), (.4, 2.65), (.35, 1.5))), (g, ((.35, .35), (.35, 2.65), (1.55, .4), (1.55, 2.6)))):
        for r, c in L: k.bolts(F(r, c), [(0, 0)], r=.042, h=.040)
    # the dark seat of the eye box
    k.loft([[V((x, y, z)) for y, z in ((-h, z0 + .1), (-h, z1 - .1), (-h + .1, z1), (h - .1, z1), (h, z1 - .1), (h, z0 + .1), (h - .1, z0), (-h + .1, z0))] for x, h, z0, z1 in ((1.10, .84, .38, 1.14), (1.38, .84, .38, 1.14), (1.44, .79, .43, 1.09))], "gun", cap0=False, wh=.018)
    k.bolts(B.Frame((1.44, 0, .76), (0, 1, 0), (0, 0, 1), (1, 0, 0)), [(s * .745, z) for s in X for z in (-.2, .2)], r=.022, h=.022)
    # the neck: a round collar, four dark lugs on it
    c = lambda r, z, n: [V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
    k.loft([c(.93, -.50, 16), c(.93, -.10, 16)], "black", cap1=False, high=False); k.loft([c(.89, -.505, 48), c(.93, -.48, 48), c(.93, -.36, 48), c(.90, -.33, 48), c(.90, -.27, 48), c(.93, -.24, 48), c(.93, -.10, 48)], "steel", cap1=False, low=False, wh=.010)
    for t in range(4):
        a = math.radians(45 + 90 * t); u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); k.loft([[u * (r + e) + w * (y * f) + V((0, 0, z)) for r, y in ((.70, -.24), (1.02, -.24), (1.02, .24), (.70, .24))] for z, e, f in ((-.30, 0, .8), (-.20, .06, 1), (-.06, .10, 1))], "gun", cap1=False, wh=.018)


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
    q = P(1, .84, 3.50); n = fr(1, .84, 3.50).n; p = [(-.90, 2.72, 2.08), (-.75, 3.25, 3.85), (-2.55, 1.95, 4.05), q - n * .10]; h_ = hose(k, p, .212, .250, 24, "gun", m=16)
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
