"""The Manta walker's body (head: hull, wings, eye socket, five closed mounts, nozzles) and its pelvis (hip: the axle drum with the red block). -- <size>"""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/rad", "C:/Projekte/machines/renders/hd-parts/hand-manta"]
from grunt_kit import *
from mteile import *
from turm_teile import face

# spine: brow, back's front end, back's rear end, tail; the same one step down on its bevel (y for the right side)
N0, P1, P2, P3 = (2.55, .72, 1.42), (.95, .80, 1.86), (-1.60, .80, 1.90), (-2.70, .62, 1.42); N1, Q1, Q2, Q3 = (2.52, .98, 1.12), (.85, 1.08, 1.60), (-1.66, 1.05, 1.62), (-2.76, .86, 1.12)
zt = lambda y: 1.30 - .13 * (y - 1.9)      # the wing's upper plane
F1, F2, TB, TC = (1.30, 2.30), (-2.30, 1.60), (.42, 4.60), (-1.45, 4.70)      # the wing plane: leading root, trailing root, tip in front, tip behind


def side(p, s): return V((p[0], s * p[1], p[2]))


def spine(k):
    X = (1, -1); L = lambda a, b, t, s: side(a, s).lerp(side(b, s), t); f0, f1 = .33, .31
    top = lambda x, s: (L(P1, P2, (P1[0] - x) / (P1[0] - P2[0]), s), L(Q1, Q2, (P1[0] - x) / (P1[0] - P2[0]), s))
    core = [q for s in X for q in (L(N0, P1, f0, s), L(N1, Q1, f1, s), side(P1, s), side(P2, s), side(P3, s), side(Q1, s), side(Q2, s), side(Q3, s), V((2.02, s * .94, .18)), V((2.02, s * .72, -.12)), V((.7, s * .95, .12)), V((-1.5, s * .95, .12)), V((-2.5, s * .72, .62)))]
    k.hull(core, "black", wh=.03, fold=2.); mid = V((0, 0, .9)); k.mid = mid
    # the deep opening round the eyes: closed behind, a red rim in front
    ring8 = lambda x, a: [V((x + dx, y, z)) for y, z, dx in [(-a[0], a[1], 0), (a[0], a[1], 0), (a[2], a[3], 0), (a[2], a[4], 0), (a[5], a[6], 0), (-a[5], a[6], 0), (-a[2], a[4], 0), (-a[2], a[3], 0)]]
    back = [L(N0, P1, f0, -1), L(N0, P1, f0, 1), L(N1, Q1, f1, 1), V((2.02, .94, .18)), V((2.02, .72, -.12)), V((2.02, -.72, -.12)), V((2.02, -.94, .18)), L(N1, Q1, f1, -1)]
    o1 = ring8(2.52, (.72, 1.42, .98, 1.12, .17, .72, -.20)); i1 = ring8(2.52, (.63, 1.29, .80, 1.10, .20, .60, -.07)); i0 = ring8(2.0, (.63, 1.29, .80, 1.10, .20, .60, -.07))
    k.loft([back, o1, i1, i0], "black", cap0=False, cap1=False, wh=.016, fold=1.); k.loft([[V((2.00, v.y * .99, v.z)) for v in i0], [V((2.10, v.y * .99, v.z)) for v in i0]], "hole", cap0=False, wh=.004)
    out = lambda r, x, g: [V((x, v.y * g, .61 + (v.z - .61) * g)) for v in r]; torus(k, [out(o1, 2.50, 1.0), out(o1, 2.59, 1.0), out(i1, 2.61, 1.0), out(i1, 2.47, .985)], "red", wh=.014, fold=.8)
    # the dark housing the eye box stands in, held by red blocks above and at the sides
    E = lambda x, w, h, c: [V((x, y_, .66 + z)) for y_, z in ((-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c))]; k.loft([E(2.02, .60, .58, .16), E(2.27, .665, .60, .18), E(2.33, .625, .585, .16)], "gun", cap0=False, wh=.016, fold=1.)
    F = B.Frame((2.17, 0, 1.25), (0, 1, 0), (1, 0, 0), (0, 0, 1)); k.rect(F, -.24, .24, -.13, .10, .045, "red", h0=-.03, wh=.012, low=False)
    for s in X: k.rect(B.Frame((2.18, s * .65, .66), (0, 0, 1), (1, 0, 0), (0, s, 0)), -.17, .17, -.10, .09, .075, "red", h0=-.03, wh=.012)
    # one red plate over the forehead, folded over both bevels, two long raised fields on it
    k.skin([[side(N0, -1), side(N0, 1), side(P1, 1), side(P1, -1)], *[[side(N0, s), side(N1, s), side(Q1, s), side(P1, s)] for s in X]], .055, "red", inset=.016, wh=.018, fold=1.)
    F = lie(L(N0, P1, .5, 1) * .5 + L(N0, P1, .5, -1) * .5, side(P1, 0) - side(N0, 0))
    for s in X:
        k.plate(F, [(s * .16, -.52), (s * .43, -.52), (s * .47, .50), (s * .24, .50)], .095, "red", h0=.03, wh=.014, taper=.012)
        k.bolts(F, [(s * .60, -.70), (s * .67, .62), (s * .07, -.70), (s * .07, .62)], r=.026, h=.072)
    # a hazard band across, then the back's red plate down to the tail with the turret's mount
    def over(x0, x1, h, mat, **kw): a, b = {s: top(x0, s) for s in X}, {s: top(x1, s) for s in X}; k.skin([[a[-1][0], a[1][0], b[1][0], b[-1][0]], *[[a[s][0], a[s][1], b[s][1], b[s][0]] for s in X]], h, mat, wh=.014, fold=1., **kw)
    over(.93, .53, .042, "stripe", inset=.012); over(.52, -1.59, .055, "red", inset=.016)
    F = lie(V((0, 0, 1.885)), (1, 0, 0)); k.bolts(F, [(s * .71, b) for s in X for b in (.40, -.12 - .95, -1.46)], r=.026, h=.072)
    k.skin([[side(P2, -1), side(P2, 1), side(P3, 1), side(P3, -1)], *[[side(P2, s), side(Q2, s), side(Q3, s), side(P3, s)] for s in X]], .055, "red", inset=.016, wh=.018, fold=1.)
    F = lie(side(P2, 0).lerp(side(P3, 0), .47), side(P2, 0) - side(P3, 0))
    for s in X: vent(k, F, *sorted((s * .14, s * .56)), -.30, .30, 5, h=.10, mat="steel", w=.045)
    mount(k, V((-.55, 0, 1.84)), .74, .12, n=8, yellow=False)


