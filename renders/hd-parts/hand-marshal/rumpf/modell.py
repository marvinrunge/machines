"""Marshal by hand after its approved drawing: the broad chest, the shoulder hoods over the guns, the pack with its hoses, the helmet with its crown. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-marshal")
from mkit import *
# the hood over a gun, from the neck outwards: (y, z, front edge); what is between them stays clear for every weapon
O = [(1.62, .86, .50), (1.94, 1.30, .60), (3.02, 1.30, .60), (3.66, .86, .48), (3.90, .05, .28), (3.74, -.66, -.10)]
I = [(1.84, .80, .50), (2.02, 1.11, .60), (2.96, 1.11, .60), (3.50, .76, .48), (3.72, .04, .28), (3.57, -.64, -.10)]; XB = -1.30


def body(k):
    k.group("body", mirror=True)
    R0, R1, R2, R3 = (-.76, .86, .74), (-.70, 1.92, -.30), (-.70, 1.30, -.72), (-.70, .34, -1.10); F0, F1, F2, F3, F4 = (.78, .66, -1.10), (.78, 1.30, -.72), (.78, 1.92, -.30), (.96, 1.94, .66), (.96, 1.30, 1.02); Tq, N = (.45, .84, .74), (1.24, .10, .34)
    half = [R0, R1, R2, R3, F0, F1, F2, F3, F4, Tq, N]; n = 11; r0, r1, r2, r3, f0, f1, f2, f3, f4, t, nn = range(n)
    Q = [(nn, f0, f4), (f0, f3, f4), (f0, f1, f3), (f1, f2, f3), (nn, f4, t), (t, f4, r0), (r0, f4, f3), (r0, f3, r1), (r1, f3, f2), (r1, f2, f1, r2), (r2, f1, f0, r3)]
    k.solid(half + [m(p, -1) for p in half], Q + [tuple(i + n for i in reversed(f)) for f in Q] + [(nn, nn + n, f0 + n, f0), (nn, t, t + n, nn + n), (t, r0, r0 + n, t + n), (r3, f0, f0 + n, r3 + n), (r0, r1, r2, r3, r3 + n, r2 + n, r1 + n, r0 + n)], "black", wl=.03, wh=.04)
    mid = V((.1, 0, 0)); k.mid = mid; G = B.Frame((.990, 0, -.72), (0, 1, 0), (.12, 0, 1), (1, 0, 0))
    for s in (1, -1):
        q = lambda L: [(s * a, b) for a, b in L]; FA = plane(m(N, s), m(F0, s), m(F4, s), (1, 0, 0)); FB = plane(m(F0, s), m(F3, s), m(F4, s), (1, 0, 0)); fa = lambda L: [FA(s * a, b) for a, b in L]; fb = lambda L: [FB(s * a, b) for a, b in L]; J = lambda z: (.66 + .3019 * (z + 1.1), z)
        # the broad yellow cheek round the grille, the red brow above it that runs up to the shoulder
        k.skin([fa([(.17, .27), (.26, -.04), (.46, -.42), J(-.42), J(.39), (.45, .40)]), fb([J(-.42), (1.14, -.44), (1.50, -.12), (1.84, .34), (1.84, .39), J(.39)])], .050, "yellow", inset=.012, out=(1, 0, 0), wh=.018)
        k.skin([fa([(.20, .34), (.45, .43), J(.42), J(.98)]), fb([J(.42), (1.70, .43), (1.82, .66), J(.98)])], .085, "red", inset=.012, out=(1, 0, 0), wh=.022)
        grate(k, up(FA, .030), s * .650, .0, .355, .60); k.bolts(FA, q([(.50, -.34), (1.02, .30), (1.12, .52)]), r=.022, h=.085); k.bolts(FB, q([(1.60, .24), (1.68, .60)]), r=.022, h=.10)
        # the slope beside the neck; the shoulder's top runs under the hood
        k.skin([[m(p, s) for p in (Tq, F4, R0)], [m(p, s) for p in (R0, F4, F3)]], .035, "gun", inset=.022, wh=.020); k.panel([m(p, s) for p in (N, F4, Tq)], "red", inset=.03, h=.04, wh=.015)
        k.skin([[V(F0 if s > 0 else m(F0, -1)).lerp(m(F3, s), .10), m(F1, s), m(F3, s)], [m(F1, s), m(F2, s), m(F3, s)]], .045, "red", inset=.045, wh=.020); hood(k, s); k.mid = mid
        # the shoulder between chest and hood, so that nothing is open beside the neck
        k.hull([(x, s * y, z) for x in (-1.20, .34) for y, z in ((1.22, .0), (1.22, .70), (1.86, .83), (1.86, -.24))], "black", wh=.02); k.mid = mid
        # the socket a weapon hangs on
        k.tube((.13, s * 1.78, -.09), (.13, s * 2.04, -.09), .33, "gun", n=14, cap0=False, wh=.016); k.tube((.13, s * 2.00, -.09), (.13, s * 2.46, -.09), .19, "steel", n=12, cap0=False, wh=.014)
        S_ = B.Frame((.13, s * 2.04, -.09), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.bolts(S_, [(.26 * math.cos(i * math.pi / 3), .26 * math.sin(i * math.pi / 3)) for i in range(6)], r=.024, h=.03)
        # the mouth's grilles between red posts
        T.slats(k, G, *sorted((s * .20, s * .60)), -.21, .20, 5, h=.075, mat="lamp", low=False); k.plate(G, q([(.63, -.24), (.70, -.24), (.80, .24), (.63, .24)]), .10, "red", wh=.016)
    # the jaw
    box = lambda x, w0, w1, w2: [(x + .055, w0, -.43), (x, w1, -.93), (x - .015, w2, -1.03), (x - .015, -w2, -1.03), (x, -w1, -.93), (x + .055, -w0, -.43)]
    k.loft([box(.62, .90, .84, .66), box(.937, .88, .80, .62)], "gun", cap0=False, wl=.02, wh=.03); k.rect(G, -.11, .11, -.27, .25, .11, "red", wh=.02)
    for b0, b1, w in ((.22, .28, .78), (-.29, -.23, .64)): k.rect(G, -w, w, b0, b1, .08, "gun", wh=.018, low=False)
    # the field of light in the collar, sunk in a red frame
    C = B.Frame((1.20, 0, .34), (0, 1, 0), V((-.77, 0, .38)).normalized(), (1, 0, 1)); k.plate(C, [(-.13, -.03), (.13, -.03), (.24, .37), (-.24, .37)], .060, "red", wh=.014); k.plate(C, [(-.085, .015), (.085, .015), (.175, .325), (-.175, .325)], .064, "lamp", h0=.03, wh=.006, low=False)
    for i in range(3): w = .11 + i * .024; k.rect(C, -w, w, .078 + i * .085, .108 + i * .085, .085, "gun", h0=.03, wh=.008, low=False)
    pack(k)


def hood(k, s):
    P = lambda L, j, x: V((L[j][2] if x is None else x, s * L[j][0], L[j][1])); k.mid = V((-.3, s * 2.7, .2))
    k.loft([[P(O, j, XB), P(O, j, None), P(I, j, None), P(I, j, XB)] for j in range(6)], "black", wh=.026, cap0=False)
    def G(j, t, x):      # a point of the outside: on segment j, share t along it; x measured back from the front edge, None at the back
        p = P(O, j, None).lerp(P(O, j + 1, None), t); return V((XB + .03 if x is None else p.x + x, p.y, p.z))
    e, b = -.030, None
    # inner plate from the neck to the pipes, outer plate from the pipes over the edge, one calm side down to the rim, stripes along its front
    k.skin([[G(0, .10, b), G(0, .10, e), G(0, 1, e), G(0, 1, b)], [G(0, 1, b), G(0, 1, e), G(1, .30, e), G(1, .30, b)]], .060, "red", inset=.012, wh=.022)
    k.skin([[G(1, .56, b), G(1, .56, e), G(1, 1, e), G(1, 1, -.34), G(1, 1, b)], [G(1, 1, b), G(1, 1, -.34), G(2, 1, -.34), G(2, 1, b)]], .060, "red", inset=.012, wh=.022)
    k.skin([[G(3, 0, b), G(3, 0, -.34), G(3, 1, -.34), G(3, 1, b)], [G(3, 1, b), G(3, 1, -.34), G(4, .94, -.34), G(4, .94, b)]], .055, "red", inset=.016, wh=.022, fold=0)
    k.skin([[G(j, 0, -.32), G(j, 0, e), G(j, f, e), G(j, f, -.32)] for j, f in ((2, 1), (3, 1), (4, .94))], .065, "stripe", inset=.008, wh=.012, fold=0)
    # two pipes sunk between the plates, held by clamps
    for t in (.375, .485): y = G(1, t, 0).y; k.tube((XB + .10, y, 1.315), (.53, y, 1.315), .048, "steel", n=6, wh=.010)
    U = B.Frame((0, 0, 1.30), (1, 0, 0), (0, 1, 0), (0, 0, 1)); ya, yb = sorted((G(1, .32, 0).y, G(1, .54, 0).y))
    for x in (-1.0, .40): k.rect(U, x, x + .10, ya, yb, .075, "gun", wh=.012, low=False)
    # the closed collar a weapon stands on: the pipes run into it from both sides
    x, y, z = TOP; k.tube((x, s * y, 1.28), (x, s * y, z), .43, "gun", n=8, cap0=False, wh=.022); A = B.Frame((x, s * y, z), (1, 0, 0), (0, 1, 0), (0, 0, 1)); ring8 = lambda r: [(r * math.cos((i + .5) * math.pi / 4), r * math.sin((i + .5) * math.pi / 4)) for i in range(8)]
    k.plate(A, ring8(.36), .022, "steel", h0=-.01, wh=.010, low=False); k.plate(A, ring8(.29), .034, "red", h0=-.01, wh=.012, low=False); k.bolts(A, ring8(.325)[::2], r=.018, h=.030); [k.rect(A, -.16, .16, b, b + .05, .044, "gun", wh=.008, low=False) for b in (-.11, -.025, .06)]
    # the vent in the slope, bolts
    def on(j, out): a, c = G(j, .5, 0), G(j, 0 if j else 1, 0); return B.Frame((-.42, a.y, a.z), (1, 0, 0), V((0, c.y - a.y, c.z - a.z)).normalized(), out)
    Sl = on(2, (0, s, 1)); deep(k, up(Sl, .058), -.36, .36, -.19, .19, 6, h=.050, w=.045, upright=True, low=False); k.bolts(Sl, [(-.78, .28), (-.78, -.28), (.50, .28)], r=.026, h=.085)
    k.bolts(on(3, (0, s, 0)), [(-.78, .33), (.42, .33)], r=.026, h=.080); k.bolts(on(4, (0, s, 0)), [(-.78, -.24), (.02, -.24)], r=.026, h=.080); k.bolts(on(0, (0, -s, 1)), [(-.78, .16), (.90, .16), (.05, .16)], r=.026, h=.085)
    # four lamps in the front edge over the gun
    F = B.Frame((.60, s * 2.48, 1.205), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(F, -.36, .36, -.075, .075, .035, "gun", wh=.010)
    for i in range(4): k.rect(F, -.29 + i * .16, -.19 + i * .16, -.038, .038, .050, "lamp", h0=0, cut=.018, wh=.006, low=False)
    # the wall behind the gun
    W_ = [(1.60, -.50), (1.60, .84), (1.98, 1.20), (2.99, 1.20), (3.58, .81), (3.81, .045), (3.655, -.65)]; k.loft([[V((x, s * y, z)) for y, z in W_] for x in (-1.36, -1.16)], "black", wh=.026)
    Fi = B.Frame((-1.16, s * 2.68, .10), (0, 1, 0), (0, 0, 1), (1, 0, 0)); T.slats(k, Fi, -.55, .55, -.50, .62, 6, h=.05, mat="gun", low=False)
    Fb = B.Frame((-1.36, s * 2.68, .10), (0, s, 0), (0, 0, 1), (-1, 0, 0)); k.plate(Fb, [(-.90, -.52), (-.90, .68), (-.64, .98), (.26, .98), (.80, .62), (1.00, -.05), (.86, -.62)], .055, "red", h0=-.01, wh=.024)
    T.slats(k, up(Fb, .050), -.14, .66, -.46, .12, 4, h=.075, mat="steel", low=False, frame="gun", w=.06); k.bolts(Fb, [(-.82, -.42), (-.60, .86), (.20, .88), (.88, 0)], r=.028, h=.080)


def pack(k):
    """the reactor on the back, between the hoods' walls; its field of light, its hoses to the hoods. They keep out of the lane behind the collars (y over 1.85, z over 1.35): a weapon up there reaches far back and recoils up to 1.5 m"""
    R = lambda x, y, z0, z1, c: [(x, -y, z0 + c), (x, -y + c, z0), (x, y - c, z0), (x, y, z0 + c), (x, y, z1 - c), (x, y - c, z1), (x, -y + c, z1), (x, -y, z1 - c)]
    k.mid = V((-.9, 0, .1)); k.loft([R(-1.30, 1.74, -.52, .62, .16), R(-.62, 1.74, -.62, .74, .16)], "black", cap1=False, wh=.030); k.loft([R(-1.52, .62, -.56, .72, .15), R(-1.20, .74, -.70, .86, .15)], "gun", cap1=False, wl=.025, wh=.035)
    F = B.Frame((-1.52, 0, .08), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); deep(k, F, -.40, .40, -.40, .42, 4, h=.075, w=.060, bars=True, field="lamp", mat="steel", frame="red")
    Bk = B.Frame((-1.30, 0, .05), (0, 1, 0), (0, 0, 1), (-1, 0, 0))
    for s in (1, -1):
        k.plate(Bk, [(s * .80, -.48), (s * 1.62, -.48), (s * 1.62, .48), (s * .80, .48)], .050, "yellow", h0=-.02, wh=.022); T.slats(k, up(Bk, .045), *sorted((s * .98, s * 1.44)), -.30, .30, 5, h=.060, mat="steel", low=False); k.bolts(Bk, [(s * a, b) for a in (.87, 1.55) for b in (-.41, .41)], r=.026, h=.075)
        hose(k, [(-1.02, s * 1.02, .66), (-1.30, s * .95, 3.30), (-3.20, s * 1.30, 3.00), (-1.38, s * 1.92, .70)], .132, .185, 24, "gun", steps=17)
        hose(k, [(-1.34, s * 2.90, .62), (-2.35, s * 2.60, .20), (-2.45, s * .90, .20), (-1.38, s * .56, .36)], .090, .130, 18, "gun", n=7, steps=9)


