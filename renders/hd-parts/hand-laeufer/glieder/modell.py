"""The walker's limbs by hand, right side (y outwards, the left is its mirror): pelvis, thigh, the shin that flares, the Gorilla's kind of foot with its toe, the cap over the shoulder, muscular arm, palm and thumb, the blades, the loose warning triangle. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-laeufer")
from lteile import *
rund = lambda r, z, n=16, x=0., y=0.: [V((x + math.cos(2 * math.pi * (i + .5) / n) * r, y + math.sin(2 * math.pi * (i + .5) / n) * r, z)) for i in range(n)]
E8 = [0, 45, 90, 135, 180, 225, 270, 315]


def pelvis(k):
    """node hip_old: a small red girdle that opens for the waist, below it the dark joint with the hips' axle (thighs at .49, 1.27, .41)"""
    k.group("pelvis", mirror=True); k.mid = V((-.02, 0, 1.4))
    def O(z, xf, xb, y, c): return [V(p) for p in ((xf, -y + c, z), (xf, y - c, z), (xf - c, y, z), (-xb + c, y, z), (-xb, y - c, z), (-xb, -y + c, z), (-xb + c, -y, z), (xf - c, -y, z))]
    r = [O(.78, .62, .72, .50, .20), O(1.34, .92, 1.02, 1.02, .30), O(1.98, 1.06, 1.16, 1.24, .34), O(2.08, 1.02, 1.12, 1.20, .34)]
    k.loft(r + [O(2.08, .90, 1.0, 1.08, .30), O(1.80, .84, .94, 1.0, .30)], "black", wh=.03, fold=1.2)
    a, b = at(r[1], r[2], .02), at(r[1], r[2], .98); t = at(r[0], r[1], .10); m = lambda i, R: (R[i] + R[(i + 1) % 8]) / 2
    k.skin([[a[0], a[1], b[1], b[0]], [a[1], a[2], b[2], b[1]], [a[7], a[0], b[0], b[7]], [t[0], t[1], a[1], a[0]]], .09, "red", inset=.02, wh=.03)
    k.skin([[a[4], a[5], b[5], b[4]], [a[3], a[4], b[4], b[3]], [a[5], a[6], b[6], b[5]]], .09, "red", inset=.02, wh=.03)
    for i in (2, 6): k.skin([[a[i], a[i + 1 if i == 2 else 7], b[i + 1 if i == 2 else 7], b[i]]], .09, "red", inset=.02, wh=.03)
    G, *_ = face(a, b, 0); k.bolts(G, [(s * .55, .16) for s in (1, -1)], r=.045, h=.11)
    k.loft([rund(.62, 1.04), rund(.58, .72), rund(.62, .30), rund(.44, -.08), rund(.22, -.22)], "gun", cap0=False, wh=.02, high=False); k.loft([rund(.62, 1.04, 32), rund(.58, .72, 32), rund(.62, .30, 32), rund(.44, -.08, 32), rund(.22, -.22, 32)], "gun", cap0=False, wh=.02, low=False)
    for z in (.80, .64): k.loft([rund(.56, z, 32), rund(.65, z + .02, 32), rund(.65, z + .09, 32), rund(.56, z + .11, 32)], "steel", low=False, wh=.012)
    for s in (1, -1): k.tube((.49, s * .20, .41), (.49, s * .98, .41), .40, "gun", n=12, cap0=False, wh=.025, high=False); k.tube((.49, s * .20, .41), (.49, s * .98, .41), .40, "gun", n=28, cap0=False, wh=.025, low=False)
    k.loft([[V((x, y, z)) for y, z in ((s_ * .5, .06), (s_ * .5, .70))] + [V((x, -s_ * .5, z)) for z in (.70, .06)] for x, s_ in ((0, 1), (.49, 1))], "gun", wh=.03)


def thigh(k):
    k.group("thigh"); k.mid = V((-.15, .15, -.8)); S = SCHENKEL; vz = S.vz; kern(k, S, E8, [0, vz(.5), vz(0), vz(-.85), vz(-1.7), 1], .09)
    a, b = vz(.54), vz(-2.27)
    for t0, t1 in ((-86.5, 86.5), (93.5, 266.5)): schale(k, S, a, b, t0, t1, .10, us=[0, .17, .39, .61, .83, 1], vs=(0, .13, .34, .58, .80, 1), h0=-.10, wh=.03)
    for t in (0, 180):
        for v in (.12, .90): k.bolts(VF(rahmen(S, a + (b - a) * v, t, .10)), [(-.22, 0), (.22, 0)], r=.040, h=.035)
    k.tube((0, -.34, 0), (0, .20, 0), .42, "steel", n=10, cap1=False, wh=.03)


