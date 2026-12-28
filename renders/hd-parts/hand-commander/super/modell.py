"""The super supercharge by hand (right arm of the Commanders 4 and 5): a tall narrow drum with a cog wheel in light steel on its flanks, lines of green light
between its hoops, three prongs with green light between them. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-commander")
from kitc import *


def build(k):
    k.group("gun", mirror=True); O = lambda f, x: [V((x, y * f, z - math.copysign((1 - f) * 1.0, z) if abs(z) > .6 else z * (1 - (1 - f) * .75))) for y, z in ((-.20, -1.04), (.20, -1.04), (.52, -.43), (.52, .43), (.20, 1.04), (-.20, 1.04), (-.52, .43), (-.52, -.43))]      # sides: 0 below, 2 right, 4 above, 6 left
    k.mid = V((.1, 0, 0)); k.loft([O(.42, -1.06), O(.86, -.97), O(.86, 1.17), O(.40, 1.25)], "black", wh=.022)
    for x0, x1, m in ((-.99, -.86, "steel"), (-.76, -.67, "gun"), (.86, .95, "gun"), (1.05, 1.20, "steel")): band(k, O, [(.84, x0), (1.0, x0), (1.0, x1), (.84, x1)], m)
    for x in (-.81, 1.00): band(k, O, [(.84, x - .055), (.945, x - .055), (.945, x + .055), (.84, x + .055)], "lamp", wh=.003)      # the light between the hoops
    # flanks: one steel plate folded over the three sides, on it the cog wheel; above and below louvres
    A, C = O(.86, -.62), O(.86, .81)
    for s, i in ((1, 2), (-1, 6)):
        wrap(k, A, C, (i,), .055, "steel", inset=.010, wh=.014)
        for j in (i - 1, (i + 1) % 8):
            wrap(k, A, C, (j,), .050, "gun", inset=.012, wh=.014); F, w0, w1, h = face(A, C, j); k.bolts(F, [(t * .20, u * .58) for t in (1, -1) for u in (1, -1)], r=.026, h=.070)
            k.rect(F, -.115, .115, -.40, .40, .062, "black", cut=.03, h0=.03, low=False, wh=.008); [k.rect(F, -.095, .095, -.36 + q * .125, -.285 + q * .125, .082, "steel", h0=.03, low=False, wh=.008) for q in range(6)]
        F = B.Frame((.095, s * .447, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); hoop(k, F, 0, 0, .275, .355, .100, "gun", n=20, wh=.010); disc(k, F, 0, 0, .275, .062, "black", h0=.03, n=20, low=False, wh=.004); disc(k, F, 0, 0, .205, .090, "steel", h0=.03, n=20, low=False, wh=.010)
        for t in range(12): q = 2 * math.pi * t / 12; e = .075; k.plate(F, [(math.cos(q - e) * .19, math.sin(q - e) * .19), (math.cos(q - e) * .258, math.sin(q - e) * .258), (math.cos(q + e) * .258, math.sin(q + e) * .258), (math.cos(q + e) * .19, math.sin(q + e) * .19)], .088, "steel", h0=.03, low=False, wh=.006)
        k.rect(F, -.030, .030, -.16, .33, .110, "gun", h0=.03, low=False, wh=.008); [k.rect(F, .025, .060, -.115 + q * .065, -.080 + q * .065, .104, "gun", h0=.03, low=False, wh=.005) for q in range(5)]
        for t in (1, -1): k.rect(F, *sorted((t * .43, t * .63)), -.035, .035, .068, "black", h0=.03, low=False, wh=.006); k.rect(F, *sorted((t * .45, t * .61)), -.016, .016, .078, "lamp", h0=.03, low=False, wh=.003); k.bolts(F, [(t * .57, u * .27) for u in (1, -1)], r=.030, h=.078)
    for i, z in ((0, -1), (4, 1)):
        wrap(k, A, C, (i,), .045, "gun", inset=.012, wh=.012); F = B.Frame((.095, 0, z * .90), (1, 0, 0), (0, 1, 0), (0, 0, z)); [k.rect(F, -.60 + q * .152, -.51 + q * .152, -.12, .12, .068, "black" if q % 2 else "steel", h0=.02, low=q % 2 == 0 and z > 0, wh=.010) for q in range(8)]
    # stepped faces behind and in front, as the original's nested outlines
    for x, f in ((-1.005, .76), (-1.030, .64), (-1.055, .52)): band(k, O, [(f - .07, x - .035), (f, x - .035), (f + .02, x + .02)], "gun", wh=.007, low=f == .64)
    for x, f in ((1.195, .76), (1.215, .64), (1.235, .52)): band(k, O, [(f + .02, x - .02), (f, x + .03), (f - .07, x + .03)], "gun", wh=.007, low=f == .64)
    # the prongs: above and below a wedge that thins to the front, in the middle a square one; light fills what lies between
    q = lambda x, y, z0, z1: [V((x, -y, z0)), V((x, y, z0)), V((x, y, z1)), V((x, -y, z1))]
    k.loft([q(1.18, .20, -.52, .52), q(1.58, .165, -.46, .46), q(1.70, .13, -.36, .36)], "lamp", cap0=False, wh=.004)
    k.loft([q(1.18, .235, -.19, .19), q(1.74, .235, -.20, .20), q(1.80, .245, -.215, .215), q(1.92, .235, -.205, .205)], "black", cap0=False, wh=.014)
    F = B.Frame((1.92, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(F, -.165, .165, -.140, .140, .012, "lamp", cut=.03, wh=.003); [k.rect(F, *w, .035, "steel", h0=-.02, low=False, wh=.006) for w in ((-.215, .215, .150, .190), (-.215, .215, -.190, -.150), (-.215, -.175, -.150, .150), (.175, .215, -.150, .150))]
    for s in (1, -1):
        k.loft([q(1.18, .235, *sorted((s * .42, s * .84))), q(1.46, .235, *sorted((s * .41, s * .80))), q(1.72, .225, *sorted((s * .39, s * .60))), q(1.90, .19, *sorted((s * .38, s * .47)))], "black", cap0=False, wh=.014)
        k.loft([q(1.52, .248, *sorted((s * .395, s * .775))), q(1.60, .245, *sorted((s * .39, s * .715)))], "steel", wh=.008)
        for z in (1, -1):      # ribs of light on the prongs' flanks
            G = B.Frame((1.33, s * .235, z * .615), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.rect(G, -.12, .13, -.115, .10, .010, "hole", low=False, wh=.003); [k.rect(G, -.11 + i * .085, -.055 + i * .085, -.115, .10, .030, "steel", low=False, wh=.006) for i in range(3)]
        G = B.Frame((1.46, s * .235, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.rect(G, -.22, .24, -.12, .12, .010, "lamp", low=False, wh=.003); [k.rect(G, -.22 + i * .098, -.170 + i * .098, -.14, .14, .034, "gun", low=False, wh=.006) for i in range(5)]


main("administrator-5-commander-supercharge-hand", FAMILY + "super", build, edge=.028, ao=.28, ext=.05, dist=.11)
