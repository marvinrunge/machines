"""Tech Boy 3 after drawing B: torso with both pods, hip; by hand with baukasten.py. blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys, math; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, teile as T
from mathutils import Vector
NAME = "technician-3-tech-boy"; OUT = "C:/Projekte/machines/renders/hd-parts/techboy3/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((0, 1, 0), .11); k.group("body", mirror=True, place=(.03, 0, 1.89))
    pt = lambda s: {"ft": (.55, s * .99, .97), "fb": (.55, s * .99, -.03), "bt": (-.61, s * .99, .96), "bb": (-.68, s * .99, -.03)}
    R, L = pt(1), pt(-1); top, fa, ba = (.30, 0, 1.29), (.80, 0, -.23), (-.93, 0, -.23); k.hull([*R.values(), *L.values(), top, fa, ba], "black", mid=(0, 0, .4), wl=.02, wh=.035)
    # front: brow (seat of the eye box), wide plate, cheeks, mouth
    k.loft([[(x, y, z) for y, z in ((-.47, .62), (.47, .62), (.47, 1.00), (.36, 1.20), (-.36, 1.20), (-.47, 1.00))] for x in (.30, .635)], "red", cap0=False, wl=.025, wh=.03); k.bolts(B.Frame((.635, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), [(s * .41, z) for s in (1, -1) for z in (.68, .96)], r=.018, h=.012)
    F = B.Frame((.55, 0, .97), (0, 1, 0), (.2042, 0, -.9789), (1, 0, 0)); k.plate(F, [(-.38, .42), (.38, .42), (.63, .72), (.46, .97), (-.46, .97), (-.63, .72)], .055, "red", h0=-.16, taper=.02, wl=.012, wh=.014); k.bolts(F, [(s * a, b) for s in (1, -1) for a, b in ((.33, .48), (.54, .72), (.40, .91))], r=.018, h=.066)
    k.rect(F, -.23, .23, 1.015, 1.05, .05, "yellow", h0=-.12, wh=.008)
    for b, w in ((1.075, .30), (1.115, .24), (1.155, .18)): k.rect(F, -w, w, b, b + .022, .035, "gun", h0=-.14, wh=.006, low=False)
    for s in (1, -1):
        P = pt(s); Y = lambda a, b: ((0, s, 0), a, b); tri = [P["ft"], P["fb"], fa]
        k.panel(tri, "red", inset=.035, h=.035, clip=[Y(.60, 9), ((0, 0, 1), .20, 9)], bolts=.017, wh=.012); k.panel(tri, "red", inset=.03, h=.03, clip=[Y(.66, 9), ((0, 0, 1), -.2, .15)], wh=.012)
        # roof: big triangles left and right, the ridge stays black
        k.panel([P["ft"], P["bt"], top], "red", inset=.05, h=.03, clip=[Y(.16, 9)], bolts=.018, wh=.012); k.panel([P["bt"], pt(-s)["bt"], top], "red", inset=.05, h=.03, clip=[Y(.17, 9)], bolts=.018, wh=.012)
        # rear: plates beside the field for the emblem
        k.panel([P["bt"], P["bb"], ba], "red", inset=.03, h=.03, clip=[Y(.68, 9), ((0, 0, 1), .10, 9)], wh=.012)
        # flank: yellow strip, ribs, foot plates
        S = B.Frame((0, s * .99, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.rect(S, -.585, .53, .855, .925, .045, "yellow", h0=-.02, wh=.012)
        for a in (-.52, -.44, .42, .49): k.rect(S, a - .018, a + .018, .10, .78, .035, "gun", h0=-.01, wh=.010, low=False)
        k.rect(S, -.62, -.36, .0, .075, .035, "red", h0=-.02, wh=.012); k.rect(S, .34, .53, .0, .075, .035, "red", h0=-.02, wh=.012)
        # pod: black box, two red shells, a rack of glowing rods low on its outer face
        q = lambda y, z, x0=-.35, x1=.30: [(x0, s * y, z), (x1, s * y, z)]
        k.hull([*q(.93, .86), *q(1.10, .86, -.31, .26), *q(1.20, .74), *q(1.42, .10), *q(1.30, -.05, -.31, .26), *q(.93, -.05)], "black", mid=(0, s * 1.1, .4), wl=.02, wh=.03)
        O = B.Frame((-.025, s * 1.20, .74), (1, 0, 0), (0, s * .325, -.9457), (0, s, .3)); k.plate(O, [(-.325, .06), (.325, .06), (.325, .20), (.20, .26), (-.20, .26), (-.325, .20)], .035, "red", h0=-.02, wh=.012)
        for t in (1, -1): k.plate(O, [(t * .325, .23), (t * .325, .60), (t * .24, .60), (t * .24, .29)], .035, "red", h0=-.02, wh=.012)
        k.rect(O, -.225, .225, .35, .665, .012, "hole", h0=-.01, wh=.004); k.rect(O, -.225, .225, .315, .365, .05, "gun", h0=-.01, wh=.010)
        for i in range(6): a = -.185 + i * .074; k.tube(O(a, .35, .030), O(a, .62 + .035 * (i % 2), .030), .026, "lamp", n=8, cap0=False, wh=.006)
        k.box((-.27, min(s * 1.08, s * 1.16), .845), (.22, max(s * 1.08, s * 1.16), .885), "yellow", wh=.010)
        for x, u in ((.30, 1), (-.35, -1)): E_ = B.Frame((x, s * 1.13, .4), (0, s, 0), (0, 0, 1), (u, 0, 0)); k.plate(E_, [(-.10, -.28), (.10, -.28), (.03, .30), (-.08, .30)], .025, "red", h0=-.02, wh=.010)
    Z = B.Frame((-.61, 0, .96), (0, 1, 0), (-.2597, 0, -.9657), (-1, 0, 0)); k.rect(Z, -.43, .43, .06, .76, .035, "red", h0=-.17, taper=.01, wh=.014); k.rect(Z, -.36, .36, .80, .89, .03, "stripe", h0=-.16, wh=.008)
    for s in (1, -1):
        for a in (.49, .55, .61): k.rect(Z, s * a - .014, s * a + .014, .10, .74, .02, "gun", h0=-.16, wh=.006, low=False)
    # ---- hip: ring, a ribbed funnel, red wedges down its four faces, two solid spikes
    k.group("hip", mirror=True, place=(-.03, 0, 1.23)); k.tube((.03, 0, .30), (.03, 0, .72), .55, "black", n=24, turn=.5, cap0=False, cap1=False, wh=.01)
    for z in (.37, .43, .49, .55, .61): k.tube((.03, 0, z), (.03, 0, z + .032), .575, "gun", n=24, turn=.5, wh=.010, low=False)
    sq = lambda r, z: [(r, -.94 * r, z), (r, .94 * r, z), (.94 * r, r, z), (-.94 * r, r, z), (-r, .94 * r, z), (-r, -.94 * r, z), (-.94 * r, -r, z), (.94 * r, -r, z)]
    pr = [(.76, .36), (.80, .34), (.79, .27)]; n = 6
    for i in range(n): r = .76 - (i + 1) * .112; z = .27 - (i + 1) * .122; pr += [(r + .075, z + .075), (r + .085, z + .04)] if i < n - 1 else [(.05, -.50)]
    k.loft([sq(r, z) for r, z in pr], "gun", wh=.010)
    for ux, uy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        o = Vector((ux, uy, 0)); a = Vector((-uy, ux, 0)); W = B.Frame(o * .80 + Vector((0, 0, .34)), a, (-o * .75 + Vector((0, 0, -.84))).normalized(), o); k.plate(W, [(-.24, .0), (.24, .0), (.05, 1.02), (-.05, 1.02)], .085, "red", h0=-.09, wh=.012); k.bolts(W, [(-.17, .07), (.17, .07)], r=.018, h=.095)
    for s in (1, -1):
        a, b, c = Vector((.03, s * .60, .10)), Vector((.03, s * .02, -.36)), Vector((-.44, s * .07, -.88)); d = Vector((.035, 0, -.03)); k.loft([[a - d, b - d, c - d * .3], [a + d, b + d, c + d * .3]], "black", wh=.008)
    k.run(int(A[0]), ext=.045, dist=.10, ao=.18, edge=.014)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hip", [(-.03, 0, 1.23)]), ("body", [(.03, 0, 1.89)])], OUT + "sicht.png", [(35, 25), (215, 20), (0, 0), (90, 0)], size=900)
