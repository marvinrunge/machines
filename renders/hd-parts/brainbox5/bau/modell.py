"""Brain Box 5 after drawing B: head and hip (the leg housings: ../../kasten); by hand with baukasten.py. blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys, math; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, teile as T
from mathutils import Vector
NAME = "technician-5-brain-box"; OUT = "C:/Projekte/machines/renders/hd-parts/brainbox5/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.group("body", mirror=True, place=(0, 0, 2.53)); q = lambda x, y, z: [(x, y, z), (x, -y, z)]
    k.hull([*q(.49, .76, 1.09), *q(-.42, .76, 1.09), *q(0, 1.10, .845), *q(.42, .60, .07), *q(-.40, .60, .07), (.60, 0, -.14)], "black", mid=(0, 0, .55), wl=.03, wh=.045)
    F = B.Frame((.49, 0, 1.09), (0, 1, 0), (.0890, 0, -.9960), (1, 0, 0)); k.rect(F, -.43, .43, .08, .92, .035, "red", h0=-.13, taper=.01, wh=.016)
    for t in (1, -1): k.plate(F, [(t * .52, .06), (t * .68, .06), (t * .60, .70), (t * .55, .70)], .02, "red", h0=-.13, wh=.010)
    Z = B.Frame((-.42, 0, 1.09), (0, 1, 0), (0, 0, -1), (-1, 0, 0)); k.rect(Z, -.46, .46, .05, .96, .035, "red", h0=-.05, taper=.01, wh=.016); k.bolts(Z, [(s * .40, b) for s in (1, -1) for b in (.11, .90)], r=.020, h=.045)
    for t in (1, -1): k.plate(Z, [(t * .53, .06), (t * .68, .06), (t * .59, .74), (t * .55, .74)], .025, "red", h0=-.04, wh=.010)
    # the rack of glowing rods on top
    k.rect(B.Frame((.035, 0, 1.09), (0, 1, 0), (1, 0, 0), (0, 0, 1)), -.70, .70, -.42, .42, .015, "hole", h0=-.02, wh=.004)
    for i in range(8): y = -.595 + i * .17; k.tube((-.36, y, 1.115), (.43, y, 1.115), .050, "lamp", n=8, turn=.5, cap0=False, cap1=False, wh=.006)
    for x in (-.385, .035, .455): k.box((x - .026, -.70, 1.07), (x + .026, .70, 1.175), "gun", wh=.012)
    for s in (1, -1):
        c = (0, s * 1.10, .845)
        for x, xb in ((.49, .42), (-.42, -.40)): k.panel([(x, s * .76, 1.09), (xb, s * .60, .07), c], "red", inset=.045, h=.035, clip=[((math.copysign(1, x), 0, 0), .035, 9)], wh=.014)
        k.loft([[(x, s * (y0 + d), z + e) for d, e in ((-.03, -.03), (.055, -.03), (.055, .025), (-.03, .025))] for x, y0, z in ((.44, .615, .18), (0, .66, .13), (-.41, .615, .18))], "yellow", wh=.010)
    # ---- hip: a bellows neck, a diamond plate, a wedge with a red inlay
    k.group("hip", mirror=True, place=(0, 0, 2.08)); o8 = lambda r, z: [(math.cos(math.pi * (i + .5) / 4) * r * 1.08, math.sin(math.pi * (i + .5) / 4) * r * 1.08, z) for i in range(8)]
    pr = []
    for i in range(6): r = .43 - i * .032; z = .20 + i * .075; pr += [(r - .035, z), (r, z + .018), (r, z + .050), (r - .035, z + .068)]
    k.loft([o8(r, z) for r, z in [*pr, (.20, .72)]], "gun", cap0=False, cap1=False, wh=.008, low=False); k.loft([o8(r, z) for r, z in ((.425, .19), (.26, .645), (.20, .72))], "gun", cap0=False, cap1=False, high=False)
    r4 = lambda f, z: [(.53 * f, -.05 * f, z), (.53 * f, .05 * f, z), (.05 * f, .56 * f, z), (-.05 * f, .56 * f, z), (-.53 * f, .05 * f, z), (-.53 * f, -.05 * f, z), (-.05 * f, -.56 * f, z), (.05 * f, -.56 * f, z)]
    k.loft([r4(.95, .225), r4(1.02, .20), r4(1.02, .14), r4(.92, .10), r4(.06, -.47)], "black", wh=.016)
    for x in (1, -1): W = B.Frame((x * .49, 0, .10), (0, 1, 0), Vector((-x * .46, 0, -.57)).normalized(), (x, 0, -.5)); k.plate(W, [(-.10, .03), (.10, .03), (.025, .60), (-.025, .60)], .035, "red", h0=-.05, wh=.010)
    k.run(int(A[0]), ext=.045, dist=.10, ao=.18, edge=.014)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hip", [(0, 0, 2.08)]), ("body", [(0, 0, 2.53)])], OUT + "sicht.png", [(35, 25), (215, 20), (0, 0), (90, 0)], size=900)