def shin(k):
    k.group("shin"); k.mid = V((-.05, 0, -1.2))
    def O(z, xf, xb, yi, yo, c, dz=0.): return [V(p) for p in ((xf, yi + c, z), (xf, yo - c, z), (xf - c, yo, z + dz * .35), (xb + c, yo, z + dz), (xb, yo - c, z + dz), (xb, yi + c, z + dz), (xb + c, yi, z + dz), (xf - c, yi, z + dz * .35))]
    T_, C, L, N = O(.02, .70, -.52, -.62, .62, .20, -.30), O(-.55, .76, -.66, -.68, .68, .19, -.02), O(-3.05, 1.095, -1.10, -.94, .94, .16), O(-3.24, 1.095, -1.10, -.94, .94, .16)
    k.loft([T_, C, L, N], "black", wh=.04, fold=0); a, b = at(T_, C, .02), at(C, L, .99); c = C
    # the front, the flanks, the back; no knee guard (user 2026-12-24: "Die knieplatten können weg")
    m_ = lambda R: R[0].lerp(R[1], .5); ap = m_(c).lerp(m_(b), .55)      # the arch's point
    k.skin([[a[0], a[1], c[1], m_(c), c[0]], [m_(c), c[1], b[1], b[1].lerp(b[0], .12), ap], [c[0], m_(c), ap, b[0].lerp(b[1], .12), b[0]], [a[1], a[2], c[2], c[1]], [c[1], c[2], b[2], b[1]], [a[7], a[0], c[0], c[7]], [c[7], c[0], b[0], b[7]]], .10, "red", inset=.018, wh=.035)
    for i, j in ((2, 3), (6, 7)): k.skin([[a[i], a[j], c[j], c[i]], [c[i], c[j], b[j], b[i]]], .10, "red", inset=.018, wh=.035)
    k.skin([[c[3], c[4], b[4], b[3]], [c[4], c[5], b[5], b[4]], [c[5], c[6], b[6], b[5]]], .10, "red", inset=.018, wh=.035)
    # the small grey panel in front, the triangle below it
    G, w1, w0, h = face(at(C, L, .66), C, 0); k.rect(G, -.30, .30, .04, .78, .145, "steel", cut=.05, h0=0, wh=.016); k.rect(G, -.20, .20, .15, .67, .150, "hole", cut=.03, h0=.05, low=False, wh=.004); [k.rect(G, -.17, .17, y, y + .09, .165, "gun", h0=.05, low=False, wh=.008) for y in (.20, .37, .54)]
    k.bolts(G, [(x, y) for x in (-.25, .25) for y in (.09, .73)], r=.022, h=.16); warn(k, B.Frame(G(.47, -h + .46, .10), G.u, G.v, G.n), .26, h=.035, low=True)
    G, w0, w1, h = face(at(C, L, .70), C, 4); vent(k, G, -.34, .34, -.45, .35, 6, h=.12, w=.08, low=False); k.bolts(G, [(s * (w0 - .12), -h * .85 if z else h * .85) for s in (1, -1) for z in (0, 1)], r=.04, h=.12)
    for i in (2, 6): G, w0, w1, h = face(b, C, i); k.bolts(G, [(s * .30, h - .14) for s in (1, -1)] + [(s * .60, -h + .14) for s in (1, -1)], r=.045, h=.13)
    k.tube((0, -.58, 0), (0, .58, 0), .44, "steel", n=14, wh=.03)
    # the foot, as the Gorilla's: the shell runs on down to a dark sole and leaves a pointed arch in front for the toe
    S0, S1 = O(-3.05, 1.095, -1.10, -.94, .94, .16), O(-3.24, 1.11, -1.115, -.955, .955, .16); q = lambda R, i, j, f: R[i].lerp(R[j], f)
    k.skin([[S0[i], S0[(i + 1) % 8], S1[(i + 1) % 8], S1[i]] for i in range(1, 7)] + [[S0[7], S0[0], S1[0], S1[7]], [S0[0], q(S0, 0, 1, .12), q(S1, 0, 1, .12), S1[0]], [q(S0, 0, 1, .88), S0[1], S1[1], q(S1, 0, 1, .88)]], .13, "gun", inset=.0, wh=.025)


