"""The Grunt 3's heavy bolter by hand (the right one, the left is its mirror image): shoulder shell, gun with its magazine, the sliding barrels. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *


def build(k):
    # the shell: a tapered box round the x axis, small at the back; outside (y+) the original's rows of dark slots
    k.group("schulter"); S = [(-.27, -.64), (.10, -.64), (.46, -.27), (.50, .50), (.36, .64), (-.14, .64), (-.42, .50), (-.46, -.40)]; g = lambda f, x, dz=0., dy=0.: [V((x, y * f + dy, z * f + dz)) for y, z in S]
    R = [g(.52, -.84, .06, -.02), g(.90, -.52, .02), g(1, -.30), g(1, .46), g(.90, .54)]; k.loft(R, "black", wl=.014, wh=.024); k.mid = V((0, 0, 0))
    wrap(k, R[0], R[1], range(8), .035, "red", inset=.018, wh=.014)
    for sides in ((7, 0), (1, 2), (3, 4), (5, 6)): wrap(k, at(R[2], R[3], .0), at(R[2], R[3], .80), sides, .045, "red", inset=.016, wh=.016)
    wrap(k, at(R[2], R[3], .85), at(R[2], R[3], .985), range(8), .055, "yellow", inset=0, wh=.012)
    F = B.Frame((0, .48, .11), (1, 0, 0), V((0, .052, 1)).normalized(), (0, 1, 0))      # the outer face
    for i in range(3):
        for b0, b1 in ((-.29, -.02), (.05, .32)): a = -.21 + i * .17; k.rect(F, a, a + .11, b0, b1, .062, "gun", h0=.02, cut=.025, wh=.008); k.rect(F, a + .022, a + .088, b0 + .03, b1 - .03, .068, "hole", h0=.03, cut=.015, low=False, wh=.003)
    F = B.Frame((.08, .11, .64), (1, 0, 0), (0, 1, 0), (0, 0, 1)); T.slats(k, F, -.26, .16, -.13, .13, 4, h=.075, mat="steel", frame="gun", w=.03)
    F = B.Frame((-.86, -.02, .06), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); disc(k, F, 0, 0, .17, .05, "gun", n=16, wh=.010); disc(k, F, 0, 0, .10, .07, "steel", n=12, wh=.008)
    F = B.Frame((.54, 0, .02), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(F, -.36, .36, -.46, .50, .05, "gun", cut=.08, wh=.014); k.bolts(F, [(a, b) for a in (-.30, .30) for b in (-.36, .40)], r=.022, h=.062)
    k.group("gun"); O = lambda x, f=1.: [V((x, y * f, z * f + .02)) for y, z in ((-.17, -.41), (.18, -.41), (.24, -.34), (.24, .36), (.18, .43), (-.17, .43), (-.23, .36), (-.23, -.34))]
    k.loft([O(.40), O(.66), O(.72, .92)], "black", cap0=False, wl=.010, wh=.018)
    for i in range(2): k.loft([O(.545 + i * .085, 1.0), O(.55 + i * .085, 1.07), O(.59 + i * .085, 1.07), O(.595 + i * .085, 1.0)], "steel", cap0=False, cap1=False, wh=.006)
    k.box((-.17, -.17, -1.06), (.31, .17, -.56), "black", wl=.014, wh=.022); k.box((-.20, -.20, -.70), (.34, .20, -.54), "gun", wh=.016); k.box((-.19, -.19, -1.09), (.33, .19, -1.01), "steel", wh=.014)      # magazine
    for s in (1, -1): F = B.Frame((.07, s * .17, -.86), (1, 0, 0), (0, 0, 1), (0, s, 0)); T.slats(k, F, -.19, .19, -.14, .15, 5, h=.050, mat="gun", field="black")
    F = B.Frame((.31, 0, -.86), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(F, -.10, .10, -.12, .12, .02, "yellow", cut=.02, wh=.006)
    # the barrel block slides on its own node; pivot y -.04 against the gun, two mouths one above the other
    k.group("recoil"); cy, cz = -.045, -.055; Q = lambda x, f=1.: [V((x, cy + y * f, cz + z * f)) for y, z in ((-.13, -.39), (.13, -.39), (.185, -.33), (.185, .33), (.13, .39), (-.13, .39), (-.185, .33), (-.185, -.33))]
    k.loft([Q(.74, .80), Q(.86, .80)], "steel", cap0=False, cap1=False, wh=.008); k.loft([Q(.83, .94), Q(.86), Q(1.30), Q(1.33, .94)], "black", wl=.0, wh=.016)
    wrap(k, Q(.90), Q(1.06), range(8), .022, "gun", inset=0, wh=.010); wrap(k, Q(1.11), Q(1.27), range(8), .022, "gun", inset=0, wh=.010)
    for s in (1, -1): F = B.Frame((1.085, cy + s * .185, cz), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.rect(F, -.17, .17, -.045, .045, .040, "steel", wh=.008); k.bolts(F, [(a, b) for a in (-.10, .10) for b in (-.25, .25)], r=.020, h=.038)
    for z in (-.185, .185): muzzle(k, 1.28, 1.40, .150, cy, cz + z)


main("grunt-heavy-bolter-hand", "hbolter", build, edge=.024, ao=.28)
