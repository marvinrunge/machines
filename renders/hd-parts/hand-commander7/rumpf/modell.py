"""Commander 7: chest (the Marshal's), waist cone, shoulder blocks, reactor, two engines, hoses. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-commander7")
from c7 import *
S_ = [(2.24, .50), (2.24, 1.55), (2.60, 1.95), (3.75, 1.95), (4.15, 1.55), (4.15, .30), (3.85, .0), (2.70, .0)]; C_ = (3.18, 1.0)


def chest(k):
    R0, R1, R2, R3 = (-.76, .86, .74), (-.70, 1.92, -.30), (-.70, 1.30, -.72), (-.70, .60, -1.10); F0, F1, F2, F3, F4 = (.78, .66, -1.10), (.78, 1.30, -.72), (.78, 1.92, -.30), (.96, 1.94, .66), (.96, 1.30, 1.02); Tq, N = (.45, .84, .74), (1.24, .10, .34)
    half = [R0, R1, R2, R3, F0, F1, F2, F3, F4, Tq, N]; n = 11; r0, r1, r2, r3, f0, f1, f2, f3, f4, t, nn = range(n)
    Q = [(nn, f0, f4), (f0, f3, f4), (f0, f1, f3), (f1, f2, f3), (nn, f4, t), (t, f4, r0), (r0, f4, f3), (r0, f3, r1), (r1, f3, f2), (r1, f2, f1, r2), (r2, f1, f0, r3)]
    k.solid(half + [m(p, -1) for p in half], Q + [tuple(i + n for i in reversed(f)) for f in Q] + [(nn, nn + n, f0 + n, f0), (nn, t, t + n, nn + n), (t, r0, r0 + n, t + n), (r3, f0, f0 + n, r3 + n), (r0, r1, r2, r3, r3 + n, r2 + n, r1 + n, r0 + n)], "black", wh=.04)
    mid = V((.1, 0, 0)); k.mid = mid; G = B.Frame((.990, 0, -.72), (0, 1, 0), (.12, 0, 1), (1, 0, 0))
    for s in (1, -1):
        q = lambda L: [(s * a, b) for a, b in L]; FA = plane(m(N, s), m(F0, s), m(F4, s), (1, 0, 0)); FB = plane(m(F0, s), m(F3, s), m(F4, s), (1, 0, 0)); fa = lambda L: [FA(s * a, b) for a, b in L]; fb = lambda L: [FB(s * a, b) for a, b in L]; J = lambda z: (.66 + .3019 * (z + 1.1), z)
        k.skin([fa([(.17, .27), (.26, -.04), (.46, -.42), J(-.42), J(.39), (.45, .40)]), fb([J(-.42), (1.14, -.44), (1.50, -.12), (1.84, .34), (1.84, .39), J(.39)])], .050, "yellow", inset=.012, out=(1, 0, 0), wh=.018)
        k.skin([fa([(.20, .34), (.45, .43), J(.42), J(.98)]), fb([J(.42), (1.70, .43), (1.82, .66), J(.98)])], .085, "red", inset=.012, out=(1, 0, 0), wh=.022)
        grate(k, up(FA, .030), s * .650, .0, .355, .60, n=14, bars=3); k.bolts(FA, q([(.50, -.34), (1.02, .30), (1.12, .52)]), r=.022, h=.085); k.bolts(FB, q([(1.60, .24), (1.68, .60)]), r=.022, h=.10)
        k.skin([[m(p, s) for p in (Tq, F4, R0)], [m(p, s) for p in (R0, F4, F3)]], .035, "gun", inset=.022, wh=.020); k.panel([m(p, s) for p in (N, F4, Tq)], "red", inset=.03, h=.04, wh=.015)
        # the lower flank in red with a vent, as the drawing has it beside the mouth
        k.skin([[V(F0 if s > 0 else m(F0, -1)).lerp(m(F3, s), .10), m(F1, s), m(F3, s)], [m(F1, s), m(F2, s), m(F3, s)]], .045, "red", inset=.045, wh=.020)
        f = k.panel([m(p, s) for p in (F1, F2, R1, R2)], "red", inset=.05, h=.05, wh=.022)
        if f: T.slats(k, up(f, .045), -.40, .22, -.20, .20, 5, h=.05, mat="steel", low=False)
        k.mid = mid; T.slats(k, G, *sorted((s * .36, s * .70)), -.21, .20, 4, h=.075, mat="lamp", low=False); k.plate(G, q([(.73, -.24), (.79, -.24), (.88, .24), (.73, .24)]), .10, "red", wh=.016)
    box = lambda x, w0, w1, w2: [(x + .055, w0, -.43), (x, w1, -.95), (x - .015, w2, -1.07), (x - .015, -w2, -1.07), (x, -w1, -.95), (x + .055, -w0, -.43)]
    k.loft([box(.62, .98, .92, .74), box(.937, .96, .88, .70)], "gun", cap0=False, wh=.03)
    for b0, b1, w in ((.22, .28, .86), (-.29, -.23, .74)): k.rect(G, -w, w, b0, b1, .08, "gun", wh=.018, low=False)
    # auto3: a small closed collar in the middle of the mouth
    x, y, z = BRUST; A = B.Frame(BRUST, (0, 1, 0), (0, 0, 1), (1, 0, 0)); col(k, A, .335, -.28, 0, wh=.018); lid(k, A, .335)
    C = B.Frame((1.20, 0, .34), (0, 1, 0), V((-.77, 0, .38)).normalized(), (1, 0, 1)); k.plate(C, [(-.13, -.03), (.13, -.03), (.24, .37), (-.24, .37)], .060, "red", wh=.014); k.plate(C, [(-.085, .015), (.085, .015), (.175, .325), (-.175, .325)], .064, "lamp", h0=.03, wh=.006, low=False)
    for i in range(3): w = .11 + i * .024; k.rect(C, -w, w, .078 + i * .085, .108 + i * .085, .085, "gun", h0=.03, wh=.008, low=False)
    # the waist: a cone down to the ring it turns on, red shields on its front and back
    g = lambda z, xf, xb, w, c: [V(p) for p in ((xf, -w + c, z), (xf, w - c, z), (xf - c, w, z), (xb + c, w, z), (xb, w - c, z), (xb, -w + c, z), (xb + c, -w, z), (xf - c, -w, z))]
    a, b = g(-1.82, 1.06, -1.06, 1.06, .44), g(-1.02, .84, -.72, 1.02, .32); k.loft([a, b], "black", cap0=False, cap1=False, wh=.03); k.mid = V((0, 0, -1.4))
    for i in (1, 7, 3, 5): wrap(k, at(a, b, .20), at(a, b, .90), (i,), .05, "red", inset=.035, wh=.022)
    f, w0, w1, h = face(a, b, 0); k.plate(f, [(-.26, -.22), (.26, -.22), (.42, .30), (-.42, .30)], .055, "red", wh=.02); k.rect(f, -.17, .17, -.02, .10, .075, "gun", wh=.012, low=False)
    for i in (2, 6): f, *_ = face(a, b, i); T.slats(k, f, -.36, .36, -.22, .24, 4, h=.06, mat="steel", low=False)


def shoulder(k, s):
    R = lambda x, f: [V((x, s * (C_[0] + (y - C_[0]) * f), C_[1] + (z - C_[1]) * f)) for y, z in S_]; r = [R(-1.25, .86), R(-1.02, 1), R(.92, 1), R(1.12, .91)]; mid = k.mid = V((0, s * C_[0], C_[1]))
    k.loft(r, "black", wh=.030); lo, hi = at(r[1], r[2], .02), at(r[1], r[2], .985)
    wrap(k, lo, hi, (0, 1, 2), .055, "red", inset=.016, wh=.022); wrap(k, lo, hi, (3,), .055, "red", inset=.016, wh=.022); wrap(k, lo, hi, (5, 6, 7), .035, "gun", inset=.02, wh=.018, low=False)
    # front: one great calm plate, its lower edge stepped, stripes below it
    F = B.Frame((1.12, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); q = lambda L: [(s * a, b) for a, b in L]
    k.plate(F, q([(2.40, .62), (2.40, 1.48), (2.70, 1.80), (3.66, 1.80), (3.99, 1.47), (3.99, .42), (3.02, .42), (2.86, .62)]), .060, "red", wh=.026); k.bolts(F, q([(2.50, .72), (2.76, 1.70), (3.60, 1.70), (3.89, .52)]), r=.028, h=.085)
    k.plate(F, q([(2.80, .14), (3.78, .14), (3.96, .33), (3.00, .33), (2.84, .53), (2.38, .53)]), .050, "stripe", wh=.014)
    # outside: a deep window with the yellow cap of the shoulder's shaft, striped posts
    O = B.Frame((-.05, s * 4.15, .92), (1, 0, 0), (0, 0, 1), (0, s, 0))
    for a, b in ((-.94, -.60), (.60, .94)): k.rect(O, a, b, -.58, .60, .060, "stripe", wh=.014, low=False)
    for b0, b1 in ((.44, .60), (-.58, -.42)): k.rect(O, -.58, .58, b0, b1, .060, "red", wh=.014, low=False)
    k.rect(O, -.57, .57, -.41, .43, .012, "hole", low=False, wh=.003); k.tube(O(0, 0, -.02), O(0, 0, .055), .33, "gun", n=10, cap0=False, wh=.016); k.tube(O(0, 0, 0), O(0, 0, .085), .22, "yellow", n=16, low=False, wh=.016); k.bolts(O, [(.275 * math.cos(i * math.pi / 3), .275 * math.sin(i * math.pi / 3)) for i in range(6)], r=.022, h=.07)
    # back: a red plate with a vent
    Bk = B.Frame((-1.25, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.plate(Bk, q([(2.46, .60), (2.46, 1.44), (2.74, 1.70), (3.62, 1.70), (3.90, 1.42), (3.90, .46), (3.70, .26), (2.80, .26)]), .055, "red", wh=.024); T.slats(k, up(Bk, .050), *sorted((s * 2.80, s * 3.56)), .60, 1.32, 5, h=.075, mat="steel", low=False, frame="gun", w=.06)
    # auto1 / auto2: the closed collar on the roof
    x, y, z = SCH; A = B.Frame((x, s * y, z), (1, 0, 0), (0, 1, 0), (0, 0, 1)); col(k, A, .50, -.14, 0, wh=.022); lid(k, A, .50); U = B.Frame((0, s * y, 2.0), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.bolts(U, [(a, b) for a in (-.88, .76) for b in (-.46, .46)], r=.026, h=.03)
    # the shaft to the chest, the turned rings under the block that carry the arm
    k.tube((-.05, s * 1.55, .58), (-.05, s * 2.36, .92), .50, "gun", n=10, cap0=False, cap1=False, wh=.02); k.hull([(x, s * y, z) for x in (-1.05, .40) for y, z in ((1.0, .0), (1.0, .76), (1.80, .86), (1.90, -.24))], "black", wh=.02); k.mid = mid
    Hb = B.Frame((-1.05, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.plate(Hb, q([(1.24, .06), (1.24, .66), (1.72, .74), (1.76, -.08)]), .035, "yellow", wh=.016, low=False)
    for t in (.38, .66): a, b = V((-.05, s * 1.55, .58)), V((-.05, s * 2.36, .92)); k.tube(a.lerp(b, t), a.lerp(b, t + .10), .530, "steel", n=30, low=False, wh=.012)
    for z0, z1, r0, r1 in ((.04, -.14, .64, .60), (-.12, -.32, .46, .40)): k.tube((-.05, s * 3.30, z0), (-.05, s * 3.30, z1), r0, "gun", n=10, r2=r1, cap0=False, wh=.02)


def back(k):
    """the reactor and the two engines, one light in each mouth, one in each tail"""
    R = lambda x, y, z0, z1, c: [(x, -y, z0 + c), (x, -y + c, z0), (x, y - c, z0), (x, y, z0 + c), (x, y, z1 - c), (x, y - c, z1), (x, -y + c, z1), (x, -y, z1 - c)]
    k.mid = V((-.9, 0, .1)); k.loft([R(-1.62, .74, -.86, .92, .18), R(-1.15, .94, -.98, 1.02, .20), R(-.66, .94, -.98, 1.02, .20)], "gun", cap1=False, wh=.035)
    F = B.Frame((-1.62, 0, .08), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); deep(k, F, -.42, .42, -.48, .56, 5, h=.075, w=.070, bars=False, field="lamp", mat="steel", frame="red")
    for s in (1, -1):
        A, d = V((-1.08, s * 1.48, 2.30)), V((-.90, s * .10, -.42)).normalized(); u = V((0, 1, 0)); u = (u - d * u.dot(d)).normalized(); w = d.cross(u); n = 10
        C = lambda t, r: [A + d * t + (u * math.cos(2 * math.pi * (i + .5) / n) + w * math.sin(2 * math.pi * (i + .5) / n)) * r for i in range(n)]
        k.mid = A + d * 1.1; torus(k, [C(.0, .60), C(.42, .66), C(.46, .58), C(1.55, .56), C(1.62, .52), C(2.25, .46), C(2.25, .40), C(2.08, .37), C(.30, .44), C(.0, .49)], "gun", hide=(7,), wh=.014)
        wrap(k, C(.52, .58), C(1.50, .56), range(n), .045, "red", inset=0, wh=.018, low=False)
        # fire on the ground of mouth and tail, a cone in the mouth
        k.loft([C(.34, .46), C(.28, .46)], "lamp", cap0=False, hide=range(n), wh=.004)
        k.loft([C(2.06, .39), C(2.11, .39)], "lamp", cap0=False, hide=range(n), wh=.004)
        k.mid = A + d * .4; k.loft([C(.30, .20), C(.06, .12), C(-.06, .02)], "steel", cap0=False, wh=.012)
        E = A + d * 1.05; k.hull([(E.x + a, s * (1.30 + b), c) for a, c in ((-.55, 1.45), (.45, 1.75), (.45, .60), (-.40, .60)) for b in (-.42, .22)], "black", wh=.022); Sd = B.Frame((E.x, s * 1.52, 1.12), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.plate(Sd, [(-.36, -.46), (.38, -.46), (.38, .52), (-.44, .30)], .035, "red", wh=.016, low=False); T.slats(k, up(Sd, .030), -.24, .26, -.34, .14, 4, h=.05, mat="steel", low=False)
        k.mid = V((-.3, 0, .5)); hose(k, [(-.62, s * 1.56, .92), (-.50, s * 1.78, 3.90), (3.15, s * 2.72, 1.75), (.78, s * 1.86, .02)], .135, .185, 26, "gun", n=8, steps=11)


def build(k): k.stripe = ((1, 1, 1), .26); k.group("body", mirror=True); chest(k); [shoulder(k, s) for s in (1, -1)]; back(k)


main("administrator-7-commander-hand", FAMILY + "rumpf", build, edge=.046, ao=.42, ext=.10, dist=.22)