def toe(k):
    """the Gorilla's wedge, short: a ridge that falls to a blunt tip, yellow and black stripes on both slopes"""
    k.group("toe", mirror=True); k.mid = V((.1, 0, .3)); S = lambda x, w, z1, w2, z2: [V((x, y, z)) for y, z in ((-w, .05), (w, .05), (w * .97, z1), (w2, z2), (-w2, z2), (-w * .97, z1))]
    r = [S(-.32, .60, .24, .10, 1.06), S(.16, .60, .22, .10, .92), S(.60, .36, .12, .10, .24)]; k.loft(r, "black", cap0=False, wh=.028, fold=0); a, b = r[1], r[2]
    for s in (1, -1):
        p, q, u, w = (V((x.x, s * x.y, x.z)) for x in (a[2], a[3], b[3], b[2])); n = (q - p).cross(w - p).normalized(); n = np.array(n if n.z > 0 else -n); p, q, u, w = (np.array(x) for x in (p, q, u, w))
        def on(e, f): e, f = e[..., None], f[..., None]; o = (p * (1 - e) + w * e) * (1 - f) + (q * (1 - e) + u * e) * f; return o, np.broadcast_to(n, o.shape)
        L = np.linspace(0, 1, 13); sheet(k, lambda U, W: on(-.55 + 1.52 * U, .03 + .94 * W), [0, .5, 1], [0, .5, 1], .045, "black", h0=-.02, fine=(L, L), wh=.01)
        sheet(k, lambda U, W: on(-.50 + 1.40 * U, .10 + .80 * W), [0, 1], [0, 1], .056, "stripe", h0=0, low=False, fine=(L, L), wh=.004)
    k.loft([[V((x, y, z)) for x, y in ((.52, -.39), (.70, -.32), (.70, .32), (.52, .39))] for z in (.05, .17)], "steel", wh=.02)


def flosse(k, o, d, L, w0, w1):
    """a blade from o along d, broad side to the front, the tip cut at a slant with the upper corner the longer"""
    d = V(d).normalized(); n = V((1, .1, .1)); n = (n - d * n.dot(d)).normalized(); b = d.cross(n); o = V(o); klinge(k, [o - b * w0 / 2, o + b * w0 / 2, o + d * L * .82 + b * w1 / 2, o + d * L - b * w1 / 2], .34, .74)


def oberarm(k):
    """the cap over the shoulder and, out from under it, the arm: thick high up, narrow at the elbow, whose ball it encloses (elbow at .55, .86, -2.80; the arm bends forward, so the mouth is cut higher in front)"""
    k.group("oberarm"); k.mid = V((.15, .35, -.9)); S = OBERARM; vz = S.vz; kern(k, S, E8, [0, vz(-.55), vz(-1.0), vz(-1.6), vz(-2.35)], .06)
    for t0, t1 in ((-86, 86), (94, 266)): rohr(k, S, t0, t1, .08, lambda t: -.26 + 0 * t, lambda t: -2.77 + .14 * np.cos(np.radians(t)), us=6, vs=(0, .15, .32, .52, .76, 1), h0=-.012, wh=.03)
    for t in (62, 118, 242, 298): k.bolts(VF(rahmen(S, vz(-2.39), t, .08)), [(0, 0)], r=.030, h=.028)
    k.tube((0, -.50, 0), (0, .10, 0), .34, "gun", n=12, cap1=False, wh=.02)
    # the cap: red over the front, the outside and the back, dark towards the hull
    K = KAPPE; z = K.vz; kern(k, K, np.arange(12) * 30, [0, z(.62), z(.40), z(.05), z(-.25), z(-.40)], .05)
    for t0, t1 in ((-46, 88), (92, 226)): schale(k, K, z(.655), z(-.465), t0, t1, .09, us=5, vs=(0, .18, .42, .72, 1), h0=-.04, wh=.04)
    k.loft([[V((x * q - .02, y * q + .14, zz)) for x, y in ((.44, -.20), (.44, .26), (.24, .44), (-.24, .44), (-.44, .26), (-.44, -.20), (-.24, -.38), (.24, -.38))] for q, zz in ((1, .58), (1, .74), (.86, .80))], "red", cap0=False, wh=.04, fold=1.2)
    schale(k, K, z(.42), z(-.42), 232, 308, .05, "gun", us=2, vs=(0, .5, 1), h0=-.04, wh=.02); [schale(k, K, z(q), z(q - .10), 240, 300, .08, "steel", us=2, vs=(0, 1), h0=0, low=False, n=4, wh=.012) for q in (.24, .06, -.12)]
    for t in (-30, 55, 125, 210):
        for q in (.36, -.34): k.bolts(VF(rahmen(K, z(q), t, .09)), [(0, 0)], r=.038, h=.032)
    # the great blade stands behind on the cap
    k.loft([[V((x, y, z_)) for x, y in ((-.40, .34), (-.40, .80), (-.86, .80), (-.86, .42))] for z_ in (-.40, .0)], "gun", wh=.03); flosse(k, (-.78, .66, -.20), (-.30, 1.42, 1.42), 2.55, .26, .78)


