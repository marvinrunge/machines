"""Turret 3 (two pulse rifles, the Overseer's): foot, turning body, shoulder by hand. extra = the original's navy band. -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from turm_teile import *


def build(k):
    k.group("hip"); k.loft([ring(1.03, 0), ring(1.03, .08), ring(.96, .14)], "black", cap0=False, wh=.02); a, b = ring(.83, .10), ring(.63, 1.30); k.loft([a, b, ring(.56, 1.42), ring(.46, 1.60)], "black", cap0=False, wl=.02, wh=.03)
    for s in ((-2, -1, 0), (2, 3, 4)): wrap(k, at(a, b, .10), at(a, b, .66), s, .055, "red", inset=.018, wh=.022)
    wrap(k, at(a, b, .71), at(a, b, .83), range(8), .05, "extra", inset=0, wh=.014); wrap(k, at(a, b, .87), at(a, b, .985), range(8), .055, "red", inset=0, wh=.016)
    for i in (1, 5): F, w0, w1, h = face(a, b, i); T.slats(k, F, -.20, .20, -.42, .10, 6, h=.07, mat="steel", field="lamp", frame="gun", w=.04)
    for i in (-2, -1, 0, 2, 3, 4): F, w0, w1, h = face(a, b, i); k.bolts(F, [(s * (w0 - .10), -.42) for s in (1, -1)] + ([(s * (w1 - .02), .12) for s in (1, -1)] if i in (-1, 3) else []), r=.020, h=.075)
    k.group("body", place=(0, 0, 1.65)); k.loft([ring(.40, -.18), ring(.52, .06)], "black", cap0=False, wh=.02)
    P = [(.50, .02), (.55, .62), (.42, 1.02), (.14, 1.26), (-.16, 1.26), (-.50, 1.04), (-.57, .62), (-.52, .02)]; prism(k, P, -.60, .60, "black", wl=.02, wh=.035)
    # two big red half shells from the chest over the crown to the back, the yellow band between them, a dark screen in the right one
    for s in (1, -1): fold(k, P, range(0, 7), *sorted((s * .145, s * .585)), .055, "red", wh=.022)
    fold(k, P, range(0, 7), -.125, .125, .035, "yellow", inset=.012, wh=.012)
    for y in (-.05, .05): fold(k, P, range(0, 7), y - .012, y + .012, .042, "black", inset=0, wh=.003, low=False)
    F = B.Frame((.525, .36, .32), (0, 1, 0), (.083, 0, 1), (1, 0, 0)); k.rect(F, -.13, .13, -.13, .15, .09, "gun", cut=.03, wh=.014); k.rect(F, -.095, .095, -.095, .115, .10, "hole", h0=.05, wh=.004, low=False)
    for i in range(3): k.rect(F, -.075, .075, -.07 + i * .06, -.045 + i * .06, .108, "lamp", h0=.05, wh=.004, low=False)
    F = B.Frame((-.545, 0, .32), (0, 1, 0), (-.083, 0, 1), (-1, 0, 0)); [T.slats(k, F, *sorted((s * .20, s * .50)), -.15, .17, 5, h=.085, mat="steel", low=False) for s in (1, -1)]
    F = B.Frame((.53, 0, .32), (0, 1, 0), (.083, 0, 1), (1, 0, 0)); k.bolts(F, [(y, z) for y in (-.21, -.52) for z in (-.22, .22)], r=.020, h=.07)
    for s in (1, -1):
        r = [cross(.42, .42, s * .58, -.06, .63), cross(.42, .42, s * .86, -.06, .63), cross(.34, .34, s * .98, -.06, .63)]; k.loft(r, "black", cap0=False, wh=.02)
        wrap(k, at(r[0], r[1], .30), at(r[0], r[1], .92), range(8), .04, "red", inset=0, wh=.014); k.tube((-.06, s * .94, .63), (-.06, s * 1.34, .63), .20, "steel", n=12, wh=.012, cap0=False)
    for y in (-.30, .30): M.blade(k, [(-.06, y - .02, 1.18), (.09, y - .02, 1.18), (.045, y, 2.22), (.015, y, 2.22)], th=.035, mat="red", inlay="black")
    k.group("schulter", place=(0, 1.41, 2.28)); S = [(-.26, -.63), (.18, -.63), (.32, -.42), (.44, .28), (.36, .50), (.10, .66), (-.30, .68), (-.50, .54), (-.50, .30), (-.36, -.42)]; g = lambda f, x: [Vector((x, y * f, z * f)) for y, z in S]
    R = [g(.86, -.58), g(1, -.47), g(1, .47), g(.86, .58)]; k.loft(R, "black", wh=.03)
    for x0, x1, m, h in ((0, .33, "red", .05), (.36, .64, "yellow", .062), (.67, 1., "red", .05)): wrap(k, at(R[1], R[2], x0), at(R[1], R[2], x1), range(8), h, m, inset=.012, wh=.02)
    for f, x in ((1, .58), (-1, -.58)): F = B.Frame((x, -.02, .26), (0, 1, 0), (0, 0, 1), (f, 0, 0)); k.rect(F, -.28, .27, .02, .24, .035, "red", cut=.06, wh=.014)


main("emplacement-turret-3", "turm3", build, show=(("hip", [(0, 0, 0)]), ("body", [(0, 0, 1.65)]), ("schulter", [(0, 1.41, 2.28)])))