def wing(k, s):
    y = lambda p, d=0: V((p[0], s * p[1], zt(p[1]) + d)); mid = V((-.6, s * 2.6, .9))
    under = [V((1.12, s * 2.30, .62)), V((.34, s * 4.52, .74)), V((-1.38, s * 4.62, .74)), V((-2.16, s * 1.60, .56)), V((.55, s * 1.5, .10)), V((-1.60, s * 1.45, .14)), V((-2.2, s * .8, .60)), V((.6, s * .8, .12))]
    k.hull([y(F1), y(TB), y(TC), y(F2), y((1.0, 1.2), -.12), y((-2.2, 1.2), -.14), *under[:4], V((.6, s * 1.2, .5)), V((-1.8, s * 1.2, .5))], "black", wh=.03, fold=1.2)
    k.hull([y(F1), y(F2), side(Q1, s), side(Q2, s), side(Q3, s), under[0], under[3], *under[4:]], "black", wh=.03, fold=1.2)      # the strip falls steeper than the wing: a valley between them
    k.hull([y((.40, 4.56), -.005), y((-1.43, 4.66), -.005), V((.33, s * 4.5, .75)), V((-1.36, s * 4.6, .75)), V((.02, s * 5.02, .855)), V((-1.12, s * 5.06, .855)), V((.00, s * 5.00, .775)), V((-1.10, s * 5.04, .775))], "gun", wh=.02, fold=1.2)
    k.mid = mid; lead = lambda b: (1.30 - .3826 * (b - 2.30), b); trail = lambda b: (-2.30 + .2742 * (b - 1.60), b); up = dict(out=(0, 0, 1))
    c = (.40, 2.125); e = (.20, 3.20); g = (.02, 4.15)
    for q, bo in (([F1, lead(3.20), e, c], .026), ([lead(3.20), lead(4.15), g, e], .026), ([c, e, g, trail(4.15), F2], .026)): k.panel([y(p) for p in q], "red", inset=.022, h=.055, wh=.018, bolts=bo, bolt_in=.085, **up)
    k.panel([y(lead(4.16)), y(lead(4.44)), y(trail(4.44)), y(trail(4.16))], "stripe", inset=.012, h=.042, wh=.012, **up)
    # the dark strip beside the spine: one long plate, a small cooler let into it, a lamp
    a, b, c_, d = side(Q1, s), y(F1), y(F2), side(Q2, s); q = [a.lerp(b, .06), a.lerp(b, .97), c_.lerp(b, .03), c_.lerp(d, .97), ]; k.mid = V((-.4, s * 1.6, .6))
    # a, b, F2 and Q2 are not in one plane: laid on as two folded faces
    k.skin([[d, c_, side(Q3, s)]], .040, "red", inset=.035, wh=.014, out=(0, 0, 1))      # the corner behind it, down to the tail
    k.skin([[a, b, c_], [a, c_, d]], .030, "gun", inset=.03, wh=.014, out=(0, 0, 1))
    n = (b - a).cross(c_ - a).normalized(); n = n if n.z > 0 else -n; u = (d - a); u = (u - n * u.dot(n)).normalized(); F = B.Frame(a.lerp(c_, .40) + (b - a) * .10, u, n.cross(u), n)
    vent(k, F, -.42, .20, -.11, .11, 4, h=.075, mat="steel", w=.035) if False else None
    # the leading edge: a dark plate with a lamp, below the wing two broad plates
    p, r, t, w = y(F1), y(TB), V((.34, s * 4.52, .74)), V((1.12, s * 2.30, .62)); k.panel([p.lerp(r, .10), p.lerp(r, .985), w.lerp(t, .985), w.lerp(t, .10)], "gun", inset=.028, h=.030, wh=.012, out=(1, 0, 0))
    F = B.Frame((p.lerp(r, .80) + w.lerp(t, .80)) / 2, (r - p).normalized(), (p - w).normalized(), (1, 0, 0)); k.rect(F, -.17, .17, -.052, .052, .060, "gun", h0=.0, wh=.008, low=False); k.rect(F, -.14, .14, -.028, .028, .066, "lamp", h0=.03, wh=.004, low=False)
    p, r, t, w = y(F2), y(TC), V((-1.38, s * 4.62, .74)), V((-2.16, s * 1.60, .56)); k.panel([p.lerp(r, .28), p.lerp(r, .985), w.lerp(t, .985), w.lerp(t, .28)], "gun", inset=.028, h=.030, wh=.012, out=(-1, 0, 0))
    k.panel([V((1.0, s * 2.34, .62)), V((.30, s * 4.40, .735)), V((-1.30, s * 4.40, .73)), V((-1.95, s * 1.75, .56))], "red", inset=.10, h=.035, wh=.014, out=(0, 0, -1), low=False)
    wing_mount(k, V((-.62, s * 3.12, zt(3.12))), 1.36)


