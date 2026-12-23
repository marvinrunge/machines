"""Sentry 3 (two multi launchers, the Commander 4's): foot and turning body by hand. extra = the original's navy band. -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from turm_teile import *


def build(k):
    k.group("hip"); c = dict(corner=True); k.loft([ring(.98, 0, **c), ring(.98, .06, **c), ring(.92, .10, **c)], "black", cap0=False, wh=.016); a, b = ring(.82, .08, **c), ring(.65, 1.40, **c); k.loft([a, b, ring(.56, 1.58, **c), ring(.44, 1.78, **c)], "black", cap0=False, wl=.02, wh=.03)
    # four big plates, each folded round a corner of the foot, the navy band and a red collar all the way round
    for i in (-1, 1, 3, 5): wrap(k, at(a, b, .08), at(a, b, .68), (i, i + 1), .05, "red", inset=.018, wh=.022)
    wrap(k, at(a, b, .73), at(a, b, .83), range(8), .045, "extra", inset=0, wh=.014); wrap(k, at(a, b, .87), at(a, b, .985), range(8), .055, "red", inset=0, wh=.016)
    for i in range(8): F, w0, w1, h = face(a, b, i); s = -1 if i % 2 else 1; k.bolts(F, [(s * (w0 - .07), -.46), (s * w1 * .8, .16)], r=.020, h=.07)
    for i in (1, 5): F, w0, w1, h = face(a, b, i); T.slats(k, F, -.13, .13, -.30, .02, 4, h=.085, mat="steel", frame="gun", w=.03, low=False)
    k.group("body", place=(0, 0, 1.66)); k.loft([ring(.46, -.10), ring(.56, .16)], "black", cap0=False, wh=.02)
    P = [(.54, .10), (.63, .62), (.58, 1.12), (.42, 1.46), (.06, 1.68), (-.40, 1.62), (-.62, 1.42), (-.65, 1.00), (-.63, .50), (-.54, .10)]; prism(k, P, -.69, .69, "black", wl=.02, wh=.035)
    # the original's face: a red shield over the whole height, a dark slatted eye on either side of it, the crown in one piece
    for g in (range(0, 2), range(7, 9)): fold(k, P, g, -.30, .30, .065, "red", wh=.022)
    fold(k, P, range(2, 7), -.67, .67, .06, "red", wh=.024)
    for s in (1, -1):
        F = B.Frame((.605, s * .495, .84), (0, 1, 0), (-.10, 0, 1), (1, 0, 0)); T.slats(k, F, -.13, .13, -.18, .20, 5, h=.075, mat="steel", field="lamp", low=True, frame="gun", w=.03)
        F = B.Frame((.585, s * .49, .36), (0, 1, 0), (.173, 0, 1), (1, 0, 0)); k.rect(F, -.17, .17, -.24, .20, .055, "red", cut=.04, wh=.018); F = B.Frame((-.64, s * .49, .75), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.rect(F, -.17, .17, -.55, .22, .05, "red", cut=.04, wh=.018)
    F = B.Frame((.585, 0, .36), (0, 1, 0), (.173, 0, 1), (1, 0, 0)); T.slats(k, F, -.17, .17, -.22, .02, 4, h=.10, mat="yellow"); F2 = B.Frame((.605, 0, .84), (0, 1, 0), (-.10, 0, 1), (1, 0, 0)); T.lamp(k, F2, -.16, .16, .14, .19, h=.10, frame="gun", w=.03)
    k.bolts(F2, [(s * .25, y) for s in (1, -1) for y in (-.18, .23)], r=.020, h=.08); F3 = B.Frame((-.645, 0, .75), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); T.slats(k, F3, -.18, .18, -.48, 0, 6, h=.095, mat="steel")
    for s in (1, -1):
        r = [cross(.40, .62, s * .66, -.09, .90), cross(.40, .62, s * .98, -.09, .90), cross(.30, .48, s * 1.12, -.09, .90)]; k.loft(r, "black", cap0=False, wh=.02)
        wrap(k, at(r[0], r[1], .22), at(r[0], r[1], .92), range(8), .045, "red", inset=0, wh=.016); k.tube((-.09, s * 1.05, .90), (-.05, s * 1.75, .90), .24, "steel", n=12, wh=.012, cap0=False)
    for y in (-.27, .27): M.blade(k, [(-.10, y - .02, 1.55), (.10, y - .02, 1.55), (.045, y, 3.20), (-.01, y, 3.20)], th=.04, mat="red", inlay="black")


main("emplacement-sentry-3", "wacht3", build, show=(("hip", [(0, 0, 0)]), ("body", [(0, 0, 1.66)])))
