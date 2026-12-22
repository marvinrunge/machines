"""Commander 5, the hover box with its knee and flaps (right side, l_hv = flip) by hand after its approved drawing. -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, teile as T, teile_mehr as M
from c5_farbe import FINISH
from mathutils import Vector
NAME = "administrator-5-commander-hand-2-hv"; OUT = "C:/Projekte/machines/renders/hd-parts/c5duese/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((1, 1, 1), .36); k.group("hv")
    k.loft([[(1.16, .72, -2.06), (1.16, 2.66, -2.06), (-1.16, 2.66, -2.06), (-1.16, .72, -2.06)], [(.70, .80, -.04), (.70, 2.26, -.04), (-.70, 2.26, -.04), (-.70, .80, -.04)]], "black", wl=.05, wh=.055)
    # frames in which (a, b) are the machine's own (y, z) or (x, z)
    Fr = B.Frame((.691, 0, 0), (0, 1, 0), (-.2277, 0, 1), (1, 0, 0)); Re = B.Frame((-.691, 0, 0), (0, 1, 0), (.2277, 0, 1), (-1, 0, 0)); Ou = B.Frame((0, 2.252, 0), (1, 0, 0), (0, -.198, 1), (0, 1, 0)); In = B.Frame((0, .8016, 0), (1, 0, 0), (0, .0396, 1), (0, -1, 0)); Up = B.Frame((0, 0, -.04), (1, 0, 0), (0, 1, 0), (0, 0, 1)); Un = B.Frame((0, 0, -2.06), (1, 0, 0), (0, 1, 0), (0, 0, -1))
    # one red plate runs from the front round the outside to the back, one bar in the second colour all the way round the foot
    k.mid = Vector((0, 1.6, -1)); yo = lambda z: 2.252 - .198 * z; yi = lambda z: .8016 + .0396 * z; xo = lambda z: .691 - .2277 * z; c = lambda sx, y, z: (sx * xo(z), y(z), z); zt, zb = -.10, -1.68
    # front red with an oval grille over a dark swoosh, outside dark (the emblem's place) between red strips, back in the second colour
    k.plate(Fr, [(yi(-.1) + .03, zt), (yo(-.1) - .03, zt), (yo(-1.20) - .03, -1.20), (2.05, -.98), (1.74, -.87), (yi(-.87) + .03, -.87)], .06, "red", wh=.03); k.plate(Fr, [(yo(-1.65) - .03, -1.65), (1.84, -1.65), (1.84, -1.56), (2.10, -1.50), (yo(-1.40) - .03, -1.36)], .06, "red", wh=.022)
    k.plate(Ou, [(-xo(-.1) + .03, zt), (xo(-.1) - .03, zt), (xo(-1.66) - .03, -1.66), (-xo(-1.66) + .03, -1.66)], .04, "black", wh=.03)
    for s in (1, -1): k.plate(Ou, [(s * (xo(-.42) - .06), -.42), (s * (xo(-.42) - .19), -.42), (s * (xo(-1.60) - .22), -1.60), (s * (xo(-1.60) - .06), -1.60)], .07, "red", wh=.018)
    k.plate(Re, [(yi(-.1) + .03, zt), (yo(-.1) - .03, zt), (yo(-1.66) - .03, -1.66), (yi(-1.66) + .03, -1.66)], .05, "yellow", wh=.03)
    k.skin([[c(*p, -1.70), c(*q, -1.70), c(*q, -2.05), c(*p, -2.05)] for p, q in (((1, yi), (1, yo)), ((1, yo), (-1, yo)), ((-1, yo), (-1, yi)), ((-1, yi), (1, yi)))], .09, "black", inset=.018, wh=.028)
    T.grille(k, Fr, 1.53, -.59, .50, bars=5, h=.15, sx=.46)
    for i in range(3): k.rect(Fr, 1.36 + i * .14, 1.45 + i * .14, -.215, -.145, .10, "lamp", h0=.02, wh=.01, low=False)
    T.slats(k, Fr, .86, 1.70, -1.63, -.96, 6, h=.12, mat="yellow", low=True)
    k.bolts(Fr, [(.95, -.22), (2.14, -.22), (.92, -.79), (2.32, -1.10), (2.45, -1.90), (.90, -1.90)], r=.028, h=.105)
    # back: the flame; the fin stands on the plate
    k.plate(Re, M.curve([(1.02, -1.50), (.80, -1.10), (1.08, -.66), (1.08, -.98), (1.22, -1.04), (1.16, -.62), (1.50, -.26), (1.38, -.66), (1.50, -.90), (1.58, -.80), (1.62, -.62), (1.86, -1.24), (1.50, -1.54), (1.26, -1.64)]), .064, "red", h0=.02, wh=.006, low=False); k.plate(Re, M.curve([(1.16, -1.44), (1.04, -1.16), (1.36, -.92), (1.30, -1.12), (1.46, -1.40), (1.30, -1.54)]), .076, "yellow", h0=.03, wh=.006, low=False)
    k.bolts(Re, [(.94, -.25), (2.12, -.25), (.90, -.53), (2.20, -.53), (2.40, -1.56), (2.48, -1.90), (.86, -1.90)], r=.028, h=.10)
    T.lamp(k, Ou, -.17, .17, -.31, -.23, h=.09, frame="gun", w=.045); k.bolts(Ou, [(s * a, b) for s in (1, -1) for a, b in ((.55, -.21), (.66, -.57), (.88, -1.54), (.98, -1.92))], r=.028, h=.085)
    # inside: plates beside the knee, a dark one below it
    for s in (1, -1): k.plate(In, [(s * .69, -.14), (s * .71, -.14), (s * 1.05, -1.66), (s * .72, -1.66)], .045, "red", wh=.02)
    k.bolts(In, [(-.98, -1.90), (.98, -1.90)], r=.028, h=.105)
    k.plate(Up, [(-.65, 1.41), (.65, 1.41), (.65, 2.20), (-.65, 2.20)], .05, "red", wh=.025); k.rect(Un, -.98, .98, .88, 2.48, .02, "hole", wh=.004)
    for a0, a1, b0, b1 in ((-1.08, 1.08, .78, .92), (-1.08, 1.08, 2.44, 2.60), (-1.08, -.92, .78, 2.60), (.92, 1.08, .78, 2.60)): k.rect(Un, a0, a1, b0, b1, .08, "gun", wh=.02)
    # the knee: a dark block to the hip, its top framed in red
    K = [(.64, .90, -1.26), (.64, 1.39, .02), (.27, .54, .33), (.10, .14, -.50)]; k.hull([p for x, y, z in K for p in ((x, y, z), (-x, y, z))], "gun", wl=.035, wh=.04); a, b, c, d = K; w = lambda p: (-p[0], p[1], p[2])
    k.panel([b, c, w(c), w(b)], "black", inset=.025, h=.03, wh=.015)
    for f in (lambda p: p, w):
        k.panel([f(p) for p in (a, b, c, d)], "black", inset=.025, h=.035, bolts=.022, wh=.018); t = Vector(f(b)); u = Vector(f(c)); e = Vector((-.13 if f(b)[0] > 0 else .13, 0, 0)); n_ = Vector((0, .055, .09)); k.loft([[t, t + e, t + e + n_, t + n_], [u, u + e, u + e + n_, u + n_]], "red", wh=.018)
    U = B.Frame((0, .52, -.88), (1, 0, 0), Vector((0, -.76, .76)).normalized(), (0, -1, -1)); k.panel([a, d, w(d), w(a)], "black", inset=.025, h=.03, wh=.015)
    for i in range(5): x = -.30 + i * .15; k.rect(U, x - .035, x + .035, -.36, -.06, .075, "steel", wh=.012, low=False)
    # flaps: two in front, two outside, the fin at the back
    for q in (((1.17, .74, -2.05), (1.17, 1.66, -2.05), (.99, 1.48, -3.05), (.99, .99, -3.05)), ((1.17, 1.72, -2.05), (1.17, 2.64, -2.05), (.99, 2.48, -3.05), (.99, 1.99, -3.05)), ((-1.14, 2.66, -2.06), (-.03, 2.66, -2.06), (-.34, 3.07, -2.98), (-.90, 3.07, -2.98)), ((.03, 2.66, -2.06), (1.14, 2.66, -2.06), (.84, 3.07, -2.98), (.28, 3.07, -2.98)), ((-.80, 1.71, -.39), (-1.14, 1.72, -2.0), (-1.80, 2.32, -1.39), (-1.66, 2.31, -.56))): T.flap2(k, *q)
    k.run(int(A[0]), ext=.10, dist=.22, ao=.42, edge=.050)
B.paint(NAME, OUT, **FINISH)
B.preview(NAME, OUT, [("hv", [(0, 0, 0)])], OUT + "sicht.png", [(35, 25), (215, 25), (125, 20), (305, 10)], size=900)
