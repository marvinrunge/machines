"""Commander 5, hull (body, hip, head) by hand after its approved drawing (user 2026-12-22: to compare with the generated one). -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, teile as T, teile_mehr as M
from c5_farbe import FINISH
from mathutils import Vector
NAME = "administrator-5-commander-hand-2"; OUT = "C:/Projekte/machines/renders/hd-parts/c5rumpf/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]


def plane(p, q, r, out):
    """a frame on the plane through three points in which (a, b) are simply (y, z)"""
    p, q, r = map(Vector, (p, q, r)); n = (q - p).cross(r - p); f = lambda y, z: Vector((p.x - (n.y * (y - p.y) + n.z * (z - p.z)) / n.x, y, z)); o = f(0, 0); return B.Frame(o, f(1, 0) - o, f(0, 1) - o, out)


if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.group("body", place=(-.13, 0, 1.44))
    R0, R1, R2, R3 = (-.72, .83, .71), (-.66, 2.50, -.26), (-.66, 1.42, -.69), (-.66, .30, -1.08); F0, F1, F2, F3, F4 = (.76, .66, -1.1), (.76, 1.46, -.69), (.76, 2.51, -.26), (.95, 2.62, .63), (.95, 1.52, 1.10); Tq, N = (.43, .82, .72), (1.20, .10, .34)
    half = [R0, R1, R2, R3, F0, F1, F2, F3, F4, Tq, N]; n = len(half); P = half + [(x, -y, z) for x, y, z in half]; r0, r1, r2, r3, f0, f1, f2, f3, f4, t, nn = range(n)
    H = [(nn, f0, f4), (f0, f3, f4), (f0, f1, f3), (f1, f2, f3), (nn, f4, t), (t, f4, r0), (r0, f4, f3), (r0, f3, r1), (r1, f3, f2), (r1, f2, f1, r2), (r2, f1, f0, r3)]
    k.solid(P, H + [tuple(i + n for i in reversed(f)) for f in H] + [(nn, nn + n, f0 + n, f0), (nn, t, t + n, nn + n), (t, r0, r0 + n, t + n), (r3, f0, f0 + n, r3 + n), (r0, r1, r2, r3, r3 + n, r2 + n, r1 + n, r0 + n)], "black", wl=.035, wh=.04)
    m = lambda p, s: (p[0], s * p[1], p[2]); k.mid = Vector((.1, 0, 0))
    for s in (1, -1):
        one, two = ("yellow", "red") if s > 0 else ("red", "yellow")      # the machine's right half wears the second colour, as the original
        q = lambda L: [(s * a, b) for a, b in L]; FA = plane(m(N, s), m(F0, s), m(F4, s), (1, 0, 0)); FB = plane(m(F0, s), m(F3, s), m(F4, s), (1, 0, 0))
        # cheek and flank: one plate folded round the corner, on it one flame from the eye outwards; above it brow and shoulder in one
        fa = lambda L: [FA(s * a, b) for a, b in L]; fb = lambda L: [FB(s * a, b) for a, b in L]; J = lambda z: (.66 + .3909 * (z + 1.1), z)
        k.skin([fa([(.17, .27), (.28, -.04), (.50, -.40), J(-.40), J(.39), (.92, .45), (.45, .40)]), fb([J(-.40), (1.30, -.47), (1.83, -.04), (1.83, .27), J(.39)])], .045, one, inset=.012, out=(1, 0, 0), wh=.018)
        k.skin([fa([(.20, .34), (.45, .42), (.92, .47), J(.41), J(1.0)]), fb([J(.41), (1.83, .29), (1.83, .90), J(1.0)])], .075, one, inset=.012, out=(1, 0, 0), wh=.022)
        T.grille(k, FA, s * .62, .0, .36, bars=5, h=.17, sx=.52)
        k.plate(FB, q(M.curve([(1.25, .345), (1.98, .12), (1.30, -.40), (1.60, .04)])), .062, two, h0=0, low=False, wh=.006); k.plate(FA, q(M.curve([(.80, .39), (1.24, .16), (.98, -.32), (1.09, .12)])), .062, two, h0=0, low=False, wh=.006)
        k.bolts(FA, q([(.84, -.32)]), r=.022, h=.085); k.bolts(FB, q([(1.72, .36), (1.58, .94), (1.72, .02), (1.30, -.40)]), r=.022, h=.085)
        for i in range(4): k.plate(FB, q([(1.90, .72 - i * .17), (2.36, .56 - i * .17), (2.36, .48 - i * .17), (1.90, .63 - i * .17)]), .07, "gun", wh=.014, low=False)
        # the shoulder's whole top is one folded plate; dark ones below and beside the head; the back is one plate from side to side
        k.skin([[m(p, s) for p in c] for c in ((R0, F4, F3), (R0, F3, R1), (Tq, F4, R0))], .045, one, inset=.022, wh=.022)
        k.panel([m(p, s) for p in (N, F4, Tq)], "black", inset=.02, h=.03, wh=.015); k.skin([[m(p, s) for p in (R1, F2, F3)], [m(p, s) for p in (R2, R1, F2, F1)]], .03, "black", inset=.025, wh=.015)
        Q = plane(m(R1, s), m(R2, s), m(R0, s), (-1, 0, 0)); k.plate(Q, q([(.02, .67), (.82, .67), (2.38, -.26), (1.45, -.64), (1.02, -.48), (.02, -.48)]), .05, one, wh=.022)
        k.plate(Q, q(M.curve([(.88, .46), (1.78, .02), (1.20, -.52), (1.36, .06)])), .066, two, h0=0, low=False, wh=.006); T.grille(k, Q, s * .66, -.02, .36, bars=5, h=.17, sx=.52); k.bolts(Q, q([(.82, .52), (1.45, .14), (1.45, -.50), (2.1, -.26), (.40, -.37)]), r=.024, h=.08)
        # the mouth's two grilles
        G = B.Frame((.978, 0, -.72), (0, 1, 0), (.12, 0, 1), (1, 0, 0)); T.slats(k, G, *sorted((s * .17, s * .66)), -.20, .19, 5, h=.075, mat="steel", low=False)
        W = B.Frame((-.70, 0, -.68), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); T.slats(k, W, *sorted((s * .12, s * .56)), -.13, .11, 4, h=.09, mat="steel", low=False)
    box = lambda x, w0, w1, w2: [(x + .055, w0, -.43), (x, w1, -.93), (x - .015, w2, -1.03), (x - .015, -w2, -1.03), (x, -w1, -.93), (x + .055, -w0, -.43)]
    k.loft([box(.62, .90, .84, .66), box(.925, .86, .80, .62)], "gun", cap0=False, wl=.02, wh=.03); G = B.Frame((.982, 0, -.72), (0, 1, 0), (.12, 0, 1), (1, 0, 0)); k.rect(G, -.09, .09, -.27, .25, .10, "red", wh=.02)
    for a0, a1, b0, b1 in ((-.76, .76, .21, .27), (-.70, .70, -.27, -.21), (-.76, -.68, -.22, .22), (.68, .76, -.22, .22)): k.rect(G, a0, a1, b0, b1, .08, "gun", wh=.018, low=False)
    k.plate(W, [(-.70, .17), (.70, .17), (.60, -.20), (-.60, -.20)], .05, "gun", wh=.02); k.rect(W, -.07, .07, -.18, .15, .10, "gun", wh=.02, low=False)
    # light bars in the collar, a slotted spine on the back
    C = B.Frame((1.20, 0, .34), (0, 1, 0), Vector((-.77, 0, .38)).normalized(), (1, 0, 1)); k.plate(C, [(-.10, .02), (.10, .02), (.16, .30), (-.16, .30)], .03, "steel", wh=.01, low=False)
    for i in range(3): k.rect(C, -.085 - i * .012, .085 + i * .012, .05 + i * .085, .095 + i * .085, .055, "lamp", h0=0, wh=.01, low=False)
    Z = B.Frame((-.71, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0))
    for i in range(4): k.rect(Z, -.12, .12, .12 + i * .10, .175 + i * .10, .085, "gun", wh=.012, low=False)

    k.group("hip", mirror=True); a, b = (.72, 1.0, .36), (.72, .92, .24); c, d = (-1.30, .16, .36), (.01, .10, -.62); k.hull([p for v in (a, b, c, d, (-1.22, .12, .26)) for p in (v, m(v, -1))], "black", wl=.03, wh=.035)
    e = (-1.22, .12, .26); k.skin([[b, m(b, -1), m(d, -1), d], [b, d, e], [m(p, -1) for p in (b, d, e)]], .04, "red", inset=.022, wh=.022); W = plane(b, m(b, -1), d, (1, 0, 0)); k.rect(W, -.17, .17, -.12, .10, .07, "gun", cut=.04, wh=.015); k.rect(W, -.10, .10, -.06, .04, .085, "red", wh=.012, low=False)
    k.tube((-.05, 0, .30), (-.05, 0, .44), .62, "gun", n=20, r2=.56, wh=.02)

    k.group("head", place=(-.08, .01, 2.14)); B1, C1, S, S_, A1 = (.45, .86, -.04), (.72, .36, 1.30), (.07, .97, 1.15), (-.07, .97, 1.15), (0, .10, 1.86); bk = lambda p: (-p[0], p[1], p[2])
    k.hull([w(m(p, s)) for p in (B1, C1, S, A1, (.74, 0, 1.42), (0, 0, 1.89)) for s in (1, -1) for w in (lambda v: v, bk)], "black", wl=.02, wh=.03)
    k.mid = Vector((0, 0, .8))
    F_, K_ = [plane(w(B1), w(m(B1, -1)), w(C1), w((1, 0, 0))) for w in (lambda v: v, bk)]; top = (0, 0, 1.89); CW = lambda w, s: w(m(C1, s)); AP = lambda w: w((.74, 0, 1.42)); band = []
    for F, w in ((F_, lambda v: v), (K_, bk)): band += [[F(.36, -.02), CW(w, 1), AP(w), CW(w, -1), F(-.36, -.02)], [AP(w), CW(w, 1), m(A1, 1), top], [AP(w), CW(w, -1), m(A1, -1), top]]
    k.skin(band, .055, "yellow", inset=.012, wh=.022, fold=0)
    for s in (1, -1):
        k.skin([[m(p, s) for p in (C1, S, A1)], [m(p, s) for p in (S, S_, A1)], [m(p, s) for p in (S_, bk(C1), A1)]], .04, "black", inset=.014, wh=.02, fold=0)
        for F, w, S0 in ((F_, lambda v: v, S), (K_, bk, S_)): k.skin([[F(s * .36, -.02), w(m(B1, s)), CW(w, s)], [w(m(B1, s)), CW(w, s), m(S0, s)]], .05, "red", inset=.028, wh=.022); k.bolts(F, [(s * .30, .08), (s * .29, 1.12), (s * .74, .08)], r=.026, h=.08)
    for s in (1, -1):
        # the black buttress under the antenna, the antenna
        a, b, c, t_ = (.42, .84, -.04), (-.44, .84, -.04), (-.20, 1.32, -.04), (-.02, 1.02, 1.16); c2 = (.10, 1.32, -.04); k.hull([m(p, s) for p in (a, b, c, c2, t_, (-.02, .92, 1.16))], "gun", wl=.02, wh=.025); k.panel([m(p, s) for p in (c, c2, t_)], "black", inset=.05, h=.03, wh=.012, out=(0, s, 0))
        for i in range(3): k.box((-.12, min(s * 1.12, s * (1.30 - i * .06)), .12 + i * .15), (.04, max(s * 1.12, s * (1.30 - i * .06)), .18 + i * .15), "steel", low=False, wh=.012)
        k.tube(m((-.06, 1.00, .98), s), m((-.06, 1.09, 1.22), s), .085, "gun", n=8, r2=.065, wh=.012)
        X = [m(p, s) for p in ((.015, 1.06, 1.10), (-.15, 1.09, 1.12), (-.88, 1.53, 3.76), (.0, 1.36, 2.71))]; M.blade(k, X, th=.06, mat="yellow" if s > 0 else "red", inlay="black")
    k.run(int(A[0]), ext=.09, dist=.20, ao=.40, edge=.045)
B.paint(NAME, OUT, **FINISH)
B.preview(NAME, OUT, [("hip", [(0, 0, 0)]), ("body", [(-.13, 0, 1.44)]), ("head", [(-.08, .01, 2.14)])], OUT + "sicht.png", [(35, 25), (215, 25), (0, 0), (90, 0)], size=900)
