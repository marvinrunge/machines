"""Grunt 1 by hand: low wedge on four wheels, a small cabin, the gun's arm on the right. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *


def build(k):
    k.group("hull", mirror=True)
    yl = lambda x, z: .66 - .25 * (z + .31) / .42 if z > -.31 else .66 + .05 * (z + .31) / .34      # half width of the wedge and of the cabin at a height: plane flanks
    yc = lambda x, z: .41 - .16 * (z - .11) / .46
    both = lambda f, P: [V((x, s * f(x, z), z)) for x, z in P for s in (1, -1)]; q = lambda a, b: [V((*a[:1], -yl(*a), a[1])), V((a[0], yl(*a), a[1])), V((b[0], yl(*b), b[1])), V((b[0], -yl(*b), b[1]))]
    k.hull(both(yl, [(1.02, -.31), (.90, -.65), (-.55, -.65), (-1.02, -.31), (.37, .11), (-.99, .04)]), "black", wl=.012, wh=.02); low = k.mid.copy()
    # bonnet and nose are one folded plate, a bumper and two lamps below it; quiet, the emblem goes here
    k.skin([q((.39, .098), (1.02, -.31)), q((1.02, -.31), (.972, -.445))], .035, "red", inset=.022, wh=.012)
    F, h = slope((.90, -.65), (1.02, -.31), (1, 0, -.2)); k.rect(F, -.52, .52, -.15, -.02, .055, "gun", cut=.03, wh=.012); k.bolts(F, [(a, -.085) for a in (-.47, .47)], r=.016, h=.066)
    for s in (1, -1): k.rect(F, *sorted((s * .20, s * .40)), -.125, -.045, .070, "lamp", h0=.03, cut=.02, wh=.006, low=False)
    T.slats(k, F, -.14, .14, -.135, -.035, 3, h=.066, mat="steel")
    # the flanks: red shoulder plates over the wheels, louvres between them; the axles
    for s in (1, -1):
        P = [V((x, s * yl(x, z), z)) for x, z in ((1.0, -.31), (-1.02, -.31), (-.99, .04), (.37, .11))]; k.mid = low
        k.panel(P, "red", inset=.018, h=.03, clip=[((1, 0, 0), .16, 1.1)], wh=.010); k.panel(P, "red", inset=.018, h=.03, clip=[((1, 0, 0), -1.1, -.18)], wh=.010, bolts=.014, bolt_in=.04)
        F = B.Frame((-.01, s * yl(0, -.14), -.14), (1, 0, 0), V((0, -s * .25, .42)).normalized(), (0, s, .5)); T.slats(k, F, -.13, .13, -.13, .13, 4, h=.045, mat="steel")
        for x in (.75, -.75): k.tube((x, s * .56, -.37), (x, s * .80, -.37), .15, "steel", n=12, r2=.12, cap0=False, wh=.01); k.tube((x, s * .56, -.37), (x, s * .69, -.37), .21, "gun", n=8, cap0=False, wh=.014)
    # the tail: two red bars round the original's black grooves, a grille and lamps under them
    F, h = slope((-1.02, -.31), (-.99, .04), (-1, 0, 0))
    for b0, b1, w0, w1 in ((-.165, -.03, .64, .57), (.005, .155, .55, .465)): k.plate(F, [(-w0, b0), (w0, b0), (w1, b1), (-w1, b1)], .035, "red", wh=.012)
    F, h = slope((-.55, -.65), (-1.02, -.31), (-1, 0, -1)); T.slats(k, F, -.24, .24, -.16, .16, 5, h=.05, mat="steel", frame="gun", w=.035)
    for s in (1, -1): T.lamp(k, F, *sorted((s * .39, s * .52)), .02, .12, h=.05, w=.025)
    # the cabin: two red half shells over roof and back, a dark channel with louvres between them, a dark screen behind the eye box
    k.hull(both(yc, [(.37, .11), (-.99, .04), (.14, .57), (-.11, .625)]) + [V((-.3, s * .3, -.05)) for s in (1, -1)], "black", wl=.010, wh=.016); k.mid = V((-.25, 0, .15))
    for s in (1, -1):
        r = lambda x, z, y=None: V((x, s * (yc(x, z) if y is None else y), z))
        k.skin([[r(.14, .57, .055), r(.14, .57), r(-.11, .625), r(-.11, .625, .055)], [r(-.11, .625, .055), r(-.11, .625), r(-.96, .06), r(-.96, .06, .055)]], .032, "red", inset=.012, wh=.010)
        k.skin([[r(.37, .11), r(.14, .57), r(-.11, .625), r(-.99, .04)]], .032, "red", inset=.022, wh=.010)
        F = B.Frame(r(-.42, .20), (1, 0, 0), V((0, -s * .16, .46)).normalized(), (0, s, .3)); chevron(k, F, 0, -.078, .15, .081, .038, "black", gap=-.001, low=False); chevron(k, F, 0, -.06, .13, .045, .043, "lamp", gap=.035)
    F, h = slope((-.99, .04), (-.11, .625), (-1, 0, 1)); T.slats(k, F, -.045, .045, -.42, .20, 11, h=.028, mat="steel")
    F, h = slope((.37, .11), (.14, .57), (1, 0, .5)); k.plate(F, [(-.36, -.24), (.36, -.24), (.225, .235), (-.225, .235)], .022, "gun", wh=.008); k.plate(F, [(-.255, .13), (.255, .13), (.225, .235), (-.225, .235)], .05, "red", wh=.010)
    for s in (1, -1): T.slats(k, F, *sorted((s * .215, s * .29)), -.19, .05, 5, h=.045, mat="steel")
    # the arm the gun sits on
    k.group("arm"); a, b = octo(-.26, .20, .10, .50, .24), octo(-.20, .16, .36, .70, .50); k.loft([a, b, octo(-.17, .13, .40, .68, .56)], "black", cap0=False, wl=.01, wh=.018)
    wrap(k, at(a, b, .42), at(a, b, .90), range(8), .028, "red", inset=0, wh=.010); wrap(k, at(a, b, .96), at(a, b, 1.05), range(8), .02, "steel", inset=0, wh=.006)


main("aggressor-1-grunt-hand", "grunt1", build)
