"""Treachery by hand (Commander 4, right arm): a ribbed six-sided drum, six jaws round a red furnace, a glowing spear in its middle. The rig's place is
y .15 further out (einheit.json: y0.15). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-commander")
from kitc import *
S6 = [(math.cos(math.pi / 6 + i * math.pi / 3), math.sin(math.pi / 6 + i * math.pi / 3)) for i in range(6)]      # corners up and down, flats at +-y


def build(k):
    k.group("gun", mirror=True); O = lambda r, x: [V((x, r * a, r * b)) for a, b in S6]; k.mid = V((-.2, 0, 0))
    k.loft([O(.40, -.96), O(.66, -.80), O(.68, .20)], "black", cap1=False, wh=.020)
    for x0, x1 in ((-.80, -.70), (-.36, -.24), (.10, .22)): band(k, O, [(.60, x0), (.755, x0), (.755, x1), (.60, x1)], "steel" if x0 < 0 else "gun")
    # between the hoops: ribs on every side in the rear bay, plates with a slit of light in the front one
    for i in range(6):
        A, C = O(.68, -.70), O(.68, -.36); F, w0, w1, h = face(A, C, i); L = F.u.x if abs(F.u.x) > .5 else 0; F = B.Frame(F.o, (1, 0, 0), F.u, F.n)
        for j in range(5): k.rect(F, -.17, .17, -.27 + j * .118, -.205 + j * .118, .042, "steel" if j % 2 else "gun", h0=-.02, low=False, wh=.010)
        k.rect(F, -.17, .17, -.34, .34, .020, "black", low=False, wh=.004)
        A, C = O(.68, -.24), O(.68, .10); F = face(A, C, i)[0]; F = B.Frame(F.o, (1, 0, 0), F.u, F.n); k.rect(F, -.155, .155, -.28, .28, .050, "red", cut=.045, wh=.014); k.rect(F, -.10, .10, -.045, .045, .062, "black", h0=.02, low=False, wh=.006); k.rect(F, -.080, .080, -.020, .020, .074, "lamp", h0=.03, low=False, wh=.003); k.bolts(F, [(t * .115, u * .20) for t in (1, -1) for u in (1, -1)], r=.018, h=.066)
        F = face(O(.76, -.80), O(.76, -.70), i)[0]; k.bolts(F, [(t * .26, 0) for t in (1, -1)], r=.024, h=.022); F = face(O(.76, -.36), O(.76, -.24), i)[0]; k.bolts(F, [(t * .26, 0) for t in (1, -1)], r=.024, h=.022)
    # the back: steps to a steel cap
    for x, r in ((-.865, .57), (-.915, .49)): band(k, O, [(r - .06, x - .035), (r, x - .035), (r + .02, x)], "gun", wh=.008)
    k.loft([ringx(.24, -.95, n=12), ringx(.22, -1.00, n=12), ringx(.10, -1.00, n=12), ringx(.09, -.96, n=12)], "steel", cap0=False, cap1=False, wh=.010)
    # the furnace: a deep funnel that glows between dark hexagons
    k.loft([O(.67, .10), O(.44, .13), O(.10, .16)], "lamp", cap0=False, wh=.004)
    for r in (.56, .44, .32): band(k, O, [(r, .10), (r, .185), (r - .055, .185), (r - .055, .10)], "black", wh=.006, low=r == .44)
    # six jaws with open slits between them, their inner faces alight
    for i in range(6):
        P = lambda r, x, e: [V((x, *p)) for p in (lambda a, b: ((a[0] + (b[0] - a[0]) * e) * r, (a[1] + (b[1] - a[1]) * e) * r))(*[S6[(i + j) % 6] for j in (0, 1)]) and [[(S6[i][q] + (S6[(i + 1) % 6][q] - S6[i][q]) * t) * r for q in (0, 1)] for t in (e, 1 - e)]]
        def ringj(x, r, t, e): a, b = P(r, x, e); c, d = P(r - t, x, e); return [a, b, d, c]
        k.loft([ringj(.16, .74, .10, .10), ringj(.46, .73, .10, .12), ringj(.72, .60, .10, .13), ringj(.86, .56, .07, .17)], "black", wh=.012, cap0=False); k.mid = V((.4, 0, 0))
        a, b = P(.74, .24, .20); c, d = P(.732, .44, .20); k.skin([[a, b, d, c]], .030, "gun", inset=.0, wh=.010); a, b = P(.725, .48, .16); c, d = P(.605, .70, .17); k.skin([[a, b, d, c]], .035, "steel", inset=.0, wh=.010)
        k.mid = V((.4, 0, 0)); a, b = P(.632, .22, .16); c, d = P(.625, .46, .17); e, f = P(.500, .72, .20); g, h = P(.488, .82, .23); n = [-(p - V((p.x, 0, 0))).normalized() for p in (a, b)]; k.solid([a, b, c, d, e, f, g, h] + [p - V((0, p.y, p.z)).normalized() * .018 for p in (a, b, c, d, e, f, g, h)], [(8, 9, 11, 10), (10, 11, 13, 12), (12, 13, 15, 14), (0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (0, 1, 9, 8), (6, 7, 15, 14), (0, 2, 10, 8), (2, 4, 12, 10), (4, 6, 14, 12), (1, 3, 11, 9), (3, 5, 13, 11), (5, 7, 15, 13)], "lamp", wh=.003, hide=(3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13))
    # the spear, a steel collar at its root
    k.loft([ringx(.25, .15, n=12), ringx(.25, .30, n=12), ringx(.20, .33, n=12), ringx(.17, .28, n=12)], "steel", cap0=False, cap1=False, wh=.010); Q = lambda r, x: [V((x, r * a, r * b)) for a, b in S6]; k.loft([Q(.155, .20), Q(.165, .74), Q(.05, .97)], "lamp", cap0=False, wh=.006)
    # the original's barbs: swept back from the rear hoop
    for i in (0, 2, 3, 5):
        a, b = S6[i]; p = lambda r, x: V((x, a * r, b * r)); M.blade(k, [p(.72, -.62), p(.72, -.76), p(.98, -1.12), p(.80, -.72)], th=.045, mat="red")


main("administrator-4-commander-treachery-hand", FAMILY + "verrat", build, edge=.024, ao=.24, ext=.045, dist=.10)
