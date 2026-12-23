"""The Thresher by hand, after renders/concepts/endgame/thresher/thresher-b.png, heavier (user 2026-12-22: "Ruhig noch etwas fetter"): the Reaper's body as the core, wrapped in two bulging red shells with
steel rims; one shoulder with its hose (the other by :flip); the six-cornered pelvis. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
sys.path.insert(0, W + "hand-thresher"); from tteile import rimmed, hose

# the core: the Reaper's own corners (hand-reaper/rumpf), bigger: ridge, shoulder corner, prow above and below, keel, side
R_ = lambda sx: V((sx * .62, 0, 2.10)); S_ = lambda sx, sy: V((sx * .70, sy * 1.42, 1.38)); N_ = lambda sx: V((1.20 if sx > 0 else -1.45, 0, 1.42)); M_ = lambda sx: V((sx * 1.04, 0, .0)); B_ = lambda sx: V((sx * .80, 0, -.32)); K_ = lambda sy: V((0, sy * 1.10, .02))
X0, Z0, RX, RZ = -.20, 1.02, 1.70, 1.28      # the full egg the shells lie on
s_ = lambda y: (1 - (abs(y) / 2.25) ** 2.6) ** (1 / 2.6)


def P(a, y): t = math.radians(a); c, s = math.cos(t), math.sin(t); r = s_(y) / ((abs(c) / RX) ** 2.35 + (abs(s) / RZ) ** 2.35) ** (1 / 2.35); return V((X0 + r * c, y, Z0 + r * s))


# angle round the machine (0 in front, 90 above, 180 behind), inner and outer edge
SHELL = [(207, .60, 1.22), (192, .42, 1.46), (168, .34, 1.52), (146, .33, 1.62), (125, .33, 1.76), (103, .33, 1.80), (82, .33, 1.79), (64, .32, 1.74), (50, .36, 1.68), (36, .41, 1.40), (18, .42, 1.37), (1, .46, 1.38), (-12, .66, 1.26)]
FLAP = [(-7, .78, 1.36), (-24, .77, 1.40), (-41, .77, 1.32), (-55, .88, 1.14)]


def core(k):
    k.group("rumpf", mirror=True); X = (1, -1); k.hull([p(s) for p in (R_, N_, M_, B_, K_) for s in X] + [S_(a, b) for a in X for b in X], "black", wh=.035); mid = V((0, 0, .85)); k.mid = mid
    r = lambda sx, sy, f: R_(sx).lerp(S_(sx, sy), f); w = lambda sx, sy, u, v: N_(sx) + (S_(sx, sy) - N_(sx)) * u + (M_(sx) - N_(sx)) * v; f0, u0 = .56, .50; red = []
    for sy in X:      # the red core plate over ridge and brow, seen in the gap
        red.append([R_(1), R_(-1), r(-1, sy, f0), r(1, sy, f0)]); red += [[N_(-1), R_(-1), r(-1, sy, f0), w(-1, sy, u0, 0)], [N_(1), R_(1), r(1, sy, f0), w(1, sy, u0, 0)], [N_(1), w(1, sy, u0, 0), w(1, sy, u0, .24), w(1, sy, 0, .24)]]
    k.skin(red, .060, "red", inset=.012, wh=.020, fold=.7)
    # dark machinery: slats under the brow in front, plates on the flanks, the ribbed spine behind
    for sy in X:
        n = (w(1, sy, 1, 0) - N_(1)).cross(M_(1) - N_(1)).normalized(); n = n if n.x > 0 else -n; u_ = (S_(1, sy) - N_(1)).normalized(); v_ = n.cross(u_); F = B.Frame(w(1, sy, .20, .37), u_, v_ if v_.z > 0 else -v_, n); T.slats(k, F, -.20, .20, -.075, .075, 3, h=.04, mat="steel", field="lamp", low=False)
        for sx in X: k.panel([M_(sx).lerp(K_(sy), .10), K_(sy), K_(sy).lerp(S_(sx, sy), .55), M_(sx).lerp(S_(sx, sy), .55)], "gun", inset=.03, h=.035, wh=.016, low=False, bolts=.026, bolt_in=.07)
    for i in range(5): z = .34 + i * .27; x = -1.04 - .29 * z; k.loft([[V((x + a, y, z + b)) for a, b in ((.16, -.08), (-.13, -.065), (-.16, .065), (.14, .08))] for y in (-.50, .50)], "gun", wh=.022)
    k.hull([V((x, y, z)) for x, h, z0, z1 in ((.62, .74, .04, .86), (1.03, .60, .16, .72)) for y in (-h, h) for z in (z0, z1)], "gun", wh=.022)      # what the eye box stands in
    k.mid = V((0, 0, 0)); c = lambda r, z, n: [V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
    k.loft([c(.80, -.42, 16), c(.80, .05, 16)], "black", cap1=False, high=False); k.loft([c(.765, -.425, 48), c(.80, -.405, 48), c(.80, -.33, 48), c(.80, .05, 48)], "black", cap1=False, low=False, wh=.010)
    ctr = V((X0, 0, .95))
    for s in X:
        l = s > 0; o = lambda p: p - ctr
        # a dark carrier under each shell, so that it does not hang in the air
        k.hull([V((x, s * y, z)) for x, y, z in ((1.02, .55, 1.10), (.55, .46, 2.10), (-.90, .46, 2.10), (-1.50, .60, 1.10), (.92, 1.20, 1.06), (-1.20, 1.30, 1.02), (-.80, 1.42, 1.80), (.40, 1.42, 1.82))], "black", wh=.03, low=l)
        f = rimmed(k, [[P(a, s * y) for y in (y0, y0 + (y1 - y0) * .52, y1)] for a, y0, y1 in SHELL], o, rim=.130, h=.058, th=.17, soft=True, back=False, wh=.022, low=l)
        for r_, c_ in ((.5, .35), (.55, 1.65), (3, .15), (3, 1.85), (6, .15), (6, 1.85), (8.35, .22), (8.2, 1.75), (10.2, .2), (10.2, 1.8), (11.6, .4), (11.6, 1.6)): F = f(r_, c_); disc(k, F, 0, 0, .070, .010, "steel", n=12, r1=.066, low=False, wh=.004); k.bolts(F, [(0, 0)], r=.048, h=.040)
        g = rimmed(k, [[P(a, s * y) - (P(a, s * y) - ctr).normalized() * (.14 if a > -10 else .03) for y in (y0, y1)] for a, y0, y1 in FLAP], o, rim=.095, h=.045, th=.13, soft=True, back=False, wh=.018, low=l)
        for r_, c_ in ((1.1, .18), (1.1, .82), (2.4, .5)): k.bolts(g(r_, c_), [(0, 0)], r=.038, h=.036)


# ---- the shoulder: cross-section round the gun's axis (y, z)
CY, CZ = 2.20, .82


def O8(x, g=0., f=1., hy=.74, hz=.84, c=.28):
    a, b, c = hy * f + g, hz * f + g, c * f + g * .6; return [V((x, CY + y, CZ + z)) for y, z in ((a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b))]


def arm(k):
    k.group("arm"); R = [O8(-1.06, f=.70), O8(-.80, f=.97), O8(.36)]; k.loft(R, "black", cap1=False, wh=.030); k.mid = V((-.2, CY, CZ))
    for q in ((1, 2, 3), (7, 0), (4, 5, 6)): wrap(k, at(R[1], R[2], .02), at(R[1], R[2], .93), q, .022, "red", inset=.012, wh=.020, low=False)      # one folded plate over the top, one round the outside, one inside
    wrap(k, at(R[0], R[1], .12), at(R[0], R[1], .92), range(8), .024, "red", inset=.02, wh=.014, low=False)
    c = R[0]; F = B.Frame((-1.06, CY, CZ), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.plate(F, [((p.y - CY) * .88, (p.z - CZ) * .88) for p in c], .026, "red", wh=.014, low=False); k.plate(F, [((p.y - CY) * .50, (p.z - CZ) * .50) for p in c], .046, "gun", wh=.010, low=False); T.slats(k, B.Frame((-1.10, CY, CZ - .05), (0, 1, 0), (0, 0, 1), (-1, 0, 0)), -.20, .20, -.26, .20, 5, h=.040, mat="steel", low=False)
    for x in (-.66, .20):
        q = at(R[1], R[2], (x + .80) / 1.16)
        for i, j, f in ((1, 2, .5), (2, 3, .86), (0, 1, .16), (0, 1, .84), (0, 7, .5)): p = q[i].lerp(q[j], f); e = V((0, p.y - CY, (p.z - CZ) * .8)).normalized(); k.tube(p + e * .0, p + e * .046, .050, "steel", n=6, r2=.044, low=False, wh=.006)
    # the broad steel rim, the yellow sleeve in it, dark inside
    k.loft([O8(.30), O8(.33, .085), O8(.66, .085), O8(.72, .025), O8(.72, -.055), O8(.57, -.115)], "steel", cap0=False, cap1=False, high=False)
    k.loft([O8(.29), O8(.32, .085), O8(.66, .085), O8(.72, .025), O8(.72, -.055), O8(.57, -.115)], "steel", cap0=False, cap1=False, low=False, wh=.012)
    k.loft([O8(.55, -.100), O8(.98, -.120), O8(1.01, -.150), O8(1.01, -.215), O8(.84, -.225)], "yellow", cap0=False, cap1=False, wh=.016); k.loft([O8(.80, -.215), O8(.86, -.215)], "black", cap0=False, wh=.004)
    # the dark arm it sits on, out of the core
    k.loft([[V((x * f, y, .80 + z * f)) for x, z in ((.44, -.40), (.44, .34), (.30, .50), (-.52, .50), (-.68, .34), (-.68, -.40), (-.52, -.54), (.30, -.54))] for y, f in ((.75, .95), (1.62, 1.))], "gun", cap0=False, cap1=False, wh=.020)
    # the hose from its back over into the shell
    q = P(127, 1.22); p = [(-.86, 2.34, 1.44), (-1.76, 2.74, 2.08), (-1.80, 1.66, 2.50), (q.x + .02, q.y, q.z - .10)]; h = hose(k, p, .195, .250, 10, "gun", n=9)
    for f, g, r in ((0., .06, .31), (.93, 1., .31)):
        a, d = h(f); b, _ = h(g); a, b = (a - d * .16, b) if f == 0 else (a, b + d * .06); k.tube(a, b, r, "steel", n=10, high=False, cap0=f > 0, cap1=f == 0); k.tube(a, b, r, "steel", n=30, low=False, wh=.018)


def pelvis(k):
    k.group("becken", mirror=True); H = lambda f, z: [V((x * f, y * f, z)) for x, y in ((.92, -1.58), (1.92, 0), (.92, 1.58), (-.92, 1.58), (-1.92, 0), (-.92, -1.58))]
    r = [H(.14, -.98), H(.93, .02), H(1., .09), H(1., .37), H(.95, .45)]; k.loft(r, "black", wh=.034); k.mid = V((0, 0, .1))
    F = B.Frame((0, 0, .45), (1, 0, 0), (0, 1, 0), (0, 0, 1)); q = lambda f: [(v.x, v.y) for v in H(f, 0)]; a, b, m, i_ = q(.92), q(.88), q(.85), q(.56)
    for i in range(6):      # the dark deck in six plates, bolts in their corners, a yellow line round it
        j = (i + 1) % 6; k.plate(F, [a[i], a[j], b[j], b[i]], .016, "yellow", low=False, wh=.005); k.panel([F(*m[i]), F(*m[j]), F(*i_[j]), F(*i_[i])], "gun", inset=.014, h=.040, wh=.016, bolts=.032, bolt_in=.080, out=(0, 0, 1))
        wrap(k, at(r[2], r[3], .06), at(r[2], r[3], .94), (i,), .035, "gun", inset=.03, wh=.014, low=False); wrap(k, at(r[0], r[1], .28), at(r[0], r[1], .95), (i,), .035, "gun", inset=.05, wh=.020, low=False)
    C = lambda r, z, n: [V((r * math.cos(2 * math.pi * (i + .5) / n), r * math.sin(2 * math.pi * (i + .5) / n), z)) for i in range(n)]
    k.loft([C(1.04, .45, 18), C(1.02, .53, 18), C(.70, .60, 18), C(.70, .80, 18)], "black", cap0=False, cap1=False, high=False); k.loft([C(1.04, .45, 54), C(1.04, .52, 54), C(.98, .548, 54), C(.73, .60, 54), C(.70, .62, 54), C(.70, .80, 54)], "black", cap0=False, cap1=False, low=False, wh=.014)
    k.loft([C(1.03, .50, 54), C(1.015, .54, 54), C(.98, .556, 54), C(.98, .53, 54)], "steel", cap0=False, cap1=False, low=False, wh=.006)


def build(k): core(k); arm(k); pelvis(k)


main("aggressor-4-assassin-hand", "hand-thresher/rumpf", build, edge=.034, ao=.36)
