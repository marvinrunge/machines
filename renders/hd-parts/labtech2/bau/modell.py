"""Lab Tech 2 after drawing A, by hand with baukasten.py: base, column, tray, head. blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, teile as T
NAME = "technician-2-lab-tech"; OUT = "C:/Projekte/machines/renders/hd-parts/labtech2/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((1, 1, 1), .12)
    # ---- base: a wedge, ribs on top and down the front, an axle beam under it
    k.group("hip", mirror=True, place=(0, 0, .57))
    pr = [(-.62, .305), (.62, .305), (.645, .22), (.05, -.30), (-.05, -.30), (-.645, .22)]; k.loft([[(x, y, z) for x, z in pr] for y in (-.465, .465)], "red", wl=.035, wh=.035)
    U = B.Frame((0, 0, .305), (0, 1, 0), (1, 0, 0), (0, 0, 1)); k.rect(U, -.30, .30, .26, .59, .012, "black", h0=-.01, wh=.006)
    for i in range(6): a = -.25 + i * .10; k.rect(U, a - .025, a + .025, .27, .585, .032, "gun", h0=0, wh=.008)
    for c in (1, -1):
        V = B.Frame((c * .645, 0, .22), (0, 1, 0), (-c * .753, 0, -.658), (c, 0, -1)); k.plate(V, [(-.30, .04), (.30, .04), (.22, .74), (-.22, .74)], .014, "black", h0=-.01, wh=.008)
        for i in range(6): a = -.20 + i * .08; k.rect(V, a - .018, a + .018, .10, .68, .036, "gun", h0=0, wh=.008, low=False)
        k.rect(V, -.31, .31, .015, .055, .03, "gun", h0=0, wh=.008); k.bolts(V, [(a, b) for a in (-.37, .37) for b in (.10, .42)], r=.018, h=.012)
    for s in (1, -1):
        F = B.Frame((0, s * .465, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.plate(F, [(-.50, .20), (.50, .20), (.04, -.20), (-.04, -.20)], .014, "red", h0=-.01, wh=.010); k.tube((0, s * .46, .06), (0, s * .50, .06), .075, "steel", n=14, cap0=False, wh=.012); k.bolts(F, [(-.38, .15), (.38, .15), (0, -.13)], r=.018, h=.026)
        k.box((-.72, min(s * .28, s * .40), -.165), (.60, max(s * .28, s * .40), -.055), "gun", wl=.02, wh=.02)
        for x in (.50, -.62): k.tube((x, s * .25, -.11), (x, s * .56, -.11), .065, "steel", n=10, cap0=False, wh=.012); k.tube((x, s * .40, -.11), (x, s * .455, -.11), .10, "gun", n=12, cap0=False, wh=.012)
    k.rect(B.Frame((-.40, 0, .305), (0, 1, 0), (1, 0, 0), (0, 0, 1)), -.36, .36, -.17, .10, .014, "red", h0=-.01, cut=.03, wh=.01)
    # ---- column
    k.group("body", mirror=True, place=(0, 0, 1.5)); k.tube((0, 0, -.62), (0, 0, .67), .225, "gun", n=20, turn=.5, cap0=False, cap1=False, wh=.004)
    for z0, z1, r in ((-.62, -.56, .275), (-.56, -.525, .25), (.50, .56, .26), (.56, .67, .285)): k.tube((0, 0, z0), (0, 0, z1), r, "steel" if r != .285 else "black", n=20, turn=.5, wh=.010)
    # ---- tray
    k.group("neck", mirror=True, place=(.02, .01, 2.55))
    R = lambda x0, x1, y, z, c: [(x0 + c, -y, z), (x1 - c, -y, z), (x1, -y + c, z), (x1, y - c, z), (x1 - c, y, z), (x0 + c, y, z), (x0, y - c, z), (x0, -y + c, z)]
    k.loft([R(-.48, .48, .43, -.385, .05), R(-.60, .585, .59, -.05, .06)], "black", cap1=False, wl=0, wh=.02); k.loft([R(-.60, .585, .58, -.075, .06), R(-.635, .62, .62, -.065, .06), R(-.635, .62, .62, -.005, .06), R(-.58, .56, .57, .012, .06)], "yellow", cap0=False, wh=.012)
    for c, x0, x1 in ((1, .585, .48), (-1, -.60, -.48)):
        sl = (x0 - x1) / .335; V = B.Frame((x0, 0, -.05), (0, 1, 0), (-sl, 0, -1), (c, 0, -.3)); w = lambda b: .55 - .48 * b
        k.plate(V, [(-w(.02), .02), (w(.02), .02), (w(.09), .09), (-w(.09), .09)], .026, "red", h0=-.01, wh=.008)
        for a in (-.20, .20): k.plate(V, [(a - .13, .05), (a + .13, .05), (a + .035, .30), (a - .035, .30)], .028, "red", h0=-.01, wh=.008)
        for s in (1, -1): k.plate(V, [(s * .36, .05), (s * w(.05), .05), (s * w(.18), .18)], .028, "red", h0=-.01, wh=.008)
        for a in (-.42, -.375, -.33, -.09, -.045, 0, .045, .09, .33, .375, .42): k.rect(V, a - .011, a + .011, .11, .29, .022, "gun", h0=0, wh=.005, low=False)
    for s in (1, -1):
        V = B.Frame((0, s * .59, -.05), (1, 0, 0), (0, -s * .478, -1), (0, s, -.3))
        for b in (.08, .155, .23): k.rect(V, -.46 + b * .25, .46 - b * .25, b - .018, b + .018, .032, "gun", h0=-.01, wh=.008)
    # ---- head: a gabled box, armour on both slopes, orange rods in the gables
    k.group("head", mirror=True, place=(.02, .02, 2.62))
    k.loft([[(-.59, y, -.045), (.59, y, -.045), (.60, y, .005), (.04, y2, .665), (-.04, y2, .665), (-.60, y, .005)] for y, y2 in ((-.60, -.50), (.60, .50))], "gun", wl=.03, wh=.045); k.loft([[(-.45, -.42, -.12), (.45, -.42, -.12), (.45, .42, -.12), (-.45, .42, -.12)], [(-.55, -.55, -.04), (.55, -.55, -.04), (.55, .55, -.04), (-.55, .55, -.04)]], "black", cap1=False, wh=.01)
    L = .8655; w = lambda b: .60 - .10 * b / L
    for c in (1, -1):
        V = B.Frame((c * .60, 0, .005), (0, 1, 0), (-c * .56 / L, 0, .66 / L), (c, 0, 1))
        if c > 0:
            k.plate(V, [(-.50, .09), (.50, .09), (.47, .42), (-.47, .42)], .026, "red", h0=-.01, taper=.008, wh=.012); k.plate(V, [(-.465, .44), (.465, .44), (.445, .64), (-.445, .64)], .022, "black", h0=-.01, taper=.008, wh=.012); k.plate(V, [(-.445, .66), (.445, .66), (.44, .73), (-.44, .73)], .030, "red", h0=-.01, wh=.010)
            k.bolts(V, [(a, b) for a in (-.44, .44) for b in (.13, .38)] + [(a, b) for a in (-.41, .41) for b in (.47, .61)], r=.016, h=.034)
        else:
            k.plate(V, [(-.50, .09), (.50, .09), (.45, .70), (-.45, .70)], .026, "red", h0=-.01, taper=.008, wh=.012); k.bolts(V, [(-.44, .13), (.44, .13), (.40, .66), (-.40, .66)], r=.016, h=.034)
        for s in (1, -1):      # yellow strip along the gable's edge
            f = lambda x, z, d, e: (c * x, s * (.60 - .10 * z / .66 + d), z + e); k.loft([[f(.565, .03, -.02, .035), f(.565, .03, .035, .035), f(.545, .01, .035, .0), f(.545, .01, -.02, 0)], [f(.045, .645, -.02, .04), f(.045, .645, .035, .04), f(.02, .63, .035, .0), f(.02, .63, -.02, 0)]], "yellow", wh=.008)
    for s in (1, -1):
        G = B.Frame((0, s * .60, .005), (1, 0, 0), (0, -s * .1515, 1), (0, s, .2)); k.plate(G, [(-.53, .03), (.53, .03), (.0, .63)], .030, "red", h0=-.01, wh=.012); k.plate(G, [(-.34, .085), (.34, .085), (.0, .47)], .034, "hole", h0=.02, low=False, wh=.004)
        for i, h in enumerate((.13, .18, .24, .30, .24, .18, .13)): a = -.24 + i * .08; k.tube(G(a, .09, .042), G(a, .09 + h * .92, .042), .024, "lamp", n=8, cap0=False, wh=.007)
        k.rect(G, -.36, .36, .055, .10, .05, "gun", h0=.0, wh=.010)
    k.run(int(A[0]), ext=.045, dist=.10, ao=.18, edge=.014)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hip", [(0, 0, .57)]), ("body", [(0, 0, 1.5)]), ("neck", [(.02, 0, 2.55)]), ("head", [(.02, 0, 2.62)])], OUT + "sicht.png", [(35, 25), (215, 25), (0, 0), (90, 0)], size=900)