def shoulder(k, s):
    """the hull runs forward into the cannon's eight-cornered socket"""
    c = V((0, s * 1.78, .70)); O = lambda x, r, dy=0, dz=0: [V((x, c.y + s * dy + r / math.cos(math.pi / 8) * math.cos(math.pi / 8 + i * math.pi / 4), c.z + dz + r / math.cos(math.pi / 8) * math.sin(math.pi / 8 + i * math.pi / 4))) for i in range(8)]
    R = [O(-.35, .62, -.10, .12), O(1.25, .80, -.02, .02), O(1.90, .70)]; k.loft(R, "black", cap0=False, wh=.026, fold=1.6)
    # dark plates folded over the block's upper side, a yellow rim, the closed lid
    a, b = at(R[0], R[1], .45), at(R[0], R[1], .985); wrap(k, a, b, (0, 1, 2) , .040, "gun", inset=.014, wh=.016); wrap(k, at(R[1], R[2], .06), at(R[1], R[2], .93), range(8), .040, "gun", inset=.012, wh=.014)
    k.loft([O(1.86, .74), O(2.01, .73), O(2.03, .60), O(1.90, .585)], "yellow", cap0=False, cap1=False, wh=.014, fold=1.); k.loft([O(1.88, .60), O(1.925, .60)], "black", cap0=False, wh=.006)
    F = B.Frame((1.925, c.y, c.z), (0, 1, 0), (0, 0, 1), (1, 0, 0)); lid(k, F, .60)


