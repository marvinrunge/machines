"""Grunt 2 by hand: the wedge shaped hull, the hip between the tracks, the side skirts, the gun's arm on the left. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
PR = dict(F0=(1.04, -.27), F1=(.26, .65), R1=(-.61, .65), R0=(-1.04, .24), B=(-.61, -.46), Bf=(.95, -.46)); up = lambda x, z: .8038 - .1306 * x - .415 * z; dn = lambda x, z: .812 + .0073 * x + .147 * z      # outline; half width above and below the crease


def build(k):
    k.group("body", mirror=True); p = {n: (x, (dn if n in ("B", "Bf") else up)(x, z), z) for n, (x, z) in PR.items()}; P = lambda n, s=1: V((p[n][0], s * p[n][1], p[n][2])); k.hull([P(n, s) for n in p for s in (1, -1)], "black", wl=.014, wh=.022); mid = k.mid.copy()
    # each flank is one plate folded over the crease, with room for the emblem; roof and front in three strips: red, dark, red
    for s in (1, -1):
        k.mid = mid; g = lambda a, b, f: P(a, s).lerp(P(b, s), f); q = lambda n, y=None: V((p[n][0], s * (p[n][1] if y is None else y), p[n][2])); m = lambda a, b, f, y=None: q(a, y).lerp(q(b, y), f)
        k.skin([[P("F0", s), P("F1", s), P("R1", s), P("R0", s)], [P("F0", s), P("R0", s), g("R0", "B", .80), g("F0", "Bf", .50)]], .038, "red", inset=.028, wh=.014)
        F = B.Frame(V((-.62, s * dn(-.62, -.02), -.02)), (1, 0, 0), V((0, s * .147, 1)).normalized(), (0, s, 0)); k.rect(F, -.17, .17, -.09, .09, .060, "gun", h0=0, cut=.03, wh=.008); T.slats(k, F, -.13, .13, -.065, .065, 3, h=.078, mat="steel")      # a vent at the back of the flank
        k.skin([[q("F0", .30), q("F0"), q("F1"), q("F1", .30)], [q("F1", .30), q("F1"), m("F1", "R1", .30), m("F1", "R1", .30, .30)]], .038, "red", inset=.022, wh=.014)
        k.skin([[m("F1", "R1", .30, .05), m("F1", "R1", .30), q("R1"), q("R1", .05)], [q("R1", .05), q("R1"), q("R0"), q("R0", .05)]], .038, "red", inset=.022, wh=.014)
    F, h = slope(PR["F0"], PR["F1"], (1, 0, 1)); k.rect(F, -.215, .215, -h + .03, h - .03, .055, "red", taper=.012, wh=.014); T.slats(k, F, -.13, .13, .27, .50, 4, h=.082, mat="steel")      # the raised middle strip, the eye box stands on it
    for s in (1, -1):
        k.bolts(F, [(s * .182, b) for b in (-.42, .44)], r=.015, h=.066)
        for i in range(3): k.rect(F, *sorted((s * .233, s * .285)), .10 + i * .11, .17 + i * .11, .034, "steel", low=False, wh=.006)
    F, h = slope(PR["B"], PR["R0"], (-1, 0, -.4)); T.slats(k, F, -.34, .34, -.20, .24, 6, h=.07, mat="steel", frame="gun", w=.05)
    for s in (1, -1): k.rect(F, *sorted((s * .44, s * .72)), -.24, .30, .038, "red", cut=.05, wh=.012); T.lamp(k, F, *sorted((s * .52, s * .64)), .14, .22, h=.07, w=.025)
    for s in (1, -1): k.box((-.60, min(s * .70, s * .782), -.475), (.96, max(s * .70, s * .782), -.395), "steel", wh=.012)      # the sill
    F = B.Frame((-.33, 0, .65), (0, 1, 0), (1, 0, 0), (0, 0, 1))
    for s in (1, -1):
        for c in (.17, .03): k.plate(F, [(0, c), (s * .30, c - .24), (s * .30, c - .155), (0, c + .085)], .054, "yellow", h0=0, wh=.005)      # the chevrons on the roof, pointing forward
    k.group("arm"); a, b = octo(-.56, .24, -.16, .50, -.58, .12), octo(-.36, .06, .32, .70, -.98, .06); k.loft([a, b, octo(-.33, .03, .35, .67, -1.06, .06)], "black", cap0=False, wl=.012, wh=.02)
    wrap(k, at(a, b, .45), at(a, b, .88), range(8), .032, "red", inset=0, wh=.012); wrap(k, at(a, b, .95), at(a, b, 1.03), range(8), .022, "steel", inset=0, wh=.006)
    k.group("hip", mirror=True); k.hull([(x, y * s, z) for x, y, z in ((-.75, .74, .33), (.75, .74, .33), (-.54, .28, -.19), (.30, .28, -.19), (-.32, .88, -.30), (.26, .88, -.30), (-.30, .88, -.10), (.24, .88, -.10)) for s in (1, -1)], "black", wl=.012, wh=.018)
    k.tube((-.04, 0, .30), (-.04, 0, .44), .52, "steel", n=20, cap0=False, wh=.014)
    for a, b, o in (((.30, -.19), (.75, .33), (1, 0, -1)), ((-.54, -.19), (-.75, .33), (-1, 0, -.4))): F, h = slope(a, b, o); k.plate(F, [(-.36, -h + .10), (.36, -h + .10), (.60, h - .04), (-.60, h - .04)], .035, "red", wh=.012); chevron(k, F, 0, .02, .16, .05, .046, gap=.04)
    # a track's skirt, both faces alike: a dark tray, red plates on it, the original's four bars and its hook as real parts
    k.group("skirt"); G = [(.87, .35), (1.18, 0), (1.01, -.33), (-1.06, -.33), (-1.19, 0), (-1.02, .35)]; R = lambda d, y: [V((x * (1 - d / 1.1), y, z * (1 - d / .35))) for x, z in G]
    for s in (1, -1):
        k.loft([R(.050, s * .36), R(.050, s * .54), R(.080, s * .60)], "black", cap0=False, wh=.012)      # drawn in, so that the belt shows round it (user 2026-12-22)
        F = B.Frame((0, s * .60, 0), (1, 0, 0), (0, 0, 1), (0, s, 0))
        for q in ([(-1.01, 0), (-.90, -.215), (-.40, -.215), (-.40, .225), (-.87, .225)], [(.40, -.215), (.87, -.215), (.99, 0), (.77, .225), (.40, .225)]): k.plate(F, q, .042, "red", taper=.012, wh=.012)
        k.rect(F, -.37, .37, .165, .225, .042, "red", taper=.01, wh=.010); k.rect(F, -.37, .37, -.215, -.165, .042, "yellow", taper=.01, wh=.010); k.rect(F, -.36, .36, -.15, .15, .012, "hole", low=False, wh=.003)
        for i in range(4): k.tube(F(-.33, -.108 + i * .072, .038), F(.05, -.108 + i * .072, .038), .024, "steel", n=8, wh=.005)
        k.rect(F, .06, .11, -.145, .145, .062, "gun", wh=.008)
        k.loft([[F(a, b, h_) for a, b in ((.15, -.10), (.21, -.10), (.21, .03), (.31, .03), (.34, -.02), (.34, .06), (.29, .10), (.15, .10))] for h_ in (.0, .055)], "steel", cap0=False, wh=.008)
        k.bolts(F, [(-.94, 0), (-.85, -.17), (-.83, .175), (-.46, -.17), (-.46, .175), (.46, -.17), (.46, .175), (.83, -.17), (.73, .175), (.92, 0)], r=.017, h=.054)


main("aggressor-2-grunt-hand", "grunt2", build)