def unterarm(k):
    """thickest just below the elbow, narrow at the wrist; its rounded head goes into the upper arm's mouth"""
    k.group("unterarm"); k.mid = V((.04, .2, -1.4)); S = UNTERARM; vz = S.vz; kern(k, S, E8, [0, vz(-.40), vz(-.86), vz(-1.4), vz(-2.0), 1], .05)
    for t0, t1 in ((-86, 86), (94, 266)): rohr(k, S, t0, t1, .07, lambda t: -.17 - .04 * np.cos(np.radians(t)), lambda t: -2.33 + 0 * t, us=6, vs=(0, .10, .23, .42, .68, 1), h0=-.04, wh=.028)
    for t in (62, 118, 242, 298): k.bolts(VF(rahmen(S, vz(-2.12), t, .07)), [(0, 0)], r=.026, h=.026)
    q = lambda n: [rund(.12, .315, n), rund(.24, .235, n), rund(.315, .11, n), rund(.335, 0, n), rund(.31, -.14, n), rund(.24, -.26, n)]; k.loft(q(10), "gun", cap1=False, high=False); k.loft(q(32), "gun", cap1=False, low=False, wh=.02, soft=lambda i, j: True, fold=0)
    k.loft([[V((x, y, z)) for x, y in ((-.18, .24), (-.18, .56), (-.66, .54), (-.66, .26))] for z in (-1.02, -.66)], "gun", wh=.025); flosse(k, (-.60, .42, -.84), (-.30, 1.1, .72), 1.45, .18, .46)


def hand(k):
    """a gripping tool: one short curved red palm outside, one thumb against it inside, dark metal only at the joint and on the two faces that grip"""
    k.group("hand"); k.mid = V((0, 0, -.5)); R12 = np.arange(12) * 30.; z, d = HAND.vz, DAUMEN.vz
    k.loft([rund(.20, .30, 10), rund(.225, .02, 10), rund(.19, -.16, 10)], "gun", cap0=False, cap1=False, wh=.02)
    kern(k, HAND, R12, [0, z(-.17), z(-.38), z(-.68), z(-.92), 1], 0, "red"); kern(k, DAUMEN, E8, [0, d(-.28), d(-.55), d(-.76), 1], 0, "red")
    schale(k, HAND, z(-.36), z(-.95), 214, 326, .022, "gun", us=3, vs=(0, .5, 1), h0=-.02, wh=.01); [schale(k, HAND, z(q), z(q - .055), 220, 320, .045, "steel", us=2, vs=(0, 1), h0=0, low=False, wh=.008) for q in (-.46, -.60, -.74, -.88)]
    schale(k, DAUMEN, d(-.34), d(-.69), 40, 140, .020, "gun", us=2, vs=(0, .5, 1), h0=-.02, wh=.01); [schale(k, DAUMEN, d(q), d(q - .05), 48, 132, .042, "steel", us=2, vs=(0, 1), h0=0, low=False, wh=.008) for q in (-.42, -.54)]
    for x in (-.17, .17): k.bolts(VF(rahmen(HAND, z(-.42), 90 - x * 130, 0)), [(0, 0)], r=.034, h=.03)


def build(k):
    k.stripe = ((1, -.55, -.6), .27); pelvis(k); thigh(k); shin(k); toe(k); oberarm(k); unterarm(k); hand(k); k.group("dreieck"); k.mid = V((0, 0, -1)); warn(k, B.Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), .36, h=.030, h0=-.07)


main("walker-proto-limbs-hand", "hand-laeufer/glieder", build, edge=.040, ao=.38, ext=.14, dist=.30)
