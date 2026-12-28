"""Spy Locator 3 and 5 after their drawings B, by hand with baukasten.py: head from six-cornered stations along y, base, blades, camera.
blender -b --factory-startup --python-exit-code 1 -P spaeher.py -- <3|5> [size | paint]"""
import sys, math; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-alle/werk/rad")
import baukasten as B, teile as T, teile_mehr as M
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; W = A[0]; A = A[1:] or ["1024"]; NAME = f"spy-locator-{W}-hull"; OUT = f"C:/Projekte/machines/renders/hd-parts/spy{W}/bau/"
# y, half width and height of the top edge, of the waist, of the foot
ST = {"3": [(1.02, .04, .33, .07, .26, .04, .19), (.72, .17, .53, .25, .34, .18, .08), (.40, .22, .74, .35, .46, .27, -.03), (.02, .24, .88, .38, .53, .29, -.03), (-.36, .24, .90, .38, .54, .29, -.03), (-.62, .19, .78, .30, .50, .20, .04), (-1.17, .012, .505, .02, .50, .012, .495)],
      "5": [(.80, .012, .045, .02, .03, .012, .02), (.62, .05, .21, .15, .07, .12, -.09), (.45, .06, .33, .27, .11, .23, -.21), (.16, .06, .44, .35, .17, .30, -.21), (-.18, .06, .50, .35, .20, .30, -.21), (-.52, .07, .37, .26, .20, .24, -.20), (-.98, .01, .205, .018, .20, .01, .195)]}[W]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((0, 1, .6), .085); piv = 1.59 if W == "3" else 1.85; k.group("head", place=(0, 0, piv))
    def ring(y, o=0.):      # the outline at any y, o further out
        for a, b in zip(ST, ST[1:]):
            if a[0] >= y >= b[0]: t = (a[0] - y) / (a[0] - b[0]); s = [u + (v - u) * t for u, v in zip(a, b)]; break
        _, tw, zt, w, zw, bw, zb = s; return [(tw + o * .6, y, zt + o), (w + o, y, zw), (bw + o * .6, y, zb - o), (-bw - o * .6, y, zb - o), (-w - o, y, zw), (-tw - o * .6, y, zt + o)]
    ys = [s[0] for s in ST]; k.mid = Vector((0, 0, .4 if W == "3" else .1))
    def shell(y0, y1, mat, o=0., **kw): k.loft([ring(y, o) for y in [y0, *[y for y in ys if y0 > y > y1], y1]], mat, **kw)
    band = lambda y0, y1, o, mat, low=True: shell(y0, y1, mat, o, wh=.008, low=low)
    def side(y0, y1, j, mat="red", h=.022, inset=.022, **kw):      # plates on flank j (0 upper, 1 lower at +x; 3 lower, 4 upper at -x; 5 top)
        r0, r1 = ring(y0), ring(y1); return k.panel([r0[j], r1[j], r1[(j + 1) % 6], r0[(j + 1) % 6]], mat, inset=inset, h=h, wh=.010, **kw)
    shell(ys[0], ys[-1], "black", wh=.016)
    n1, n2, m0, m1, t1, t2 = (.80, .70, .05, .01, -.58, -.70) if W == "3" else (.655, .545, .0, -.04, -.52, -.62)
    if W == "3":
        shell(1.02, n1 + .02, "red", .012, wh=.012); band(n1 + .02, n1 - .015, .016, "yellow"); band(n2 + .03, n2 - .03, .020, "gun"); band(t1, t1 - .03, .018, "gun")
        for i in range(3): band(t1 - .055 - i * .035, t1 - .075 - i * .035, .010, "gun", low=False)
        for j in (0, 4): V = side(-.80, -1.0, j, "stripe", h=.012, inset=.02)
    else:
        shell(.80, .735, "black", .010, wh=.008); shell(.73, n1 + .02, "red", .012, wh=.010); band(n1 + .02, n1 - .012, .017, "yellow"); band(n2 + .03, n2 - .03, .022, "gun"); band(t1 + .03, t1 - .01, .022, "gun"); band(-.655, -.98, .012, "red")
        for i in range(3): band(-.555 - i * .032, -.573 - i * .032, .008, "gun", low=False)
    # frame: a rib over the middle, rails along both waists; red plates in the fields
    band(m0, m1, .024, "gun")
    ya, yb = n2 - .05, t1 + .02
    for s in (1, -1):
        rail = lambda y, i: Vector(ring(y)[i if s > 0 else 5 - i]); yy = [y for y in [ya, *[y for y in ys if ya > y > yb], yb]]
        k.loft([[rail(y, 1) + Vector((s * a, 0, b)) for a, b in ((-.03, -.030), (.024, -.022), (.024, .022), (-.03, .030))] for y in yy], "gun", wh=.007)
        up, lo = (0, 1) if s > 0 else (4, 3); f1, f2 = ST[2][0], ST[4][0]
        for a, b in ((ya, f1), (f1, m0 + .005), (m1 - .005, f2), (f2, yb)):
            if a - b < .08: continue
            if W == "3" and a == f1: continue
            side(a, b, up, bolts=.011 if a - b > .2 else 0, bolt_in=.03)
        for a, b in ((ya, f1), (f1, m0 + .005), (m1 - .005, f2), (f2, yb)):
            if a - b >= .08: side(a, b, lo, h=.026, bolts=.011 if a - b > .2 else 0, bolt_in=.03)
        if W == "3":      # ribs with two lamps between the roof plates
            r0, r1 = ring(f1), ring(m0); P = [Vector(r[(up + i) % 6]) for r, i in ((r0, 0), (r1, 0), (r1, 1), (r0, 1))]
            for i, mat in enumerate(("lamp", "gun", "gun", "gun", "lamp")):
                t = .14 + i * .165; k.panel([P[0].lerp(P[1], t), P[0].lerp(P[1], t + .09), P[3].lerp(P[2], t + .09), P[3].lerp(P[2], t)], mat, inset=.0, h=.022, h0=-.01, wh=.006, clip=[((0, 0, 1), min(P[1].z, P[2].z) + .055, max(P[1].z, P[2].z) - .03)])
        else:             # lamp and stripes at the foot of the flank
            side(f1 - .02, m0 + .04, lo, "stripe", h=.032, inset=.0, low=False, clip=[((0, 0, 1), -.17, -.09)]); side(f1 - .03, m0 + .10, up, "lamp", h=.030, inset=.0, low=False, clip=[((0, 0, 1), .22, .26)])
    if W == "3": side(ya, f1, 5, h=.026); side(f1, f1 - .20, 5, h=.026); side(m1 - .005, yb, 5) if False else [side(a, b, 5, h=.026) for a, b in ((m1 - .005, f2), (f2, yb))]
    else:
        for i in range(5): y = f1 - .03 - i * .045; band(y, y - .024, .012, "gun", low=False)
    blades = {"3": [[(.03, -.39, 2.48), (-.21, -.78, 2.12), (-.01, -.48, .74)], [(-.16, .07, 1.15), (-.02, .19, .78), (-.02, .29, 1.35)], [(.0, -.82, .43), (0, -1.55, .40), (.11, -.90, .24)], [(-.06, 1.74, .18), (.05, .82, .27), (.05, .86, .16)]],
              "5": [[(-.02, -.62, .29), (0, -1.41, .27), (0, -.60, .20)], [(0, -.60, .13), (0, -1.6, .19), (.10, -.93, -.02), (.02, -.58, .03)], [(-.04, 1.43, -.17), (.04, .56, .0), (.07, .90, -.20)], [(0, .11, .38), (0, .16, .38), (0, .46, 1.42), (0, .17, .87)], [(0, -.36, .34), (0, -.30, .34), (0, -.28, 1.71), (-.17, -.49, 1.32)], [(-.13, -.08, .33), (-.15, -.03, .33), (-.15, -.09, 1.69), (-.32, -.12, .95)]]}[W]
    for b in blades: M.blade(k, b, th=.032, inlay="black")
    # ---- base: a rim with six corners, a pointed wedge with seams and a red tip
    k.group("hip", place=(0, 0, 1.38 if W == "3" else 1.46)); g = M.six(.33, .58, .25) if W == "3" else M.six(.30, .47, .20); z0, zt = (.11, -.47) if W == "3" else (.19, -.45); f = lambda z, o=0.: g((z - zt) / (z0 - zt) * .985 + .015 + o, z)
    if W == "3": k.loft([g(.97, .20), g(1.05, .185), g(1.05, .125), g(.97, .105)], "steel", wh=.012)
    else: k.loft([g(.96, .215), g(1.0, .20), g(1.0, .185)], "black", wh=.008)
    k.loft([f(z0), f(zt)], "black", cap0=False, wh=.010); za, zb_ = (z0 - .02, z0 - .055); k.loft([f(za, .03), f(zb_, .03)], "yellow", wh=.004)
    ztip = zt + (.17 if W == "3" else .16); k.loft([f(ztip, .02), f(zt + .005, .012)], "red", cap0=False, wh=.006)
    for z in ((-.10,) if W == "3" else (-.06,)): k.loft([f(z + .008, .025), f(z - .008, .025)], "gun", wh=.004, low=False)
    if W == "3":      # ---- camera (drawing kamera.png), in its own axes: x forward, z up, origin at the rear of its top edge
        k.group("kamera", mirror=True, place=(0, 0, 3.2)); w = .145; se = lambda x0, x1, x2, x3, w_, d: None
        sec = lambda xt, xb, zt_, zb_, w_, c: [(xt, -w_ + c, zt_), (xt, w_ - c, zt_), (xt + (xb - xt) * c / (zt_ - zb_), w_, zt_ - c), (xb - (xb - xt) * c / (zt_ - zb_), w_, zb_ + c), (xb, w_ - c, zb_), (xb, -w_ + c, zb_), (xb - (xb - xt) * c / (zt_ - zb_), -w_, zb_ + c), (xt + (xb - xt) * c / (zt_ - zb_), -w_, zt_ - c)]
        k.loft([sec(.0, .015, -.02, -.165, .115, .03), sec(.03, .05, 0, -.185, .145, .035), sec(.55, .39, 0, -.245, .145, .035), sec(.575, .415, -.02, -.235, .125, .03)], "black", wh=.010)
        V = B.Frame((.575, 0, -.02), (0, 1, 0), Vector((-.16, 0, -.215)).normalized(), (1, 0, -.5)); T_ = [(math.cos(2 * math.pi * i / 16), math.sin(2 * math.pi * i / 16)) for i in range(16)]; R = lambda r, h: [V(a * r, .135 + b * r, h) for a, b in T_]
        k.loft([R(.112, -.02), R(.112, .018), R(.092, .026), R(.078, .006)], "gun", cap0=False, wh=.006); k.loft([R(.085, -.01), R(.085, .010)], "hole", cap0=False, wh=.002, low=False); k.loft([R(.062, 0), R(.055, .020), R(.030, .032)], "lamp", cap0=False, wh=.004)
        U = B.Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.rect(U, .36, .53, -.115, .115, .014, "red", h0=-.01, cut=.015, wh=.006); [k.rect(U, .06, .34, min(s * .01, s * .115), max(s * .01, s * .115), .014, "red", h0=-.01, cut=.015, wh=.006) for s in (1, -1)]; k.bolts(U, [(x, s * .095) for x in (.085, .315, .385, .505) for s in (1, -1)], r=.008, h=.018)
        for s in (1, -1):
            S = B.Frame((0, s * w, 0), (1, 0, 0), (0, 0, -1), (0, s, 0)); k.plate(S, [(.50, .04), (.53, .04), (.42, .20), (.39, .20)], .010, "yellow", h0=-.01, wh=.004)
            for i in range(4): b = .055 + i * .035; k.rect(S, .08 + i * .005, .43 - i * .035, b, b + .018, .010, "gun", h0=-.01, wh=.004, low=False)
        k.tube((.20, 0, -.12), (.20, 0, -.40), .042, "gun", n=10, cap0=False, wh=.006)
    k.run(int(A[0]), ext=.03, dist=.07, ao=.12, edge=.010)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hip", [(0, 0, 1.38 if W == "3" else 1.46)]), ("head", [(0, 0, 1.59 if W == "3" else 1.85)])] + ([("kamera", [(0, 0, 3.2)])] if W == "3" else []), OUT + "sicht.png", [(35, 25), (215, 20), (0, 0), (90, 0)], size=900)
