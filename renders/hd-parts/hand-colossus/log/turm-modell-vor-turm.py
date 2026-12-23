"""The Colossus's head after colossus-g.png: a fat round helmet on a low plinth: big red shells with narrow seams, a dark crown band with yellow bars, a glowing visor, yellow louvres under the cheeks,
the wide collar of the top launcher. Hip space. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-colossus")
from ckit import *
H = Body([plan(5.62, 4.55, -3.75, 3.15), plan(5.90, 4.95, -4.00, 3.42), plan(7.02, 5.25, -4.15, 3.50), plan(7.88, 4.95, -4.00, 3.38), plan(8.72, 4.05, -3.35, 2.86), plan(9.36, 2.85, -2.45, 2.02), plan(9.66, 1.95, -1.45, 1.35)], (.4, 0, 7.0))


def build(k):
    k.group("turm", mirror=True); X = (1, -1); k.loft(H.R, "black", cap0=False, wh=.05); k.mid = H.mid
    # the plinth it turns on: dark, a red apron in front, vents
    p = Body([plan(5.02, 5.65, -4.30, 3.85), plan(5.48, 5.50, -4.20, 3.75), plan(5.66, 5.15, -4.00, 3.50)], (.4, 0, 5.2)); k.loft(p.R, "black", cap0=False, cap1=False, wh=.05)
    p.plate(k, (0, 1), .06, .94, .09, "red", wh=.03); p.plate(k, (15,), .06, .94, .09, "red", wh=.03, low=False); p.plate(k, (2, 3), .10, .92, .06, "gun", wh=.025, low=False); p.plate(k, (4, 5, 6), .10, .92, .06, "gun", wh=.025, low=False)
    vent(k, p.fr(15, .5, .5), -.62, .62, -.11, .11, 3, h=.13, mat="steel", w=.06)
    # the helmet's great shells, from the brow over the top
    top = 5.93; H.plate(k, (0, 1, 2), 3.05, top, .11, "red", .02, .03, inset=.03, wh=.040, fold=1.8); H.plate(k, (4, 5, 6), 3.05, top, .11, "red", .03, .03, inset=.03, wh=.040, fold=1.8); H.plate(k, (7,), 3.05, 5.0, .08, "gun", .03, .03, inset=.03, wh=.03)
    k.mid = H.mid; k.skin(H.sheet(15, .02, .98, 3.05, top), .15, "red", inset=.03, wh=.045, fold=1.8)      # the middle one a little prouder
    for j, L in ((0, ((.12, 3.18), (.12, 4.0), (.14, 4.9))), (2, ((.84, 3.18), (.84, 4.0), (.80, 4.9))), (4, ((.16, 3.18), (.16, 4.0), (.20, 4.9))), (6, ((.86, 3.18), (.86, 4.0)))): H.bolts(k, j, L, r=.060, h=.150)
    # the crown band across the top: dark, two yellow bars on each side in steel frames
    H.plate(k, (3,), 3.03, top, .16, "gun", .05, .05, inset=.02, wh=.035, fold=1.6)
    for sd in X:
        for u0, u1 in ((.17, .42), (.58, .83)):
            k.mid = H.mid; k.skin(H.cells(3, sd, u0 - .035, u1 + .035, 3.32, 5.58), .205, "steel", inset=0, h0=.05, wh=.018, low=False); k.skin(H.cells(3, sd, u0, u1, 3.40, 5.50), .235, "yellow", inset=0, h0=.05, wh=.014, low=False)
    H.bolts(k, 3, [(u, v) for u in (.10, .90) for v in (3.18, 4.1, 5.0)], r=.055, h=.20)
    # the cheeks: one big red plate from beside the visor to the band's foot (quiet: room for the emblem), the rear quarter dark with two yellow bars
    H.plate(k, (1, 2, 3), 2.04, 2.96, .12, "red", .10, .20, inset=.03, wh=.040, fold=1.6); H.plate(k, (4, 5), 1.10, 2.96, .10, "red", .12, .04, inset=.03, wh=.035, fold=1.6); H.plate(k, (6,), 1.10, 2.96, .07, "gun", .03, .03, inset=.03, wh=.03)
    H.bolts(k, 1, [(.22, 2.14), (.22, 2.86)], r=.060, h=.155); H.bolts(k, 3, [(.72, 2.14), (.72, 2.86), (.04, 2.86), (.04, 2.14)], r=.060, h=.155); H.bolts(k, 5, [(.86, 1.22), (.86, 2.84)], r=.060, h=.14)
    for sd in X:
        F = H.F(4, sd, .60, 1.72)
        for b in (-.16, .16): k.rect(F, -.42, .42, b - .11, b + .11, .125, "gun", h0=.05, cut=.05, wh=.014, low=False); k.rect(F, -.36, .36, b - .065, b + .065, .150, "yellow", h0=.06, cut=.03, wh=.010, low=False)
    # under the cheeks: yellow louvres round the corner; behind them a dark bay with a ladder and a grille
    for j, us in ((1, (.12, .98)), (2, (.02, .98))):
        for sd in X:
            k.mid = H.mid; k.skin(H.cells(j, sd, *us, 1.10, 1.94), .040, "hole", inset=0, wh=.006, low=False)
            for i in range(4):
                v = 1.14 + i * .20; a, b, c, d = (H.at(j, sd, u, w) for u, w in ((us[0] + .02, v), (us[1] - .02, v), (us[1] - .02, v + .13), (us[0] + .02, v + .13))); n = H.F(j, sd, .5, 1.5).n; k.loft([[a - n * .02, b - n * .02, c - n * .02, d - n * .02], [a + n * .13, b + n * .13, c + n * .07, d + n * .07]], "yellow", cap0=False, wh=.018, low=False)
    H.plate(k, (3,), 1.10, 1.94, .06, "gun", .03, .03, inset=.03, wh=.025, low=False)
    for sd in X:
        F = H.F(3, sd, .22, 1.52); [k.rect(F, a - .035, a + .035, -.50, .50, .19, "steel", h0=.02, wh=.014, low=False) for a in (-.24, .24)]; [k.rect(F, -.24, .24, b - .03, b + .03, .17, "steel", h0=.10, wh=.012, low=False) for b in (-.36, -.12, .12, .36)]
        vent(k, H.F(3, sd, .66, 1.52), -.72, .72, -.30, .30, 5, h=.12, mat="steel", w=.08)
    # the face: a red jaw drawn round the front, the dark visor sunk under the brow, light in its slits
    H.plate(k, (15,), 1.10, 1.94, .10, "gun", .03, .03, inset=.03, wh=.03, low=False)
    k.mid = H.mid; f = H.cells(0, -1, 0, .92, 2.04, 2.96) + H.sheet(15, 0, 1, 2.04, 2.96) + H.cells(0, 1, 0, .92, 2.04, 2.96); k.skin(f, .10, "gun", inset=.02, wh=.035, fold=1.6); f = H.cells(0, -1, 0, .86, 1.08, 2.02) + H.sheet(15, 0, 1, 1.08, 2.02) + H.cells(0, 1, 0, .86, 1.08, 2.02); k.skin(f, .15, "red", inset=.03, wh=.040, fold=1.6)
    G = H.fr(15, .5, 2.5); up = lambda x: abs(x) * .10      # the two slits rise a little to the sides
    for sd in X:
        for b0, b1, a1 in ((.02, .22, 1.16), (-.24, -.12, .98)):
            q = lambda i, a: [(sd * (.12 + i), b0 + i + up(.12)), (sd * (a - i), b0 + i + up(a)), (sd * (a - i), b1 - i + up(a)), (sd * (.12 + i), b1 - i + up(.12))]; k.plate(G, q(-.060, a1), .150, "steel", h0=.05, wh=.014, low=False); k.plate(G, q(-.015, a1), .154, "hole", h0=.08, wh=.003, low=False); k.plate(G, q(.012, a1), .160, "lamp", h0=.10, wh=.004, low=False)
    j = H.fr(15, .5, 1.5); vent(k, j, -.80, .80, -.16, .16, 3, h=.19, mat="gun", w=.07); k.bolts(j, [(s * 1.08, b) for s in X for b in (-.34, .36)], r=.060, h=.185)
    # behind: a big ribbed cooler between dark cheeks, a yellow bar over it
    F = H.fr(7, .5, 1.5); T.slats(k, F, -.95, .95, -.42, .44, 5, h=.16, mat="steel", frame="gun", w=.10); F = H.fr(7, .5, 2.5); k.rect(F, -1.02, 1.02, -.15, .15, .10, "yellow", wh=.03); k.bolts(F, [(s * 1.02, .32) for s in X], r=.05, h=.06)
    # the collar of the top launcher: a wide steel ring standing out of the crown, its turntable closed
    c = V((.37, 0, 0)); u = (0, 0, 1); drum(k, c, u, [(9.10, 1.52), (9.62, 1.46), (9.80, 1.30)], "red", n=16, wh=.03); drum(k, c, u, [(9.62, 1.22), (10.04, 1.22), (10.10, 1.16), (10.10, .98), (9.98, .94)], "steel", n=16, wh=.025, coarse=[(9.62, 1.22), (10.10, 1.19), (10.10, .96), (9.94, .94)]); drum(k, c, u, [(9.90, .97), (10.00, .97)], "black", n=16, wh=.01, cap1=True)
    drum(k, c, u, [(9.98, .78), (10.28, .78), (10.34, .70)], "gun", n=12, cap1=True, wh=.02, coarse=[(9.98, .78), (10.34, .74)]); F = B.Frame(c + V((0, 0, 10.10)), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.bolts(F, [(1.07 * math.cos(t), 1.07 * math.sin(t)) for t in (i * math.pi / 6 + .26 for i in range(12))], r=.045, h=.035)


run("aggressor-5-ballista-dome-hand", "turm", build)
