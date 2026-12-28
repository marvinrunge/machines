"""Multi launcher of the Knights 4 and 5 by hand, in the space of mult4.cdf (mult3.cdf is the same turned by 90 degrees, 1.2 times as large: nachher.py). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-knights45")
from kit45 import *


def build(k):
    k.stripe = ((1, 1, 1), .30); k.group("kasten", mirror=True); f = lambda x: (x + .43) / 1.99
    def R(x, d=0., c=.10): t = f(x); w, z0, z1 = .70 + .30 * t - d, -.43 - .20 * t + d, .50 + .20 * t - d; return [V((x, y, z)) for y, z in ((-w + c, z0), (w - c, z0), (w, z0 + c), (w, z1 - c), (w - c, z1), (-w + c, z1), (-w, z1 - c), (-w, z0 + c))]      # sides: 0 below, 2 right, 4 above, 6 left
    k.loft([R(-.46, .05), R(-.40), R(1.50), R(1.54, .10)], "black", wh=.025); k.mid = V((.5, 0, .03))
    # red sleeve in two parts, a yellow band between them, the hazard bezel in front and behind
    wrap(k, R(-.27), R(.22), range(8), .05, "red", inset=0, wh=.022); wrap(k, R(.38), R(1.27), range(8), .05, "red", inset=0, wh=.024); wrap(k, R(.265), R(.335), range(8), .035, "yellow", inset=0, wh=.010)
    k.loft([R(1.32, -.035), R(1.60, -.035), R(1.655, .035), R(1.63, .085)], "stripe", cap0=False, cap1=False, wh=.012); k.loft([R(-.40, -.03), R(-.31, -.03)], "stripe", cap0=False, cap1=False, wh=.010)
    # six launch tubes in a dark plate
    F = B.Frame((1.54, 0, .035), (0, 1, 0), (0, 0, 1), (1, 0, 0)); n = 12; box = lambda x: [V((x, y0 + dy, .035 + z0 + dz)) for t in range(n) for q in [(math.cos(2 * math.pi * t / n), math.sin(2 * math.pi * t / n))] for m in [1 / max(abs(q[0]) / .2925, abs(q[1]) / .275)] for dy, dz in [(q[0] * m, q[1] * m)]]
    for y in (-.585, 0, .585):
        for z in (-.275, .275):
            y0, z0 = y, z; g = lambda q, x: ringx(q, x, y, .035 + z, 12); k.loft([box(1.56), box(1.645), g(.228, 1.645), g(.228, 1.56)], "gun", cap0=False, cap1=False, hide=[*range(12), *range(24, 36)], wh=.010); k.loft([g(.250, 1.60), g(.244, 1.735), g(.188, 1.735), g(.165, 1.56)], "steel", cap0=False, cap1=False, wh=.012); k.loft([g(.18, 1.54), g(.18, 1.565)], "hole", cap0=False, hide=range(12), wh=.003)
    k.bolts(F, [(y, z) for y in (-.29, .29) for z in (-.49, 0, .49)], r=.028, h=.125)
    # above: the original's ribs, longer from one to the next, and two dark hatches; on the flanks upright ribs
    Up = B.Frame((.8, 0, .50 + .20 * f(.8)), V((1, 0, .1005)).normalized(), (0, 1, 0), (0, 0, 1)); Dn = B.Frame((.8, 0, -.43 - .20 * f(.8)), V((1, 0, -.1005)).normalized(), (0, 1, 0), (0, 0, -1))
    for s in (1, -1):
        for i in range(4): y = .10 + i * .17; k.plate(Up, [(-.34 + i * .10, s * y), (.36, s * y), (.36, s * (y + .085)), (-.34 + i * .10, s * (y + .085))], .105, "red", h0=.03, taper=.016, wh=.016)
        Sd = B.Frame((.8, s * (.70 + .30 * f(.8)), .035), V((1, s * .1508, 0)).normalized(), (0, 0, 1), (0, s, 0)); k.plate(Sd, [(-.34, -.36), (.38, -.38), (.38, .40), (-.34, .38)], .075, "gun", h0=.03, wh=.016)
        for i in range(5): x = -.27 + i * .125; k.plate(Sd, [(x, -.31), (x + .075, -.31), (x + .075, .33), (x, .33)], .105, "red", h0=.03, taper=.012, wh=.012, low=False)
        k.bolts(Sd, [(-.62, -.24), (-.62, .28), (-.92, -.20), (-.92, .24)], r=.026, h=.07); k.bolts(Up, [(-.62, s * .62), (-.92, s * .55), (.40, s * .83)], r=.026, h=.07)
    k.rect(Up, -.96, -.66, -.34, .34, .075, "gun", cut=.05, h0=.03, wh=.014); T.slats(k, Up, -.92, -.70, -.28, .28, 5, h=.095, mat="steel", low=False); k.rect(Dn, -.60, .20, -.34, .34, .09, "gun", cut=.06, h0=.0, wh=.018)
    # the back: a grate and four steel vanes with their hazard ends
    F = B.Frame((-.46, 0, .035), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); T.slats(k, F, -.56, .56, -.36, .36, 6, h=.05, mat="gun", low=False)
    for s in (1, -1): T.hazard(k, (-.44, s * .67, -.36), (-.44, s * .67, .43), (-1.11, s * .98, .24), (-1.11, s * .98, -.17), th=.05, share=.50)
    for z, b in ((.47, .75), (-.40, -.68)): T.hazard(k, (-.44, -.60, z), (-.44, .60, z), (-1.05, .32, b), (-1.05, -.32, b), th=.05, share=.50)


main("multi-launcher-hand", FAMILY + "multi", build, edge=.030, ao=.30, ext=.05, dist=.11)
