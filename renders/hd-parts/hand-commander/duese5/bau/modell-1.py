"""Commander 5, the hover box with its knee and flaps (right side, l_hv = flip) by hand after its approved drawing. -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, teile as T
from mathutils import Vector
NAME = "administrator-5-commander-hand-hv"; OUT = "C:/Projekte/machines/renders/hd-parts/c5duese/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((1, 1, 1), .27); k.group("hv")
    k.loft([[(1.16, .72, -2.06), (1.16, 2.66, -2.06), (-1.16, 2.66, -2.06), (-1.16, .72, -2.06)], [(.70, .80, -.04), (.70, 2.26, -.04), (-.70, 2.26, -.04), (-.70, .80, -.04)]], "black", wl=.05, wh=.055)
    # frames in which (a, b) are the machine's own (y, z) or (x, z)
    Fr = B.Frame((.691, 0, 0), (0, 1, 0), (-.2277, 0, 1), (1, 0, 0)); Re = B.Frame((-.691, 0, 0), (0, 1, 0), (.2277, 0, 1), (-1, 0, 0)); Ou = B.Frame((0, 2.252, 0), (1, 0, 0), (0, -.198, 1), (0, 1, 0)); In = B.Frame((0, .8016, 0), (1, 0, 0), (0, .0396, 1), (0, -1, 0)); Up = B.Frame((0, 0, -.04), (1, 0, 0), (0, 1, 0), (0, 0, 1)); Un = B.Frame((0, 0, -2.06), (1, 0, 0), (0, 1, 0), (0, 0, -1))
    # front: a big red plate that makes room for the grille on the inside, light slits, the base bar in the second colour
    k.plate(Fr, [(.86, -.13), (2.20, -.13), (2.50, -1.60), (1.98, -1.62), (1.74, -1.50), (1.74, -1.12), (1.48, -.88), (.83, -.88)], .06, "red", wh=.03); k.plate(Fr, [(.76, -2.02), (2.61, -2.02), (2.55, -1.70), (1.92, -1.72), (1.72, -1.80), (.77, -1.80)], .09, "yellow", wh=.028)
    k.rect(Fr, 1.02, 2.02, -.33, -.21, .085, "gun", cut=.03, wh=.014, low=False); k.rect(Fr, 1.07, 1.97, -.295, -.245, .10, "lamp", h0=.02, wh=.01, low=False); k.plate(Fr, [(1.86, -1.48), (2.38, -1.27), (2.38, -1.21), (1.86, -1.42)], .10, "lamp", h0=.02, wh=.01, low=False); k.plate(Fr, [(1.82, -1.52), (2.42, -1.29), (2.42, -1.18), (1.82, -1.41)], .08, "gun", wh=.012, low=False)
    T.slats(k, Fr, .90, 1.62, -1.70, -1.00, 6, h=.11, frame="gun", w=.07, low=True)
    for i in range(6): k.rect(Fr, .96, 1.06, -1.675 + i * .1167, -1.63 + i * .1167, .13, "lamp", h0=.04, wh=.008, low=False)
    k.bolts(Fr, [(.95, -.22), (2.12, -.22), (.92, -.79), (2.40, -1.50), (2.28, -.86), (2.45, -1.92), (.88, -1.92)], r=.028, h=.105)
    # back: bars above and below, between them the red plate with a flame; the fin stands on it
    k.plate(Re, [(.86, -.13), (2.20, -.13), (2.25, -.38), (.85, -.38)], .06, "yellow", wh=.025); k.plate(Re, [(.76, -2.02), (2.61, -2.02), (2.54, -1.70), (.77, -1.70)], .09, "yellow", wh=.028); k.plate(Re, [(.85, -.45), (2.27, -.45), (2.50, -1.63), (.80, -1.63)], .05, "red", wh=.028)
    k.plate(Re, [(.98, -1.52), (1.52, -1.54), (1.64, -1.22), (1.55, -.86), (1.44, -1.10), (1.36, -.90), (1.38, -.58), (1.16, -.82), (1.10, -1.08), (1.00, -.92), (.92, -1.22)], .064, "yellow", h0=.02, wh=.008, low=False); k.plate(Re, [(1.12, -1.45), (1.40, -1.46), (1.46, -1.24), (1.36, -1.30), (1.28, -1.08), (1.20, -1.26), (1.12, -1.20)], .078, "red", h0=.03, wh=.008, low=False)
    k.plate(Re, [(1.90, -1.50), (2.34, -1.50), (2.32, -1.16), (2.22, -1.28), (2.12, -.92), (2.02, -1.20), (1.92, -1.10)], .064, "yellow", h0=.02, wh=.008, low=False); k.bolts(Re, [(.94, -.25), (2.12, -.25), (.90, -.53), (2.20, -.53), (2.40, -1.56), (2.48, -1.90), (.86, -1.90)], r=.028, h=.10)
    # outside: a cap plate with a lamp, the big plate that carries the emblem, the base bar
    k.plate(Ou, [(-.64, -.13), (.64, -.13), (.71, -.42), (-.71, -.42)], .05, "red", wh=.025); k.plate(Ou, [(-.72, -.48), (.72, -.48), (.98, -1.63), (-.98, -1.63)], .035, "red", wh=.025); k.plate(Ou, [(-1.12, -2.02), (1.12, -2.02), (1.05, -1.70), (-1.05, -1.70)], .09, "yellow", wh=.028)
    T.lamp(k, Ou, -.17, .17, -.31, -.23, h=.09, frame="gun", w=.045); k.bolts(Ou, [(s * a, b) for s in (1, -1) for a, b in ((.55, -.21), (.66, -.57), (.88, -1.54), (.98, -1.92))], r=.028, h=.085)
    # inside: plates beside the knee, a dark one below it
    for s in (1, -1): k.plate(In, [(s * .70, -.16), (s * .74, -.16), (s * 1.02, -1.38), (s * .72, -1.38)], .045, "red", wh=.02)
    k.plate(In, [(-1.02, -1.44), (1.02, -1.44), (1.06, -1.66), (-1.06, -1.66)], .045, "gun", wh=.02); k.plate(In, [(-1.12, -2.02), (1.12, -2.02), (1.05, -1.73), (-1.05, -1.73)], .08, "yellow", wh=.028); k.bolts(In, [(-.92, -1.55), (.92, -1.55), (-.98, -1.90), (.98, -1.90)], r=.028, h=.09)
    k.plate(Up, [(-.60, 1.42), (.60, 1.42), (.60, 2.16), (-.60, 2.16)], .05, "red", wh=.025); k.rect(Un, -.98, .98, .88, 2.48, .02, "hole", wh=.004)
    for a0, a1, b0, b1 in ((-1.08, 1.08, .78, .92), (-1.08, 1.08, 2.44, 2.60), (-1.08, -.92, .78, 2.60), (.92, 1.08, .78, 2.60)): k.rect(Un, a0, a1, b0, b1, .08, "gun", wh=.02)
    # the knee: a dark block to the hip, its top framed in red
    K = [(.64, .90, -1.26), (.64, 1.39, .02), (.27, .54, .33), (.10, .14, -.50)]; k.hull([p for x, y, z in K for p in ((x, y, z), (-x, y, z))], "gun", wl=.035, wh=.04); a, b, c, d = K; w = lambda p: (-p[0], p[1], p[2])
    k.panel([b, c, w(c), w(b)], "black", inset=.05, h=.03, wh=.015)
    for f in (lambda p: p, w):
        k.panel([f(p) for p in (a, b, c, d)], "black", inset=.06, h=.035, bolts=.022, wh=.018); t = Vector(f(b)); u = Vector(f(c)); e = Vector((-.13 if f(b)[0] > 0 else .13, 0, 0)); n_ = Vector((0, .055, .09)); k.loft([[t, t + e, t + e + n_, t + n_], [u, u + e, u + e + n_, u + n_]], "red", wh=.018)
    U = B.Frame((0, .52, -.88), (1, 0, 0), Vector((0, -.76, .76)).normalized(), (0, -1, -1)); k.panel([a, d, w(d), w(a)], "black", inset=.05, h=.03, wh=.015)
    for i in range(5): x = -.30 + i * .15; k.rect(U, x - .035, x + .035, -.36, -.06, .075, "steel", wh=.012, low=False)
    # flaps: two in front, two outside, the fin at the back
    for q in (((1.17, .74, -2.05), (1.17, 1.66, -2.05), (.99, 1.48, -3.05), (.99, .99, -3.05)), ((1.17, 1.72, -2.05), (1.17, 2.64, -2.05), (.99, 2.48, -3.05), (.99, 1.99, -3.05)), ((-1.14, 2.66, -2.06), (-.03, 2.66, -2.06), (-.34, 3.07, -2.98), (-.90, 3.07, -2.98)), ((.03, 2.66, -2.06), (1.14, 2.66, -2.06), (.84, 3.07, -2.98), (.28, 3.07, -2.98)), ((-.80, 1.71, -.39), (-1.14, 1.72, -2.0), (-1.80, 2.32, -1.39), (-1.66, 2.31, -.56))): T.hazard(k, *q, th=.06, share=.86)
    k.run(int(A[0]), ext=.10, dist=.22, ao=.42, edge=.028)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hv", [(0, 0, 0)])], OUT + "sicht.png", [(35, 25), (215, 25), (125, 20), (305, 10)], size=900)
