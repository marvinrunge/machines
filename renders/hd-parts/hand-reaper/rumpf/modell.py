"""Reaper 2 and 3 by hand: the body, its gun arm (one side, the other by :flip), the Reaper 2's stub with its mast, the six-cornered pelvis. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
sys.path.insert(0, W + "hand-reaper"); from rteile import vent
from turm_teile import face


# the original's own corners: ridge, shoulder corner, the prow's upper and lower point, keel, the lower side point; the same behind (sx = -1)
R_ = lambda sx: V((sx * .29, 0, 1.68)); S_ = lambda sx, sy: V((sx * .44, sy * 1.12, 1.19)); N_ = lambda sx: V((sx * 1.01, 0, 1.21)); M_ = lambda sx: V((sx * .86, 0, .02)); B_ = lambda sx: V((sx * .64, 0, -.21)); K_ = lambda sy: V((0, sy * .73, .04))


def body(k):
    k.group("rumpf", mirror=True); X = (1, -1); k.hull([p(s) for p in (R_, N_, M_, B_, K_) for s in X] + [S_(a, b) for a in X for b in X], "black", wh=.03); mid = V((0, 0, .75)); k.mid = mid
    r = lambda sx, sy, f: R_(sx).lerp(S_(sx, sy), f); w = lambda sx, sy, u, v: N_(sx) + (S_(sx, sy) - N_(sx)) * u + (M_(sx) - N_(sx)) * v      # w: a point on the wedge, u out to the shoulder, v down the crease
    # one red plate: over the ridge, down the slope to the prow and folded over its brow, creased in the middle; behind it ends in a short nape
    f0, f1, u0, u1 = .50, .64, .56, .70; red = []
    for sy in X:
        red.append([R_(1), R_(-1), r(-1, sy, f0), r(1, sy, f0)])
        for sx, v in ((1, .40), (-1, .17)): red += [[N_(sx), R_(sx), r(sx, sy, f0), w(sx, sy, u0, 0)], [N_(sx), w(sx, sy, u0, 0), w(sx, sy, u0 - .27 * v, v), w(sx, sy, 0, v)]]
    k.skin(red, .065, "red", inset=.012, wh=.018, fold=.7)
    for sy in X:      # its yellow edge, folded the same way; then the dark shoulder with the row of slots, down to the arm
        q = [[r(1, sy, f0), r(-1, sy, f0), r(-1, sy, f1), r(1, sy, f1)]]; d = [[r(1, sy, f1), r(-1, sy, f1), S_(-1, sy), S_(1, sy)]]
        for sx, v in ((1, .40), (-1, .17)):
            q += [[r(sx, sy, f0), w(sx, sy, u0, 0), w(sx, sy, u1, 0), r(sx, sy, f1)], [w(sx, sy, u0, 0), w(sx, sy, u0 - .27 * v, v), w(sx, sy, u1 - .27 * v, v), w(sx, sy, u1, 0)]]; d.append([r(sx, sy, f1), w(sx, sy, u1, 0), S_(sx, sy)])
        k.skin(q, .048, "yellow", inset=.012, wh=.012); k.skin(d, .050, "black", inset=.014, wh=.016)
        c = sum(d[0], V()) / 4; F = B.Frame(c, (1, 0, 0), (0, sy * 1.12, -.49), (0, sy * .4, 1)); F = B.Frame(c, (1, 0, 0), F.v.normalized(), (0, sy * .4, 1))
        for i in range(4): x = -.27 + i * .18; k.plate(F, [(x - .055, -.10), (x + .045, -.10), (x + .065, .10), (x - .035, .10)], .075, "gun", h0=.03, wh=.008); k.plate(F, [(x - .032, -.075), (x + .024, -.075), (x + .040, .075), (x - .016, .075)], .080, "hole", h0=.05, low=False, wh=.003)
        for sx in X:
            n = (w(sx, sy, 1, 0) - N_(sx)).cross(M_(sx) - N_(sx)).normalized(); n = n if n.x * sx > 0 else -n
            for u, v in (((.07, .06), (.46, .06), (.07, .34), (.37, .34)) if sx > 0 else ((.44, .10),)): p = w(sx, sy, u, v); k.tube(p, p + n * .088, .024, "steel", n=6, r2=.020, low=False, wh=.004)
            u_ = (S_(sx, sy) - N_(sx)).normalized(); v_ = n.cross(u_); v_ = v_ if v_.z > 0 else -v_; P = lambda u, v, sx=sx, u_=u_, v_=v_, n=n: B.Frame(w(sx, sy, u, v), u_, v_, n)
            if sx > 0: T.slats(k, P(.25, .485), -.17, .17, -.035, .035, 2, h=.055, mat="steel", frame="gun", w=.028)      # two ribs under the brow, above the eye box
            else:      # behind: a ribbed cooler on each side of the crease, the lamp in the nape
                vent(k, P(.245, .425), -.20, .20, -.17, .17, 5, h=.06, mat="steel", w=.04); k.rect(P(.082, .095), -.055, .055, -.026, .026, .085, "gun", h0=.03, wh=.006, low=False); k.rect(P(.082, .095), -.042, .042, -.015, .015, .092, "lamp", h0=.05, wh=.004, low=False)
                k.panel([w(sx, sy, 0, .63), w(sx, sy, .35, .63), w(sx, sy, .02, .96), w(sx, sy, 0, .96)], "yellow", inset=.018, h=.040, wh=.012)      # and a yellow wedge under them
            # below: a red cheek on the flank that draws in to the neck, dark plates at the keel
            m, l, t = M_(sx), K_(sy), S_(sx, sy); k.panel([m.lerp(l, .10), l, l.lerp(t, .42), m.lerp(t, .42), m.lerp(t, .06)], "red", inset=.022, h=.045, wh=.014, taper=.010, bolts=.022, bolt_in=.055); k.panel([m, B_(sx), l], "gun", inset=.022, h=.030, wh=.012)
        k.panel([K_(sy), B_(1), B_(-1)], "gun", inset=.03, h=.025, wh=.012, low=False)
    k.hull([V((x, y, z)) for x, h in ((.42, .16), (.735, .13)) for y in (-.44, .44) for z in (.34 - h, .34 + h)], "gun", wh=.014); k.mid = V((0, 0, 0))      # the socket the eye box stands in
    k.loft([[V((math.cos(a) * q, math.sin(a) * q, z)) for a in (2 * math.pi * i / 16 for i in range(16))] for q, z in ((.44, -.31), (.48, -.295), (.48, .02))], "black", cap1=False, wh=.012)


def Y(y, P): return [V((x, y, z)) for x, z in P]


ROOT_ = [(.20, .05), (.50, .45), (.60, 1.12), (.40, 1.20), (-.40, 1.20), (-.60, 1.12), (-.50, .45), (-.20, .05)]      # inside the body, just under its flanks


def shoulder(k, end, y1):
    """the body flows out into the arm: a dark block from inside the flanks, sloped plates before and behind with a small vent let in, a yellow edge"""
    r0, r1 = Y(.55, ROOT_), Y(y1, end); k.loft([r0, r1], "black", cap0=False, cap1=False, wh=.022); k.mid = V((0, .9, .65)); f0 = .30
    for q in ((0, 1), (5, 6)): wrap(k, at(r0, r1, f0), at(r0, r1, .80), q, .034, "gun", inset=.010, wh=.014); wrap(k, at(r0, r1, .81), at(r0, r1, .97), q, .046, "yellow", inset=.008, wh=.012)
    for i in (1, 5): F, w0, w1, h = face(at(r0, r1, .46), at(r0, r1, .78), i); vent(k, F, -.15, .15, -.058, .058, 2, h=.055, mat="steel", w=.022)


def arm(k):
    k.group("arm"); shoulder(k, [(.30, .16), (.47, .34), (.47, 1.09), (.40, 1.16), (-.40, 1.16), (-.47, 1.09), (-.47, .34), (-.30, .16)], 1.22)
    # the gun arm: its back carries the roof's slope on and falls to the outside
    cy, cz = 1.575, .64; C = lambda x, g: [V((x, cy + (y - cy) * g, cz + (z - cz) * g)) for y, z in ((1.95, .29), (1.95, .90), (1.80, 1.08), (1.20, 1.20), (1.15, 1.10), (1.15, .27), (1.24, .15), (1.80, .13))]
    R = [C(-.62, .74), C(-.52, .93), C(.46, 1.), C(.55, .94)]; k.loft(R, "black", wh=.028, fold=2.); k.mid = V((0, cy, cz))
    F = B.Frame((-.62, cy, cz), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); hoop(k, F, 0, 0, .13, .18, .035, "steel", n=20, low=False, wh=.008); disc(k, F, 0, 0, .125, .015, "hole", n=20, low=False, wh=.003); [k.rect(F, -.10, .10, z - .014, z + .014, .028, "steel", low=False, wh=.005) for z in (-.066, 0, .066)]
    # the original's yellow sleeve: two broad bands folded round top, outside and bottom, black between them, a dark lip in front
    for f0, f1 in ((.03, .43), (.50, .90)): wrap(k, at(R[1], R[2], f0), at(R[1], R[2], f1), (7, 0, 1, 2), .045, "yellow", inset=.012, wh=.018)
    wrap(k, at(R[1], R[2], .03), at(R[1], R[2], .90), (4, 5, 6), .03, "gun", inset=.02, wh=.014, low=False); wrap(k, at(R[1], R[2], .945), at(R[1], R[2], 1.0), range(8), .035, "steel", inset=0, wh=.010); wrap(k, at(R[0], R[1], .15), at(R[0], R[1], .90), range(8), .03, "gun", inset=.014, wh=.012, low=False)
    F, w0, w1, h = face(at(R[1], R[2], .50), at(R[1], R[2], .90), 0); vent(k, F, -.17, .17, -.10, .10, 4, h=.075, mat="steel", w=.03)
    for f in (.10, .36, .57, .83):
        q = at(R[1], R[2], f)
        for v in (q[0].lerp(q[1], .10), q[0].lerp(q[1], .90)): k.tube(v + V((0, -.01, 0)), v + V((0, .062, 0)), .022, "steel", n=6, r2=.019, low=False, wh=.004)


def stub(k):
    k.group("stumpf"); E_ = [(.20, .34), (.40, .50), (.45, 1.05), (.36, 1.15), (-.36, 1.15), (-.45, 1.05), (-.40, .50), (-.20, .34)]; shoulder(k, E_, 1.14)
    G = [Y(1.14, E_), Y(1.20, [(x * .93, .87 + (z - .87) * .93) for x, z in E_]), Y(1.80, [(x * .10, .89 + (z - .87) * .10) for x, z in E_])]; k.loft(G, "black", cap0=False, wl=.0, wh=.016, fold=1.5); k.mid = V((0, 1.3, .85))
    # the yellow spike in bands, as the original's, its back on the roof's slope; the mast stands in a dark shoe on it
    for f0, f1 in ((.02, .25), (.33, .54), (.62, .82)): wrap(k, at(G[1], G[2], f0), at(G[1], G[2], f1), range(8), .035, "yellow", inset=0, wh=.012)
    k.loft([octo(-.11, .11, .90, 1.10, 1.30 + y, .03) for y in (0, .20)], "gun", wh=.014); k.loft([[V((x * f, 1.395 + y * f, z)) for x, y in ((-.07, -.09), (.07, -.09), (.07, .09), (-.07, .09))] for f, z in ((1, 1.04), (.8, 1.21))], "gun", cap0=False, wh=.012)
    L = [(1.375, 1.12, .075), (1.32, 1.80, .145), (1.50, 2.38, .085), (1.69, 2.93, .014)]; W_ = lambda i, g, th: [V((x * th, L[i][0] + (.02 if i < 2 else 0) + y * L[i][2] * g, L[i][1])) for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))]
    k.loft([W_(i, 1, .034) for i in range(4)], "black", cap0=False, wh=.006); H = [W_(i, 1.18, .042) for i in range(4)]
    for i, n in ((0, 4), (1, 4), (2, 3)):
        for j in range(n): k.loft([at(H[i], H[i + 1], (j + .14) / n), at(H[i], H[i + 1], (j + .80) / n)], "yellow", low=False, wh=.005)


def pelvis(k):
    k.group("becken", mirror=True); H = lambda f, z: [V((x * f, y * f, z)) for x, y in ((.60, -1.0), (1.22, 0), (.60, 1.0), (-.60, 1.0), (-1.22, 0), (-.60, -1.0))]
    R = [H(.10, -.60), H(.93, .10), H(1., .15), H(1., .31), H(.95, .36)]; k.loft(R, "black", wl=.0, wh=.028); k.mid = V((0, 0, .2))
    for i in range(6): wrap(k, at(R[2], R[3], .04), at(R[2], R[3], .96), (i,), .04, "red", inset=.018, wh=.016)      # the red rim, a plate a side
    F = B.Frame((0, 0, .36), (1, 0, 0), (0, 1, 0), (0, 0, 1)); q = lambda f: [(v.x, v.y) for v in H(f, 0)]; a, b, c = q(.90), q(.84), q(.72)
    for i in range(6): j = (i + 1) % 6; k.plate(F, [a[i], a[j], b[j], b[i]], .022, "yellow", low=False, wh=.006)      # a yellow line round the dark deck
    k.loft([H(.80, .34), H(.79, .392)], "gun", cap0=False, wh=.012); k.bolts(F, c, r=.030, h=.055)
    C = lambda r, z, n=16: [V((r * math.cos(2 * math.pi * (i + .5) / n), r * math.sin(2 * math.pi * (i + .5) / n), z)) for i in range(n)]
    k.loft([C(.68, .37), C(.68, .42), C(.62, .44), C(.40, .60), C(.40, .74)], "black", cap0=False, wh=.018); k.loft([C(.66, .41), C(.65, .445), C(.62, .45)], "steel", cap0=False, cap1=False, wh=.010, low=False)      # the turntable, it reaches up into the body's ring
    for i in range(6):      # the cone below: one dark plate a side; ribs on the two sides without a leg
        wrap(k, at(R[0], R[1], .30), at(R[0], R[1], .96), (i,), .03, "gun", inset=.035, wh=.016)
        if i in (2, 5): F, w0, w1, h = face(at(R[0], R[1], .5), at(R[0], R[1], .92), i); vent(k, F, -.26, .26, -h + .05, h - .05, 4, h=.065, mat="steel", w=.03)


def build(k): body(k); arm(k); stub(k); k.n = 162; pelvis(k)      # the pelvis keeps the piece numbers its paint hangs on


main("aggressor-3-assassin-hand", "hand-reaper/rumpf", build, edge=.030, ao=.32)