def head(k):
    k.group("head", mirror=True); L = lambda z, xf, a, xs, b, xt, xb: [V(p) for p in ((xf, -a, z), (xf, a, z), (xs, b, z), (xt, b, z), (xb, a, z), (xb, -a, z), (xt, -b, z), (xs, -b, z))]
    r0, r1, r2 = L(-.04, .46, .58, .16, .88, -.36, -.64), L(1.15, .70, .46, .26, .80, -.36, -.68), L(1.72, .40, .20, .14, .34, -.22, -.40); mid = V((0, 0, .8)); k.mid = mid; k.loft([r0, r1, r2], "black", cap0=False, wl=.018, wh=.028)
    lo, hi = at(r0, r1, .02), at(r0, r1, .985); lo2, hi2 = at(r1, r2, .04), at(r1, r2, .97)
    for i in (1, 7, 3, 5): wrap(k, lo, hi, (i,), .055, "red", inset=.030, wh=.022)
    wrap(k, lo, hi, (4,), .055, "yellow", inset=.030, wh=.022); F, w0, w1, h = face(lo, hi, 4); deep(k, up(F, .050), -.26, .26, -.42, .12, 5, h=.045, w=.045, low=False); k.bolts(F, [(t * (w1 - .09), h - .10) for t in (1, -1)] + [(t * (w0 - .10), -h + .09) for t in (1, -1)], r=.026, h=.08)
    wrap(k, lo2, hi2, (7, 0, 1), .055, "yellow", inset=.016, wh=.022); wrap(k, lo2, hi2, (3, 4, 5), .055, "red", inset=.016, wh=.022)
    for i in (2, 6): wrap(k, lo2, hi2, (i,), .035, "gun", inset=.020, wh=.018)
    Tp = B.Frame((0, 0, 1.72), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.plate(Tp, [(-.34, -.14), (.34, -.14), (.34, .14), (-.34, .14)], .035, "gun", wh=.014)
    # the hood round the eye box: cheek guards, chin, the yellow brow the front blade stands on
    for s in (1, -1):
        c = lambda y, d: [V((x + d, s * y, z)) for x, z in ((.34, -.04), (.80, -.04), (1.00, .22), (1.00, .84), (.50, .92))]; k.loft([c(.415, 0), c(.61, -.03)], "gun", wl=.014, wh=.020)
        G = B.Frame((0, s * .61, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.plate(G, [(.44, .02), (.72, .02), (.91, .25), (.91, .77), (.52, .82)], .045, "red", wh=.016); k.bolts(G, [(.52, .10), (.84, .70)], r=.022, h=.065)
        Fr = B.Frame((1.00, s * .515, .53), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(Fr, -.055, .055, -.22, .22, .025, "yellow", wh=.010, low=False)
    k.loft([[V((x, y, z)) for x, z in ((.40, -.04), (.86, -.04), (.94, .015), (.40, .015))] for y in (-.42, .42)], "gun", cap0=False, cap1=False, wh=.014)
    b = [(1.10, 0, .84), (1.03, .62, .80), (.40, .62, .80), (1.06, 0, 1.00), (.99, .60, .96), (.70, .50, 1.20), (.76, 0, 1.24), (.45, .56, 1.12)]; k.hull([m(p, s) for p in b for s in ((1, -1) if p[1] else (1,))], "yellow", wl=.014, wh=.022); k.mid = mid
    # the crown: the back blades, the blocks the side ones stand on
    for s in (1, -1):
        crown(k, (-.52, s * .40, .98), (-.92, s * .74, 2.90), (.50, s, 0), (-1, 0, 0), .46, .20, "red")
        k.hull([(x, s * y, z) for x, y, z in ((.34, .78, -.04), (-.36, .78, -.04), (-.26, 1.14, -.04), (.26, 1.14, -.04), (.24, 1.04, .72), (-.24, 1.04, .72), (.24, .76, .80), (-.24, .76, .80))], "gun", wl=.016, wh=.024); k.mid = mid
        S = B.Frame((0, s * 1.09, .34), (1, 0, 0), V((0, -s * .10, .76)).normalized(), (0, s, 0)); T.slats(k, S, -.17, .17, -.26, .22, 4, h=.06, mat="steel", low=False)
    k.group("klingen")      # the side blades wear a colour each, as the Commander 5's antennae; the front one stands here so that its wear is not mirrored
    crown(k, (.93, 0, .92), (.66, 0, 3.36), (0, 1, 0), (1, 0, 0), .60, .24, "yellow")
    for s in (1, -1): crown(k, (.0, s * .92, .62), (-.40, s * 1.44, 3.78), (1, 0, .12), (0, s, 0), .50, .28, "yellow" if s > 0 else "red")


def build(k): k.stripe = ((1, 1, 1), .22); body(k); head(k)


main("administrator-6-commander-hand", FAMILY + "rumpf", build, edge=.042, ao=.40, ext=.09, dist=.20)
