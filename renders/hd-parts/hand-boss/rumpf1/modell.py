"""Boss 1, the wasp: thorax with three overlapping scales and its blades, the head with the yellow mark and slit eyes, two curled pieces of abdomen. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-boss")
from gemein import *


def body(k):
    k.group("body", mirror=True)
    # the back in cross sections: ridge, shoulder, edge, a short skirt below it; from the nape of the abdomen to the hood
    S = []
    for r, e in (((-2.08, .20), (-1.22, 1.46, -.45)), ((-1.10, .92), (-.70, 1.82, -.16)), ((-.28, 1.29), (.06, 2.06, .10)), ((1.80, .87), (.96, 1.46, .05))):
        R, E = V((r[0], 0, r[1])), V(e); M = R.lerp(E, .54) + V((0, .10, .13)); S.append([R, M, E, E + V((-.02, -.16, -.32))])
    m = lambda p: V((p.x, -p.y, p.z)); st = lambda i, f, up=0.: [p + V((-.3, 0 if j == 0 else .75, 1 if j < 2 else .1)).normalized() * up for j, p in enumerate(at(S[i], S[i + 1], f))]
    ring = lambda q, b: [q[0], q[1], q[2], q[3], V(b), m(q[3]), m(q[2]), m(q[1])]
    k.loft([ring(S[0], (-1.3, 0, -.9)), ring(S[1], (-.8, 0, -.6)), ring(S[2], (0, 0, -.2)), ring(S[3], (.80, 0, .36))], "black", wh=.02)
    k.mid = V((-.1, 0, -.9))
    for i, L in ((0, .06), (1, .10), (2, .10)):
        for f0, f1, mat, h in ((.215, 1, "red", .050), (0, .19, "yellow", .058)):
            a, b = st(i, f0, L * (1 - f0)), st(i, f1, L * (1 - f1)); F = []
            for g in (lambda p: p, m): F += [[g(a[j]), g(a[j + 1]), g(b[j + 1]), g(b[j])] for j in range(3)]
            k.skin(F, h, mat, inset=.012, h0=-.08, wh=.018)
    # louvres low in the flank of the hood, bolts along its edges
    for s in (1, -1):
        g = (lambda p: p) if s > 0 else m; a, b = st(2, .30, .07), st(2, .96); F = B.Frame(g((a[2] + b[2]) / 2).lerp(g((a[3] + b[3]) / 2), .5), (g(b[2]) - g(a[2])).normalized(), (g(a[2]) - g(a[3])).normalized(), (0, s, 0)); [k.rect(F, -.36 + j * .13, -.29 + j * .13, -.09, .09, .060, "gun", low=False, h0=.02, wh=.008) for j in range(6)]
        for i, f in ((2, .28), (2, .90), (1, .30), (1, .88), (0, .32)):
            q = st(i, f, .10 * (1 - f)); p = g(q[1].lerp(q[2], .80)); n = (g(q[2]) - g(q[1])).cross(V((1, 0, 0))); n = n if n.z > 0 else -n; k.tube(p, p + n.normalized() * .080, .030, "steel", n=6, r2=.026, low=False, wh=.005)
    # the belly, ringed black and yellow, tapering to the waist
    O = lambda z, f, r, w: [V((x, y, z)) for x, y in ((f, -.52 * w), (f, .52 * w), (f * .42, w), (r * .42, w), (r, .52 * w), (r, -.52 * w), (r * .42, -w), (f * .42, -w))]
    A, B_, C, D = O(.28, .98, -1.3, 1.62), O(-.50, .92, -1.25, 1.52), O(-1.22, .64, -.88, 1.10), O(-1.74, .26, -.48, .66); k.loft([A, B_, C, D], "black", cap0=False, wh=.018)
    for r0, r1, f0, f1, mat, h in ((A, B_, .10, .52, "gun", .045), (A, B_, .60, .96, "yellow", .055), (B_, C, .06, .34, "gun", .045), (B_, C, .42, .64, "yellow", .055), (B_, C, .72, .98, "gun", .045), (C, D, .10, .44, "yellow", .050), (C, D, .52, .94, "gun", .045)): wrap(k, at(r0, r1, f0), at(r0, r1, f1), range(8), h, mat, inset=0, wh=.014)
    for s in (1, -1):
        r = lambda q, y: [V((q * math.cos(2 * math.pi * i / 16), s * y, -.637 + q * math.sin(2 * math.pi * i / 16))) for i in range(16)]      # the sockets the engines turn in
        k.loft([r(.86, 1.15), r(.80, 1.86), r(.80, 2.02), r(.74, 2.10), r(.60, 2.10), r(.58, 2.00)], "gun", cap0=False, cap1=False, wh=.018); k.loft([r(.60, 1.98), r(.60, 2.03)], "hole", cap0=False, hide=range(16), wh=.003); k.loft([r(.79, 1.76), r(.845, 1.78), r(.845, 1.88), r(.79, 1.90)], "steel", cap0=False, cap1=False, low=False, wh=.010)
        wing(k, .02, (.98, .10), (1.34, .10), (2.42, 3.50), (1.86, 3.68), s)
        F = B.Frame((.02, s * 1.24, .90), (1, 0, 0), V((0, s * .78, -.62)), (0, s * .62, .78)); k.plate(F, [(-.24, -.22), (.24, -.22), (.24, .30), (-.24, .30)], .16, "gun", h0=-.12, taper=.06, wh=.02); k.bolts(F, [(x, y) for x in (-.12, .12) for y in (-.14, .20)], r=.026, h=.18)


def curl(k, R, looks, front, lift=.08):
    """scales over the rings R: looks = per piece the parts (from, to, material) of the back"""
    k.loft(R, "black", wh=.02)
    for i, L in enumerate(looks):
        for f0, f1, mat in L: a, b = (grow(at(R[i], R[i + 1], f), lift * f) for f in (f0, f1)); wrap(k, a, b, RED, .050, mat, inset=.012, h0=-.09, wh=.018)
        for f0, f1, mat in front[i]: wrap(k, at(R[i], R[i + 1], f0), at(R[i], R[i + 1], f1), FRONT, .045, mat, inset=.010, wh=.014)


def ab(k):
    k.group("ab", mirror=True); R = [ring8(*q) for q in (((-.95, -.06), (.10, .0), .66), ((-1.56, -.55), (.42, -.72), 1.20), ((-1.90, -1.26), (.62, -1.46), 1.42), ((-1.78, -2.06), (.60, -2.10), 1.24), ((-1.34, -2.68), (.12, -2.78), .74))]
    r, y = "red", "yellow"; two = [(.03, .74, r), (.77, 1., y)]; curl(k, R, [two, two, two, [(.03, .60, r), (.63, .97, "gun")]], [[(.1, .5, "gun"), (.62, .95, y)], [(.06, .5, "gun"), (.60, .95, y)], [(.06, .5, "gun"), (.60, .95, y)], [(.06, .9, "gun")]])
    for s, i in ((1, 2), (-1, 6)):
        a, b = grow(at(R[2], R[3], .1), .01), grow(at(R[2], R[3], .7), .06); F, w0, w1, h = face(a, b, i); louvre(k, F, -w0 + .15, w0 - .15, -h + .08, h - .08, 4, .05, h=.045)
        for j, f in ((0, .5), (1, .4), (3, .3)):
            q = grow(at(R[j], R[j + 1], f), .08 * f); c = sum(q, V()) / 8
            for p in (q[1 if s > 0 else 0].lerp(q[2 if s > 0 else 7], .5),): k.tube(p, p + (p - c).normalized() * .085, .030, "steel", n=6, r2=.026, low=False, wh=.005)


def tail(k):
    k.group("tail", mirror=True); R = [ring8(*q) for q in (((-.36, .02), (.60, -.04), .56), ((-.88, -.56), (1.00, -.26), .98), ((-.70, -1.18), (1.22, -.86), 1.00), ((-.30, -1.76), (1.28, -1.40), .88), ((.34, -2.28), (1.34, -1.98), .72), ((1.06, -2.78), (1.40, -2.44), .36))]
    r, y, g = "red", "yellow", "gun"; curl(k, R, [[(.03, .97, r)], [(.03, .52, g), (.55, 1., y)], [(.03, .52, g), (.55, 1., y)], [(.03, .52, g), (.55, 1., y)], [(.03, .97, r)]], [[(.1, .9, r)], [(.06, .5, g), (.55, .95, y)], [(.06, .9, g)], [(.06, .9, g)], [(.06, .9, g)]], lift=.07)
    # the collar the sting sits in
    q = lambda f, x: [V((x, f * u, -1.867 + f * v)) for u, v in ((.30, -.62), (.30, .62), (-.30, .62), (-.30, -.62))]; o = lambda f, x: [V((x, f * math.cos(math.pi * (i + .5) / 4), -1.867 + f * math.sin(math.pi * (i + .5) / 4))) for i in range(8)]
    k.loft([o(.62, .80), o(.62, 1.38), o(.55, 1.46), o(.42, 1.46), o(.40, 1.36)], "gun", cap0=False, cap1=False, wh=.018); k.loft([o(.45, 1.30), o(.45, 1.37)], "hole", cap0=False, hide=range(8), wh=.003); k.bolts(B.Frame((1.46, 0, -1.867), (0, 1, 0), (0, 0, 1), (1, 0, 0)), [(.485 * math.cos(math.pi * (i + .5) / 4), .485 * math.sin(math.pi * (i + .5) / 4)) for i in range(8)], r=.026, h=.024)


def head(k):
    k.group("head", mirror=True); k.loft([ringx(.42, -.10, z=-.12, n=14), ringx(.62, .30, z=-.14, n=14), ringx(.70, 1.0, z=-.16, n=14)], "gun", cap0=False, cap1=False, wh=.02); [k.loft([ringx(q, x, z=-.13, n=14) for q, x in ((r - .03, x0), (r + .05, x0 + .03), (r + .05, x0 + .09), (r - .03, x0 + .12))], "steel", cap0=False, cap1=False, low=False, wh=.012) for r, x0 in ((.52, .08), (.60, .28), (.66, .48))]
    skull(k, (1.84, 0, .75), (3.01, 0, -.08), (3.40, 0, -1.59), (1.56, 1.76, -.13), (.86, 1.40, -.37), (.62, .88, -1.09), (2.99, .59, -1.91), (3.13, .94, -1.41))


def build(k): body(k); head(k); ab(k); tail(k)


main("administrator-1-boss-hand", "hand-boss/rumpf1", build, edge=.030, ao=.32)