def lid(k, F, r):
    """what closes an empty mount: an eight-cornered cover with a cross rib and bolts; a weapon's foot covers it"""
    P = lambda q: [(q / math.cos(math.pi / 8) * math.cos(math.pi / 8 + i * math.pi / 4), q / math.cos(math.pi / 8) * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
    k.plate(F, P(r * .80), .035, "gun", h0=-.01, wh=.012, taper=.012); k.plate(F, P(r * .42), .060, "steel", h0=.02, wh=.010, low=False, taper=.010); k.plate(F, P(r * .26), .066, "hole", h0=.04, wh=.004, low=False)
    k.bolts(F, [(r * .60 * math.cos(i * math.pi / 4), r * .60 * math.sin(i * math.pi / 4)) for i in range(8)], r=.028, h=.052)


def octz(o, r, z, n=8): return [V((o.x + r / math.cos(math.pi / n) * math.cos(math.pi / n + i * 2 * math.pi / n), o.y + r / math.cos(math.pi / n) * math.sin(math.pi / n + i * 2 * math.pi / n), z)) for i in range(n)]


def mount(k, o, r, h, n=8, yellow=True):
    z = o.z + h; k.loft([octz(o, r + .05, o.z - .05, n), octz(o, r, z, n), octz(o, r - .13, z, n), octz(o, r - .145, z - .05, n)], "yellow" if yellow else "gun", cap0=False, cap1=False, wh=.014, fold=1.); k.loft([octz(o, r - .13, z - .10, n), octz(o, r - .13, z - .045, n)], "black", cap0=False, wh=.006)
    lid(k, B.Frame((o.x, o.y, z - .045), (1, 0, 0), (0, 1, 0), (0, 0, 1)), r - .13)


def wing_mount(k, o, z):
    """the wing's plate slopes, the mount stands level: a yellow collar on the wing, a dark foot, the rim"""
    s = 1 if o.y > 0 else -1; low = lambda r, h: [V((p.x, p.y, zt(abs(p.y)) + h)) for p in octz(o, r, 0)]
    k.loft([low(.76, .02), low(.74, .095), low(.62, .095)], "yellow", cap0=False, cap1=False, wh=.012, fold=1.); k.loft([low(.66, .04), octz(o, .62, z - .03), octz(o, .60, z), octz(o, .50, z), octz(o, .485, z - .05)], "gun", cap0=False, cap1=False, wh=.014, fold=1.); k.loft([octz(o, .50, z - .10), octz(o, .50, z - .045)], "black", cap0=False, wh=.006)
    lid(k, B.Frame((o.x, o.y, z - .045), (1, 0, 0), (0, 1, 0), (0, 0, 1)), .50)


def nozzle(k, o, r, L, n=10):
    """an engine at the back edge: steel mouth, ribbed collar, the glow deep inside; o: its middle in the hull, it points backwards"""
    C = lambda x, q: [V((o.x - x, o.y + q * math.cos(2 * math.pi * i / n), o.z + q * math.sin(2 * math.pi * i / n))) for i in range(n)]
    k.loft([C(L * .2, r * .92), C(L * .60, r * 1.02), C(L * .63, r * .93), C(L, r * 1.0), C(L, r * .82), C(L * .66, r * .72)], "gun", cap0=False, cap1=False, wh=.012, fold=1.); k.loft([C(L * .60, r * .75), C(L * .70, r * .73)], "lamp", cap0=False, wh=.004)
    torus(k, [C(L * .90, r * .95), C(L * .90, r * 1.01), C(L * .985, r * 1.025), C(L * .985, r * .95)], "steel", wh=.008, low=False)
    for i in range(10):
        a = 2 * math.pi * i / 10; u = V((0, math.cos(a), math.sin(a))); w = V((0, -math.sin(a), math.cos(a))); k.rect(B.Frame(o + V((-L * .51, 0, 0)) + u * r * 1.0, (1, 0, 0), w, u), -L * .075, L * .075, -r * .10, r * .10, .045, "steel", low=False, wh=.008)


def body(k):
    k.group("rumpf", mirror=True); k.stripe = ((1, 1.0, 0), .34); spine(k)
    for s in (1, -1): wing(k, s); shoulder(k, s); nozzle(k, V((-2.25, s * .66, .86)), .43, .98); nozzle(k, V((-1.75, s * 1.95, .74)), .41, 1.08)
    # the tail between the nozzles, the collar round the waist, a keel plate
    k.mid = V((-1, 0, .8)); k.panel([side(P3, 1), side(P3, -1), side(Q3, -1), V((-2.5, -.72, .62)), V((-2.5, .72, .62)), side(Q3, 1)], "gun", inset=.05, h=.03, wh=.012, out=(-1, 0, 0), low=False)
    C = lambda r, z: [V((r * math.cos(2 * math.pi * (i + .5) / 14), r * math.sin(2 * math.pi * (i + .5) / 14), z)) for i in range(14)]; k.loft([C(.80, .03), C(.80, .16)], "steel", cap1=False, wh=.014)
    k.mid = V((0, 0, .9))
    for s in (1, -1): k.panel([V((.55, s * 1.5, .10)), V((.7, s * .95, .12)), V((-1.5, s * .95, .12)), V((-1.6, s * 1.45, .14))], "gun", inset=.06, h=.03, wh=.012, out=(0, 0, -1), low=False)
    F = B.Frame((1.42, 0, .0), (0, 1, 0), V((.7 - 2.02, 0, .24)).normalized(), (0, 0, -1)); k.rect(F, -.52, .52, -.42, .36, .05, "red", cut=.10, wh=.016)


def pelvis(k):
    k.group("becken", mirror=True); C = lambda y, r, n=12: [V((r * math.cos(2 * math.pi * (i + .5) / n), y, r * math.sin(2 * math.pi * (i + .5) / n))) for i in range(n)]
    for s in (1, -1):
        k.loft([C(s * .5, .54), C(s * 1.36, .54)], "steel", cap0=False, cap1=False, wh=.012); k.loft([C(s * 1.30, .47), C(s * 2.34, .47)], "steel", cap0=False, wh=.012)      # the axle, thinner where the thigh's hub turns on it
        k.loft([C(s * .80, .635), C(s * 1.12, .635)], "gun", wh=.018)
        for i in range(12): a = 2 * math.pi * (i + .5) / 12; u = V((math.cos(a), 0, math.sin(a))); k.rect(B.Frame(V((0, s * .96, 0)) + u * .625, (0, 1, 0), V((-math.sin(a), 0, math.cos(a))), u), -.085, .085, -.055, .055, .016, "hole", low=False, wh=.003)
        F = B.Frame((0, s * 2.34, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); disc(k, F, 0, 0, .31, .035, "steel", n=12, wh=.014, low=False); disc(k, F, 0, 0, .10, .055, "gun", n=8, wh=.010, low=False); k.bolts(F, [(.21 * math.cos(i * math.pi / 3), .21 * math.sin(i * math.pi / 3)) for i in range(6)], r=.030, h=.055)
    # the red block between the drums: a wedge down in front, two raised fields, vents
    pr = [(.62, .40), (.80, .10), (.72, -.38), (.30, -.80), (-.42, -.80), (-.76, -.38), (-.80, .10), (-.62, .40)]; k.loft([[V((x, y, z)) for x, z in pr] for y in (-.66, .66)], "black", wh=.03, fold=1.6); k.mid = V((0, 0, -.1))
    q = lambda i, y: V((pr[i][0], y, pr[i][1])); band = lambda i, j: [[q(m, -.66), q(m, .66), q(m + 1, .66), q(m + 1, -.66)] for m in range(i, j)]
    k.skin(band(0, 4), .050, "red", inset=.02, wh=.018, fold=1.2); k.skin(band(4, 7), .050, "red", inset=.02, wh=.018, fold=1.2)
    for a, b, o in ((1, 2, 1), (5, 6, -1)):
        F, h = slope(pr[a], pr[b], (o, 0, 0)); d = 1 if F.v.z > 0 else -1
        for s in (1, -1): k.plate(F, [(s * .16, -.19), (s * .42, -.19), (s * .46, .19), (s * .16, .19)] if d > 0 else [(s * .16, .19), (s * .42, .19), (s * .46, -.19), (s * .16, -.19)], .090, "red", h0=.03, wh=.012, low=o > 0)
        k.bolts(F, [(s * .56, t) for s in (1, -1) for t in (-.17, .17)], r=.024, h=.065)
    F, h = slope(pr[2], pr[3], (1, 0, -1))
    for s in (1, -1): vent(k, F, *sorted((s * .14, s * .46)), -.16, .16, 4, h=.085, mat="steel", w=.03)
    F = B.Frame((.30 - .72 * .5, 0, -.80), (1, 0, 0), (0, 1, 0), (0, 0, -1)); disc(k, F, 0, 0, .22, .06, "gun", n=12, low=False, wh=.012)
    # the turntable the body stands on
    Z = lambda r, z: [V((r * math.cos(2 * math.pi * (i + .5) / 14), r * math.sin(2 * math.pi * (i + .5) / 14), z)) for i in range(14)]; k.loft([Z(.60, .34), Z(.78, .50), Z(.78, .66), Z(.60, .70), Z(.60, .90)], "gun", cap0=False, cap1=False, wh=.014, fold=1.); k.loft([Z(.785, .54), Z(.795, .57), Z(.785, .60)], "yellow", cap0=False, cap1=False, low=False, wh=.005)


def build(k): body(k); pelvis(k)


if __name__ == "__main__": main("aggressor-7-manta-hand", "hand-manta/rumpf", build, edge=.034, ao=.34)
