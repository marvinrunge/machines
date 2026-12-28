"""The demo's four-eyed Grunt by hand, round its hip: a broad low head on a turret ring, a flat undercarriage with four legs down to the tracks, a pod on either flank; the right one is the gun's seat. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-proto")
from proto_kit import *


def build(k):
    k.group("hull", mirror=True)
    # the undercarriage: a flat box, narrower below, a leg at each corner reaching into the tracks
    u0, u1 = oc(-.37, 0, .56, .42, .10), oc(-.055, 0, .69, .56, .10); k.loft([u0, at(u0, u1, .78), u1], "black", wl=.012, wh=.020)
    for o in (1, -1):
        F, w0, w1, h = face(u0, u1, 0 if o > 0 else 4)
        k.plate(F, [(-.30, -h + .02), (.30, -h + .02), (.43, h - .02), (-.43, h - .02)], .034, "red", taper=.008, wh=.010); chevron(k, F, 0, -.075, .15, .042, .046, "yellow", gap=.028, up=1)
        for s in (1, -1): k.bolts(F, [(s * .37, h - .055), (s * .27, -h + .055)], r=.014, h=.046)
        for s in (1, -1):
            k.mid = V((o * .60, s * .60, -.35)); P = lambda *l: [V((o * x, s * y, z)) for x, y, z in l]
            k.hull(P((.28, .36, -.09), (.66, .36, -.09), (.28, .36, -.34), (.60, .36, -.34), (.40, .80, -.32), (.86, .80, -.32), (.40, .80, -.62), (.90, .80, -.62)), "black", wl=.010, wh=.016)
            k.panel(P((.28, .36, -.09), (.66, .36, -.09), (.86, .80, -.32), (.40, .80, -.32)), "red", inset=.030, h=.030, wh=.010, out=(0, 0, 1), bolts=.014, bolt_in=.05); k.panel(P((.66, .36, -.09), (.60, .36, -.34), (.90, .80, -.62), (.86, .80, -.32)), "gun", inset=.025, h=.026, out=(o, 0, 0), wh=.008)
    for s in (1, -1): F = B.Frame((0, s * .49, -.21), (1, 0, 0), V((0, s * .14, .315)).normalized(), (0, s, -.3)); T.slats(k, F, -.20, .20, -.09, .09, 3, h=.035, mat="steel")
    # the turret ring with its vents
    g = lambda z, d: oc(z, .02, .60 - d, .565 - d, .13); k.loft([g(-.08, .0), g(-.01, 0), g(.0, .045), g(.10, .045), g(.11, .0), g(.17, .0)], "gun", cap0=False, cap1=False, wh=.010)
    for x, y, u, o, l in ((.575, 0, (0, 1, 0), (1, 0, 0), .30), (-.535, 0, (0, 1, 0), (-1, 0, 0), .30), (.02, .52, (1, 0, 0), (0, 1, 0), .34), (.02, -.52, (1, 0, 0), (0, -1, 0), .34)):
        F = B.Frame((x, y, .05), u, (0, 0, 1), o)
        for j in range(8): a = -l + (j + .5) * l / 4; k.rect(F, a - .024, a + .024, -.038, .038, .022, "steel", low=False, wh=.004)
    # the head: it leans out to a sharp belt line and back in to the roof
    a, b, b2, c = oc(.150, .02, .66, .60, .12), oc(.400, 0, .93, .71, .20), oc(.455, 0, .93, .71, .20), oc(1.000, -.065, .49, .52, .17)
    k.loft([a, b, b2, c], "black", cap0=False, wl=.014, wh=.024)
    for S in ((1, 2, 3), (5, 6, 7)):
        wrap(k, at(b2, c, .02), c, S, .038, "red", inset=.020, wh=.013); wrap(k, at(a, b, .10), b, S, .032, "red", inset=.020, wh=.012)
    for i in (1, 7, 3, 5):      # three slots in each lower corner, as the old one has them
        F, w0, w1, h = face(a, b, i)
        for j in (-1, 0, 1): k.plate(F, [(j * .055 - .012, -.07), (j * .055 + .014, -.07), (j * .055 + .014, .06), (j * .055 - .012, .06)], .038, "hole", h0=.02, low=False, wh=.003)
    F, w0, w1, h = face(a, b, 0); k.plate(F, [(-w0 + .02, -h + .03), (w0 - .02, -h + .03), (w1 - .02, h - .015), (-w1 + .02, h - .015)], .032, "gun", taper=.008, wh=.010); T.slats(k, F, -.22, .22, -.075, .075, 3, h=.050, mat="steel")
    for s in (1, -1): T.lamp(k, F, *sorted((s * .31, s * .42)), -.03, .035, h=.050, w=.022)
    # the front above the eyes: a red middle plate, on either side a yellow field with louvres
    F, w0, w1, h = face(b2, c, 0); k.plate(F, [(-.13, -h + .02), (.13, -h + .02), (.13, h - .01), (-.13, h - .01)], .040, "red", wh=.010)
    for s in (1, -1): k.plate(F, [(s * .16, -h + .02), (s * (w0 - .02), -h + .02), (s * (w1 - .015), h - .01), (s * .16, h - .01)], .034, "yellow", wh=.010); T.slats(k, F, *sorted((s * .195, s * .315)), .08, h - .05, 5, h=.052, mat="steel")
    # the back: one large quiet plate (the emblem goes here), a yellow sill with two lamps below it
    F, w0, w1, h = face(b2, c, 4); k.plate(F, [(-w0 + .03, -h + .025), (w0 - .03, -h + .025), (w1 - .02, h - .02), (-w1 + .02, h - .02)], .040, "red", taper=.010, wh=.013); k.bolts(F, [(s * (w0 - .085), -h + .075) for s in (1, -1)] + [(s * (w1 - .065), h - .065) for s in (1, -1)], r=.016, h=.054)
    F, w0, w1, h = face(a, b, 4); k.plate(F, [(-w0 + .02, -h + .03), (w0 - .02, -h + .03), (w1 - .02, h - .015), (-w1 + .02, h - .015)], .032, "yellow", taper=.008, wh=.010); T.slats(k, F, -.20, .20, -.07, .07, 3, h=.050, mat="steel")
    for s in (1, -1): T.lamp(k, F, *sorted((s * .30, s * .41)), -.03, .035, h=.050, w=.022)
    # the roof: red to both sides, a raised dark hatch along the middle
    F = B.Frame((-.065, 0, 1.0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for s in (1, -1): k.plate(F, [(-.47, s * .15), (.47, s * .15), (.47, s * .34), (.31, s * .50), (-.31, s * .50), (-.47, s * .34)], .040, "red", wh=.012); k.bolts(F, [(x * .40, s * .20) for x in (1, -1)], r=.015, h=.054)
    k.rect(F, -.45, .45, -.125, .125, .030, "gun", wh=.010); k.rect(F, .10, .40, -.085, .085, .055, "gun", cut=.025, wh=.010); T.slats(k, F, -.38, .02, -.085, .085, 3, h=.050, mat="steel")
    # a pod on either flank, the gun's node lies in line with it
    for s in (1, -1):
        p, r = octo(-.52, .12, .53, .99, s * .48, .12), octo(-.44, .04, .60, .93, s * .77, .09); k.loft([p, r, octo(-.42, .02, .62, .91, s * .822, .08)], "black", cap0=False, wl=.010, wh=.016); wrap(k, at(p, r, .50), at(p, r, .97), range(8), .028, "red", inset=0, wh=.010)
        F = B.Frame((-.20, s * .822, .765), (1, 0, 0), (0, 0, 1), (0, s, 0)); hoop(k, F, 0, 0, .075, .125, .024, "steel", n=16, wh=.006); disc(k, F, 0, 0, .085, .008, "hole", n=16, low=False, wh=.002); k.bolts(F, [(x, z) for x in (-.165, .165) for z in (-.075, .075)], r=.013, h=.014)


main("grunt-proto-quad-hand", "hand-proto/vier", build, edge=.025, ao=.28)
