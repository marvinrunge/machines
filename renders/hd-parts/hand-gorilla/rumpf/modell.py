"""The Gorilla's trunk (node head) by hand: one great curved shell from the wedge in front over the shoulders into the back, its edge an S round the dark flanks with their glowing bars;
behind it the ribbed spine, two curved shoulder blades, the exhaust. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-gorilla")
from gteile import *
H = [(.06, 0, 7.05), (3.57, 0, 3.82), (4.25, 0, .09), (-3.47, 0, 3.95), (-4.10, 0, .09)] + [(x, s * y, z) for x, y, z in ((.03, 3.90, 5.31), (2.01, 4.05, 1.30), (-1.98, 4.05, 1.31)) for s in (1, -1)]
S = Trunk(H, 3.9, .12); low_z = lambda y: .10 + .302 * np.abs(y)
inter = lambda x, t: np.interp(x, [a for a, _ in t], [b for _, b in t])


def smooth(t, n=240):
    """a soft line through the points"""
    x = np.linspace(t[0][0], t[-1][0], n); y = inter(x, t); w = np.hanning(33); w /= w.sum(); z = np.r_[2 * y[0] - y[16:0:-1], y, 2 * y[-1] - y[-2:-18:-1]]; return list(zip(x, np.convolve(z, w, "valid")))


EDGE = smooth([(0, 3.55), (.05, 3.40), (.095, 2.55), (.14, 1.98), (.19, 1.95), (.245, 2.55), (.30, 3.35), (.36, 3.72), (.80, 3.72), (.90, 3.45), (1, 2.75)])      # half the shell's width, from the wedge's lower edge over the top to behind
HOOD = smooth([(0, 4.25), (1.2, 4.15), (2.4, 4.10), (3.8, 4.45)])      # the height where it ends behind
edge = lambda v: inter(v, EDGE)


def patch(lo, hi, y):
    """P(u, v) of a plate between two lines of angles lo(y), hi(y); y(u, v)"""
    def P(U, W): Y = y(U, W); a, b = lo(np.abs(Y)), hi(np.abs(Y)); p = S.at(Y, a + (b - a) * W); return p, S.nor(p)
    return P


def body(k):
    ys = [-3.86, -3.4, -2.6, -1.7, -.85, 0, .85, 1.7, 2.6, 3.4, 3.86]; th = [-29, -20, -8, 5, 18, 32, 47, 62, 78, 92, 108, 125, 142, 158, 172, 185, 197, 208, 250, 290]; n = len(th)
    def rings(ys, th):
        R = S.at(np.array(ys)[:, None], np.array(th)[None]); a, t = np.abs(R[..., 1]), np.array(th)[None]; w = np.where((a < 3.5) & (t > 40) & (t < 146) | (a < 1.75) & (t > -26) & (t < 146), .22, 0)[..., None]; R = R - S.nor(R) * w      # under the shell it lies deeper, or it would come through in the hollows
        c = R[0].mean(0); return [[V(p) for p in c + (R[0] - c) * .93 + [0, -.13, 0]]] + [[V(p) for p in r] for r in R] + [[V(p) for p in c * [1, -1, 1] + (R[-1] - c * [1, -1, 1]) * .93 + [0, .13, 0]]]
    cover = lambda y, t: abs(y) < 3.3 and 45 < t < 150 or abs(y) < 1.5 and -22 < t < 150; Y = [-4] + ys + [4]
    k.loft(rings(ys, th), "black", hide=[i * n + j for i in range(len(Y) - 1) for j in range(n) if all(cover(y, t) for y in Y[i:i + 2] for t in (th[j], th[(j + 1) % n]))], high=False)
    k.loft(rings(dense(ys, 3), dense(th + [331], 3)[:-1]), "black", low=False, soft=lambda i, j: True, fold=0, wh=.02)


def shell(k):
    y = np.linspace(0, 3.99, 80); lo, hi = S.th(y, low_z(y) + .24), S.th(y, inter(y, HOOD), back=True); P = patch(lambda q: np.interp(q, y, lo), lambda q: np.interp(q, y, hi), lambda U, W: U * edge(W))
    us = [-1, -.84, -.6, -.38, -.18, 0, .18, .38, .6, .84, 1]; vs = [0, .045, .085, .12, .155, .19, .225, .265, .305, .35, .41, .48, .55, .605, .64, .675, .715, .76, .82, .88, .94, 1]; g = [-.86, .86]
    sheet(k, P, us, vs, .13, "red", h0=-.12, fine=(with_groove(dense(us, 6), g, .012), dense(vs, 6)), lift=lambda U, W: groove(U, g, .012, .075) * np.clip(np.minimum(W - .03, .97 - W) / .01, 0, 1), wh=.035)
    def fr(u, v): Y = u * edge(v); a, b = np.interp(abs(Y), y, lo), np.interp(abs(Y), y, hi); return S.frame(Y, a + (b - a) * v)
    for s in (1, -1):
        for v in (.03, .10, .17, .24, .30, .36, .80, .90, .97): k.bolts(fr(s * .935, v), [(0, 0)], r=.055, h=.17)
        for u in (.25, .6): k.bolts(fr(s * u, .972), [(0, 0)], r=.055, h=.17)
        F = S.frame(s * 1.18, S.th(1.18, 5.05)); F = B.Frame(F.o + F.n * .10, F.u, F.v, F.n); vent(k, F, -.36, .36, -.42, .42, 5, h=.075)      # the chest's vents, both let into the shell alike
        F = S.frame(s * 1.62, S.th(1.62, 2.30)); [k.rect(F, -.17, .17, b - .035, b + .035, .145, "hole", h0=.10, cut=.02, low=False, wh=.004) for b in (-.08, .08)]


def flanks(k):
    """the glowing bars in the dark, between ribs"""
    for s in (1, -1):
        for back, rows, y1 in ((False, ((3.02, 2.80), (2.44, 2.42), (1.88, 2.66)), 3.80), (True, ((2.72, 2.95), (2.18, 2.62)), 3.80)):
            for i, (z, y_) in enumerate(rows):
                def bar(zc, w, ya, h, mat):
                    def P(U, W): Y = ya + (y1 - ya) * U; Z = zc + w * (2 * W - 1) * np.sqrt(np.clip(1 - (1 - np.clip(U / .10, 0, 1)) ** 2, .05, 1)); p = S.at(s * Y, S.th(Y, Z, back)); return p, S.nor(p)
                    sheet(k, P, [0, 1], [0, 1], h, mat, h0=0, low=False, fine=(np.r_[0, .02, .05, .1, np.linspace(.15, 1, 14)], np.linspace(0, 1, 5)), wh=.02)
                bar(z, .135, y_, .055, "lamp"); bar(z - .28, .05, y_ - .10, .10, "gun")
                if not i: bar(z + .28, .05, y_ + .05, .10, "gun")


def back(k):
    y = np.linspace(.6, 3.99, 60); a, b = S.th(y, inter(y, smooth([(.6, 1.55), (1.7, 1.75), (2.5, 2.75), (3.2, 3.25), (4, 3.35)])), True), S.th(y, inter(y, smooth([(.6, 3.10), (1.8, 3.35), (3, 3.75), (4, 3.95)])), True)
    c, d = S.th(y, low_z(y) + .22, True), S.th(y, low_z(y) + np.interp(y, [1.9, 2.3, 3, 4], [.30, .62, .78, .80]), True); of = lambda q: (lambda x: np.interp(x, y, q))
    for s in (1, -1):
        # the shoulder blade, a calm red field; the red lobe low on the flank
        sheet(k, patch(of(a), of(b), lambda U, W: s * (.74 + 2.66 * U)), [0, .2, .4, .6, .8, 1], [0, .33, .67, 1], .11, "red", wh=.03, fine=(dense(np.linspace(0, 1, 6), 6), dense([0, .33, .67, 1], 6)))
        for u, w in ((.93, 1.78), (.93, 2.95), (3.22, 3.36), (3.22, 3.62), (1.9, 3.20)): k.bolts(S.frame(s * u, S.th(u, w, True)), [(0, 0)], r=.05, h=.15)
        sheet(k, patch(of(c), of(d), lambda U, W: s * (1.95 + 1.78 * U)), [0, .33, .67, 1], [0, 1], .09, "red", wh=.03)
        # a louvre between hood and blade
        F = S.frame(s * 1.42, S.th(1.42, 3.72, True)); vent(k, F, -.56, .56, -.15, .15, 3, h=.09, w=.07, low=False)
        for i in range(2): F = S.frame(s * 1.25, S.th(1.25, 1.22 - .24 * i, True)); k.rect(F, -.34, .34, -.05, .05, .07, "steel", cut=.03, h0=0, low=False, wh=.012)
    # the ribbed spine between two rails, out of the hood into the exhaust
    zs = np.linspace(4.42, 1.58, 11); n = 10; rings = []; q = S.at(np.zeros(11), S.th(np.zeros(11), zs, True))
    def ring(p, d, r): u = V((0, 1, 0)); w = d.cross(u).normalized(); return [p + u * math.cos(2 * math.pi * i / n) * r + w * math.sin(2 * math.pi * i / n) * r * .85 for i in range(n)]
    for i in range(10): a_, b_ = V(q[i]) + V((.10, 0, 0)), V(q[i + 1]) + V((.10, 0, 0)); rings += [ring(a_.lerp(b_, t), (b_ - a_).normalized(), r) for t, r in ((.02, .33), (.20, .44), (.72, .44), (.90, .33))]
    k.loft(rings, "steel", cap0=False, cap1=False, hide=[i * n + j for i in range(len(rings) - 1) for j in range(n) if (rings[i][j] + rings[i][(j + 1) % n]).x / 2 > sum(p.x for p in rings[i]) / n + .05], wh=.02, soft=lambda i, j: i // n == j // n)
    for s in (1, -1):
        def P(U, W): Y = .53 + .10 * U; p = S.at(s * Y, S.th(Y, 1.5 + 2.7 * W, True)); return p, S.nor(p)
        sheet(k, P, [0, 1], [0, .33, .67, 1], .14, "gun", wh=.02)
    F = S.frame(0, float(S.th(0, .98, True))); r = lambda q, h: [F(math.cos(math.pi / 8 + i * math.pi / 4) * q * 1.18, math.sin(math.pi / 8 + i * math.pi / 4) * q, h) for i in range(8)]
    k.loft([r(.70, -.25), r(.70, .16), r(.62, .24), r(.50, .24), r(.44, .02)], "steel", cap0=False, cap1=False, wh=.02); k.loft([r(.50, -.2), r(.50, .04)], "hole", cap0=False, wh=.004)
    for i in range(4): b_ = -.30 + i * .20; k.rect(F, -.50, .50, b_ - .05, b_ + .05, .14, "gun", h0=0, low=False, wh=.015)


def mounts(k):
    """the launchers' seats: a low round socket in the saddle; closed and tidy without a gun; the eye box's collar in the wedge"""
    for s in (1, -1):
        c = V((.03, s * 2.85, 0)); g = lambda r, z, q=20: [c + V((math.cos(2 * math.pi * i / q) * r, math.sin(2 * math.pi * i / q) * r, z)) for i in range(q)]
        k.loft([g(.86, 5.0), g(.86, 5.50), g(.78, 5.58), g(.52, 5.58), g(.48, 5.50)], "gun", cap0=False, wh=.02, low=False); k.loft([g(.86, 5.05, 12), g(.86, 5.52, 12), g(.78, 5.58, 12)], "gun", cap0=False, high=False)
        for i in range(8): t = i * math.pi / 4 + .3; k.bolts(B.Frame(c + V((math.cos(t) * .65, math.sin(t) * .65, 5.58)), (1, 0, 0), (0, 1, 0), (0, 0, 1)), [(0, 0)], r=.05, h=.04)
    # a dark curved cheek plate round the eye box, laid on the shell
    def P(U, W): Y = 1.02 * U * (1 - .16 * W); p = S.at(Y, S.th(np.abs(Y), (.35 + .30 * np.abs(Y)) * (1 - W) + 1.74 * W)); return p, S.nor(p)
    sheet(k, P, [-1, -.5, 0, .5, 1], [0, .5, 1], .17, "gun", h0=0, wh=.03); F = S.frame(0, float(S.th(0, 1.16))); k.rect(F, -.78, .78, -.27, .27, .21, "hole", h0=.1, cut=.03, low=False, wh=.005)
    for a in (-.88, .88):
        for z in (.86, 1.56): k.bolts(S.frame(a * (1 - .10 * (z > 1)), float(S.th(abs(a), z))), [(0, 0)], r=.045, h=.21)


def build(k):
    k.group("trunk", mirror=True); k.mid = V((0, 0, 2.6)); body(k); shell(k); flanks(k); back(k); mounts(k)


main("aggressor-5-ninja-hand", "hand-gorilla/rumpf", build, edge=.055, ao=.50, ext=.20, dist=.40)
