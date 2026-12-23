"""Grunt 3 by hand: the hunched body with its mask, the hip, the side skirts of the sloping tracks. extra = the original's navy. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
PR = dict(F=(1.15, -.40), T1=(.345, 1.04), T2=(-.81, 1.02), R=(-1.09, .32), B=(-.80, -.60), Bf=(.72, -.60)); wide = lambda x, z: .889 + .0557 * x - .3925 * z


def build(k):
    k.group("body", mirror=True); p = {n: (x, wide(x, z), z) for n, (x, z) in PR.items()}; k.hull([V((x, s * y, z)) for x, y, z in p.values() for s in (1, -1)], "black", wl=.018, wh=.028); mid = k.mid.copy()
    q = lambda n, s=1, y=None: V((p[n][0], s * (p[n][1] if y is None else y), p[n][2]))
    # the mask: one red shield up the whole front, the original's four dark eyes let into it, a yellow field on either side
    F, h = slope(PR["F"], PR["T1"], (1, 0, .5)); k.plate(F, [(-.44, -h + .05), (.44, -h + .05), (.60, -.25), (.56, .20), (.40, h - .03), (-.40, h - .03), (-.56, .20), (-.60, -.25)], .065, "red", taper=.016, wh=.018)
    for s in (1, -1):
        for b, w0, w1 in ((.14, .10, .40), (.42, .09, .33)):      # eyes: a dark frame, a hole, two louvres
            P = [(s * w0, b), (s * w1, b + .05), (s * (w1 - .02), b + .20), (s * w0, b + .17)]; k.plate(F, P, .092, "gun", h0=.03, taper=.012, wh=.010); c = [sum(t) / 4 for t in zip(*P)]; k.plate(F, [(c[0] + (a - c[0]) * .78, c[1] + (d - c[1]) * .70) for a, d in P], .098, "hole", h0=.05, low=False, wh=.003)
            for i in (-.03, .025): k.plate(F, [(c[0] + (a - c[0]) * .70, c[1] + i + (d - c[1]) * .11) for a, d in P], .108, "steel", h0=.05, low=False, wh=.004)
        k.plate(F, [(s * .67, -.22), (s * .99, -h + .13), (s * .58, -h + .13), (s * .53, -.62)], .045, "yellow", taper=.012, wh=.014)
        k.plate(F, [(s * .66, -.10), (s * .82, -.06), (s * .60, .52), (s * .52, .66), (s * .62, .22)], .040, "gun", wh=.010)
        k.bolts(F, [(s * .37, -h + .13), (s * .52, -.27), (s * .48, .18), (s * .33, h - .10)], r=.022, h=.080)
    F, h = slope(PR["Bf"], PR["F"], (1, 0, -2)); T.slats(k, F, -.62, .62, -.13, .13, 3, h=.05, mat="steel")
    # the roof runs over into the back as one red plate; the original's round hatch below it
    k.mid = mid; k.skin([[q("T1", 1, .43), q("T2", 1, .40), q("T2", -1, .40), q("T1", -1, .43)], [q("T2", 1, .40), q("R", 1, .50), q("R", -1, .50), q("T2", -1, .40)]], .055, "red", inset=.022, wh=.018)
    D = B.Frame((-.25, 0, 1.03), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.rect(D, -.42, .38, -.045, .045, .070, "gun", wh=.010)
    F, h = slope(PR["B"], PR["R"], (-1, 0, -.2)); k.plate(F, [(-.36, -h + .10), (.36, -h + .10), (.56, -.10), (.50, h - .02), (-.50, h - .02), (-.56, -.10)], .055, "red", taper=.014, wh=.018); hoop(k, F, 0, .04, .25, .31, .085, "gun", h0=.03, n=20, wh=.010); disc(k, F, 0, .04, .235, .072, "black", h0=.03, n=20, wh=.008); T.slats(k, F, -.13, .13, -.10, .18, 5, h=.095, mat="steel")
    for s in (1, -1): k.rect(F, *sorted((s * .66, s * .92)), -.38, .05, .04, "yellow", cut=.05, wh=.012); T.lamp(k, F, *sorted((s * .72, s * .86)), -.32, -.23, h=.07, w=.03); k.bolts(F, [(s * .30, -h + .17), (s * .47, -.10), (s * .42, h - .09)], r=.022, h=.070)
    # the flanks: dark ribs above round the shoulder's seat, one yellow field, a red foot
    for s in (1, -1):
        u = V((1, s * .0557, 0)).normalized(); v = V((0, -s * .3925, 1)).normalized(); S = B.Frame((0, s * wide(0, 0), 0), u, v, (0, s, .4))
        k.plate(S, [(-.93, -.02), (-.80, -.32), (.92, -.32), (.72, .06)], .045, "yellow", taper=.012, wh=.014); k.plate(S, [(-.76, -.61), (.62, -.61), (.94, -.40), (-.80, -.40)], .045, "red", taper=.012, wh=.014)
        T.slats(k, S, -.02, .40, .18, .92, 7, h=.05, mat="gun"); T.slats(k, S, -.96, -.72, .24, .74, 5, h=.05, mat="gun"); k.bolts(S, [(-.82, -.07), (-.74, -.26), (.80, -.26), (.66, 0), (-.68, -.50), (.70, -.47)], r=.022, h=.060)
        a, b = octo(-.72, -.06, .20, .86, s * .52, .16), octo(-.62, -.16, .27, .73, s * 1.06, .11); k.loft([a, b, octo(-.60, -.18, .29, .71, s * 1.28, .10)], "black", cap0=False, wl=.016, wh=.025); wrap(k, at(a, b, .52), at(a, b, .90), range(8), .04, "red", inset=0, wh=.014); wrap(k, at(a, b, .97), at(a, b, 1.07), range(8), .03, "steel", inset=0, wh=.008)
    k.group("hip", mirror=True); k.hull([V((x, y * s, z)) for x, y, z in ((-.94, .98, .70), (.54, .98, .70), (-.29, .36, -.03), (.20, .36, -.03), (-.40, .90, .18), (.27, .90, .18)) for s in (1, -1)], "black", wl=.016, wh=.025)
    for s in (1, -1): k.hull([V((x, y * s, z)) for x, y, z in ((-.62, .62, .36), (.36, .62, .36), (-.29, .34, -.02), (.20, .34, -.02), (-.34, 1.20, -.46), (.18, 1.20, -.46), (-.52, 1.20, -.02), (.30, 1.20, -.02))], "black", wl=.016, wh=.025)      # the legs down to the tracks, an arch between them
    k.tube((-.15, 0, .66), (-.15, 0, .84), .70, "steel", n=24, cap0=False, wh=.018)
    for a, b, o in (((.20, -.03), (.54, .70), (1, 0, -.6)), ((-.29, -.03), (-.94, .70), (-1, 0, -.9))):
        F, h = slope(a, b, o); k.plate(F, [(-.30, -h + .08), (.30, -h + .08), (.52, h - .04), (-.52, h - .04)], .045, "yellow" if o[0] > 0 else "red", taper=.012, wh=.014)
        for s in (1, -1): k.plate(F, [(s * .37, -h + .08), (s * .60, -h + .16), (s * .90, h - .04), (s * .59, h - .04)], .045, "red", taper=.012, wh=.014)
        T.lamp(k, F, -.13, .13, .10, .20, h=.07, w=.03)
    # the skirt of the right track, both faces alike: the yellow round with its navy hub, the ribbed window, a red frame round both
    k.group("skirt"); G = [(1.79, -.35), (1.49, -.74), (-1.57, -.74), (-1.79, -.34), (-1.35, .58), (-.91, .74)]; c0 = V((-.55, 0, -.20))
    def R(d, y):
        o = []
        for i, (x, z) in enumerate(G):      # drawn in by d on every side
            a, b, c = V((*G[i - 1], 0)), V((x, z, 0)), V((*G[(i + 1) % 6], 0)); e, f = (b - a).normalized(), (c - b).normalized(); n, m = V((-e.y, e.x, 0)), V((-f.y, f.x, 0)); w = (n + m); w = w / w.dot(n)
            if (V((c0.x, c0.z, 0)) - b).dot(w) < 0: w = -w
            o.append(V((b.x + w.x * d, y, b.y + w.y * d)))
        return o
    for s in (1, -1):
        k.loft([R(.075, s * .52), R(.075, s * .76), R(.115, s * .83)], "black", cap0=False, wh=.018); F = B.Frame((0, s * .83, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); at_ = lambda d: [(v.x, v.z) for v in R(d, 0)]
        P = at_(.155); top = lambda x: .74 + (x + .91) * (-1.09 / 2.70)
        k.plate(F, [P[1], (.10, P[1][1]), (.16, -.53), (1.36, -.53), P[0]], .05, "red", taper=.010, wh=.014); k.plate(F, [(-.02, top(-.02) - .165), P[0], (1.40, -.45), (.10, .08)], .05, "red", taper=.010, wh=.014)      # the frame below and above the window
        hoop(k, F, -.82, -.12, .41, .50, .06, "red", n=24, wh=.012); disc(k, F, -.82, -.12, .38, .045, "yellow", n=24, wh=.012); hoop(k, F, -.82, -.12, .20, .26, .075, "gun", n=20, wh=.010); disc(k, F, -.82, -.12, .19, .085, "extra", n=20, r1=.17, wh=.012); disc(k, F, -.82, -.12, .065, .11, "steel", n=12, wh=.010)
        k.bolts(F, [(-.82 + .455 * math.cos(t * math.pi / 4 + .39), -.12 + .455 * math.sin(t * math.pi / 4 + .39)) for t in range(8)], r=.024, h=.074); k.bolts(F, [(.30, -.557), (1.25, -.557), (.10, .125), (1.40, -.405)], r=.022, h=.064)
        k.plate(F, [(.15, -.49), (1.34, -.49), (.14, .02)], .012, "hole", low=False, wh=.003)
        for i in range(7):      # the ribs stand upright and lean a little, as high as the window is there
            x = .19 + i * .155; z1 = .02 - (x - .14) / 1.20 * .51 + .02; k.plate(F, [(x, -.50), (x + .075, -.50), (x + .055, max(z1 - .03, -.47)), (x - .02, max(z1, -.46))], .048, "extra", taper=.004, wh=.010)


main("aggressor-3-grunt-hand", "grunt3", build, edge=.030, ao=.32)
