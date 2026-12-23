"""The hover housing (drawing brainbox5/B.png): Brain Box 5 at 1:1, Spy Locator 5 at 0.61, Spy Locator 3 at 0.75 / 0.75 / 0.61; right side; by hand with baukasten.py.
blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys, math; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, teile as T
from mathutils import Vector
NAME = "hover-housing"; OUT = "C:/Projekte/machines/renders/hd-parts/kasten/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((1, 1, .7), .19); k.group("hv")
    def rg(z, o=0.):      # the block's outline at a height, o further out
        t = (.01 - z) / 1.55; x = .48 + .30 * t + o; return [(x, .40 - .06 * t - o, z), (x, 1.39 + .28 * t + o, z), (-x, 1.39 + .28 * t + o, z), (-x, .40 - .06 * t - o, z)]
    k.loft([rg(.01), rg(-1.54)], "black", wl=.03, wh=.045)
    for z in (-1.29, -1.38, -1.47): k.loft([rg(z + .028, -.05), rg(z + .02, .028), rg(z - .035, .028), rg(z - .043, -.05)], "gun", wh=.010, low=False)
    k.loft([rg(-1.255, -.03), rg(-1.265, .025), rg(-1.525, .025), rg(-1.54, -.03)], "gun", high=False)
    k.mid = Vector((0, .95, -.75)); q0, q1 = rg(.01), rg(-1.54); sides = {n: (q0[i], q0[j], q1[j], q1[i]) for n, i, j in (("out", 1, 2), ("rear", 2, 3), ("in", 3, 0))}; low = ((0, 0, 1), -1.24, 9)
    k.panel(q0, "red", inset=.06, h=.035, bolts=.022, wh=.014)
    # outer plate (field for the emblem) with cut shoulders, inner and rear plates
    O = B.Frame((0, 1.39, .01), (1, 0, 0), (0, .1778, -.9841), (0, 1, 0)); k.plate(O, [(-.25, .09), (.25, .09), (.44, .32), (.60, 1.24), (-.60, 1.24), (-.44, .32)], .035, "red", h0=-.02, wh=.014); k.bolts(O, [(s * a, b) for s in (1, -1) for a, b in ((.20, .15), (.52, 1.17))], r=.022, h=.046)
    for n in ("rear", "in"): k.panel(sides[n], "red", inset=.075, h=.035, clip=[low], bolts=.022, wh=.014)
    # front: grille with a lamp strip, small plate beside it, large plate below
    V = B.Frame((.48, 0, .01), (0, 1, 0), (.19, 0, -.9818), (1, 0, 0)); T.slats(k, V, .58, .98, .25, .62, 9, h=.05, field="lamp", frame="steel", w=.045); k.rect(V, .54, 1.02, .685, .72, .05, "lamp", h0=-.01, wh=.008)
    k.plate(V, [(1.09, .12), (1.36, .12), (1.44, .70), (1.09, .70)], .035, "red", h0=-.02, wh=.014); k.plate(V, [(.46, .76), (1.45, .76), (1.54, 1.23), (.44, 1.23)], .035, "red", h0=-.02, wh=.014); k.bolts(V, [(1.14, .18), (1.31, .18), (1.14, .64), (1.37, .64), (.53, .82), (1.39, .82), (.52, 1.17), (1.46, 1.17)], r=.022, h=.046)
    # warning plates round the foot, one at the rear
    y0, y1, x, z = .34, 1.67, .78, -1.54
    for a, b in ((-.76, -.03), (.03, .76)):
        T.hazard(k, (a, y1, z), (b, y1, z), (b - .17, 1.93, -1.97), (a + .17, 1.93, -1.97), th=.05); T.hazard(k, (a, y0, z), (b, y0, z), (b - .17, .51, -2.0), (a + .17, .51, -2.0), th=.05)
    for a, b in ((.36, .98), (1.03, 1.65)): T.hazard(k, (x, a, z), (x, b, z), (.65, b - .15, -2.01), (.65, a + .15, -2.01), th=.05)
    T.hazard(k, (-.70, 1.02, -1.04), (-.55, 1.02, -.19), (-1.08, 1.40, -.29), (-1.18, 1.40, -.71), th=.05)
    # beam to the hip
    b = ((-.42, .41, -.67), (-.42, .80, -.01), (-.17, .22, .19), (0, -.04, -.26), (.18, .22, .19), (.42, .41, -.67), (.42, .80, -.01)); k.hull(b, "gun", wh=.018); k.mid = Vector((0, .4, -.25)); k.panel([b[1], b[2], b[4], b[6]], "red", inset=.045, h=.03, wh=.012)
    k.run(int(A[0]), ext=.045, dist=.10, ao=.18, edge=.014)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hv", [(0, 0, 0)])], OUT + "sicht.png", [(35, 25), (145, 20), (0, 0), (90, 0)], size=900)
