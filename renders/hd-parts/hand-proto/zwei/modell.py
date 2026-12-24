"""The demo's two-eyed Grunt by hand, round its hip: a stepped wedge with the round hub in front, a collar, the head like a helmet with a pod at either temple, the gun's seat on the right. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-proto")
from proto_kit import *
A, K, T1, T0, K0, A0, B0, B1 = (1.21, -.50), (.82, -.27), (.27, .20), (-.45, .20), (-.86, -.27), (-1.21, -.50), (-1.15, -.68), (1.15, -.68)
w = lambda z: .665 if z <= -.27 else .665 - .245 * (z + .27) / .47


def build(k):
    k.group("hull", mirror=True); q = lambda p, s=1, y=None: V((p[0], s * (w(p[1]) if y is None else y), p[1])); m = lambda a, b, f: (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    # the wedge: two bodies, the low one with the bumper and the steeper one the neck stands on
    k.hull([q(p, s) for p in (A, K, K0, A0, B0, B1) for s in (1, -1)], "black", wl=.012, wh=.020); low = k.mid.copy()
    k.hull([q(p, s) for p in (K, T1, T0, K0) for s in (1, -1)] + [V((x, s * .60, -.40)) for x in (.7, -.7) for s in (1, -1)], "black", wl=.010, wh=.018); mid = V((-.1, 0, -.2))
    for a, b, c, d, o in ((A, K, T1, B1, 1), (A0, K0, T0, B0, -1)):
        # the apron, one quiet plate (the emblem goes here in front), folded over the edge onto the bumper
        k.mid = low; k.skin([[q(b, -1, .60), q(b, 1, .60), q(a, 1, .64), q(a, -1, .64)], [q(a, -1, .64), q(a, 1, .64), q(m(a, d, .42), 1, .64), q(m(a, d, .42), -1, .64)]], .034, "red", inset=.020, wh=.012)
        # above it a dark face between two red shoulders, the round hub in it, bow shaped slots on either side
        F, h = slope(b, c, (o, 0, .6)); y0, y1 = .60, .385
        for s in (1, -1):
            k.plate(F, [(s * .30, -h + .03), (s * y0, -h + .03), (s * (y1 + .06), .10), (s * .30, .10)], .036, "red", taper=.008, wh=.010); k.plate(F, [(s * .045, .135), (s * (y1 + .045), .135), (s * y1, h - .025), (s * .045, h - .025)], .042, "yellow" if o > 0 else "red", taper=.008, wh=.010); k.bolts(F, [(s * .085, .17), (s * (y1 - .02), .17), (s * (y1 - .05), h - .06), (s * .53, -h + .07), (s * .40, .06)], r=.014, h=.052)
            for i in range(3):      # the slots: parts of rings round the hub
                r = .335 + i * .058; P = [(math.cos(t) * r_, -.10 + math.sin(t) * r_) for r_, ts in ((r, (-.42, -.14, .14, .42)), (r + .030, (.42, .14, -.14, -.42))) for t in ts]; k.plate(F, [(s * x, y) for x, y in P], .042, "hole", h0=.02, low=False, wh=.003)
        hoop(k, F, 0, -.10, .195, .262, .056, "steel" if o > 0 else "gun", n=24, wh=.010); disc(k, F, 0, -.10, .20, .012, "hole", n=24, low=False, wh=.003)
        if o > 0:
            disc(k, F, 0, -.10, .165, .046, "red", n=24, wh=.009); hoop(k, F, 0, -.10, .070, .098, .062, "steel", h0=.03, n=16, wh=.006); disc(k, F, 0, -.10, .052, .074, "gun", h0=.03, n=12, wh=.007)
            for i in range(8): t = i * math.pi / 4 + .39; D = B.Frame(F(math.cos(t) * .132, -.10 + math.sin(t) * .132), F.u * math.cos(t) + F.v * math.sin(t), F.v * math.cos(t) - F.u * math.sin(t), F.n); k.rect(D, -.026, .026, -.007, .007, .054, "hole", h0=.03, low=False, wh=.002)
        else: T.slats(k, F, -.150, .150, -.245, .045, 5, h=.052, mat="steel")
        # lamps and a vent under the bumper
        F, h = slope(d, a, (o, 0, -.6)); T.slats(k, F, -.24, .24, -.070, .000, 3, h=.045, mat="steel")
        for s in (1, -1): T.lamp(k, F, *sorted((s * .34, s * .50)), -.060, -.005, h=.046, w=.018)
    for s in (1, -1):
        # the flanks, seen above the belts: two red plates and a vent, below them the seat of the tracks
        k.mid = mid; k.panel([q(K, s), q(T1, s), q(T0, s), q(K0, s)], "red", inset=.022, h=.030, clip=[((1, 0, 0), -.02, 2)], wh=.010, bolts=.013, bolt_in=.045); k.panel([q(K, s), q(T1, s), q(T0, s), q(K0, s)], "red", inset=.022, h=.030, clip=[((1, 0, 0), -2, -.34)], wh=.010)
        F = B.Frame(V((-.18, s * w(-.03), -.03)), (1, 0, 0), V((0, -s * .245, .47)).normalized(), (0, s, .4)); T.slats(k, F, -.125, .125, -.20, .20, 6, h=.040, mat="steel")
        k.box((-.70, min(s * .50, s * .92), -.50), (.42, max(s * .50, s * .92), -.27), "black", wl=.012, wh=.018)
    # the collar
    n0, n1 = oc(.17, -.085, .375, .435, .18), oc(.305, -.085, .355, .415, .17); k.loft([n0, n1], "gun", cap0=False, wl=.010, wh=.016)
    # the head: three rings; a red helmet above, the jaw below it, a dark band with louvres from the brow over the crown to the nape
    a, b, b2, c = oc(.285, -.080, .325, .400, .17), oc(.605, -.080, .570, .580, .25), oc(.665, -.080, .570, .580, .25), oc(1.215, -.105, .270, .350, .15)
    k.loft([a, b, b2, c], "black", cap0=False, wl=.014, wh=.022)
    for S in ((1, 2, 3), (5, 6, 7)):
        wrap(k, at(b2, c, .02), c, S, .034, "red", inset=.018, wh=.012); wrap(k, at(a, b, .10), b, S, .030, "red", inset=.018, wh=.012)
    F, w0, w1, h = face(b2, c, 0)      # the brow above the eye box: red to both sides, slats between
    for s in (1, -1): k.plate(F, [(s * .085, -h + .02), (s * (w0 - .02), -h + .02), (s * (w1 - .015), h - .01), (s * .085, h - .01)], .034, "red", wh=.010)
    T.slats(k, F, -.060, .060, .02, h - .03, 5, h=.040, mat="steel")
    F, w0, w1, h = face(a, b, 0); k.plate(F, [(-w0 + .02, -h + .03), (w0 - .02, -h + .03), (w1 - .02, h - .02), (-w1 + .02, h - .02)], .030, "gun", wh=.010); T.slats(k, F, -.15, .15, -h + .07, h - .10, 4, h=.050, mat="steel")
    F, w0, w1, h = face(b2, c, 4)      # the nape: a red plate on either side of the band
    for s in (1, -1): k.plate(F, [(s * .085, -h + .02), (s * (w0 - .02), -h + .02), (s * (w1 - .015), h - .01), (s * .085, h - .01)], .034, "red", wh=.010)
    T.slats(k, F, -.060, .060, -h + .05, h - .04, 9, h=.036, mat="steel")
    F, w0, w1, h = face(a, b, 4); k.plate(F, [(-w0 + .02, -h + .03), (w0 - .02, -h + .03), (w1 - .02, h - .02), (-w1 + .02, h - .02)], .030, "yellow", wh=.010); k.bolts(F, [(s * .17, z) for s in (1, -1) for z in (-.05, .10)], r=.014, h=.045)
    F = B.Frame((-.105, 0, 1.215), (1, 0, 0), (0, 1, 0), (0, 0, 1))      # the crown
    for s in (1, -1): k.plate(F, [(-.255, s * .085), (.255, s * .085), (.255, s * .19), (.115, s * .335), (-.115, s * .335), (-.255, s * .19)], .034, "red", wh=.010)
    k.rect(F, -.17, .17, -.050, .050, .030, "gun", cut=.02, wh=.007)
    # a pod at either temple: dark body, red shell, yellow lid
    for s in (1, -1):
        p, r = octo(-.36, .20, .70, 1.13, s * .36, .11), octo(-.29, .13, .775, 1.095, s * .66, .085); k.loft([p, r, octo(-.27, .11, .79, 1.08, s * .705, .08)], "black", cap0=False, wl=.010, wh=.016); wrap(k, at(p, r, .56), at(p, r, .98), range(8), .026, "red", inset=0, wh=.010)
        F = B.Frame((-.08, s * .705, .935), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.plate(F, [(-.175, -.065), (-.100, -.135), (.100, -.135), (.175, -.065), (.175, .065), (.100, .135), (-.100, .135), (-.175, .065)], .028, "yellow", taper=.008, wh=.009); k.bolts(F, [(x, y) for x in (-.120, .120) for y in (-.075, .075)], r=.014, h=.042); k.rect(F, -.055, .055, -.055, .055, .036, "gun", cut=.02, low=False, wh=.006)
    # the gun's seat on the right: a foot on the wedge's shoulder, a short arm, a flange with a socket
    k.group("arm"); k.mid = V((.03, .4, .3)); k.hull([V(p) for p in ((-.13, .36, .02), (.19, .36, .02), (-.10, .33, .40), (.16, .33, .40), (-.13, .52, -.02), (.19, .52, -.02), (-.10, .635, .32), (.16, .635, .32), (-.10, .635, .40), (.16, .635, .40))], "black", wl=.010, wh=.014)
    k.panel([V(p) for p in ((-.13, .52, -.02), (.19, .52, -.02), (.16, .635, .32), (-.10, .635, .32))], "red", inset=.022, h=.026, out=(0, 1, -.3), wh=.008)
    p, r = octo(-.17, .27, .30, .68, .40, .10), octo(-.14, .24, .33, .65, .60, .09); k.loft([p, r, octo(-.12, .22, .35, .63, .655, .08)], "black", cap0=False, wl=.008, wh=.012); wrap(k, at(p, r, .30), at(p, r, .92), range(8), .026, "red", inset=0, wh=.008); F = B.Frame((.05, .650, .489), (1, 0, 0), (0, 0, 1), (0, 1, 0)); hoop(k, F, 0, 0, .070, .125, .024, "steel", n=16, wh=.006); disc(k, F, 0, 0, .080, .008, "hole", n=16, low=False, wh=.002)


main("grunt-proto-two-hand", "hand-proto/zwei", build)
