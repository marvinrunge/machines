"""The pulse rifle by hand: a flat housing with a groove of light all round, the ribbed dome above and below, the sliding barrel whose core glows
between its ribs and fills the mouth. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-overseer")
from gemein import *


def build(k):
    k.group("gun", mirror=True); L = lambda e, z: [V((x, y, z)) for x, y in ((1.20 - e, -.38 + e), (1.20 - e, .38 - e), (1.09 - e, .49 - e), (-.93 + e, .49 - e), (-1.07 + e, .35 - e), (-1.07 + e, -.35 + e), (-.93 + e, -.49 + e), (1.09 - e, -.49 + e))]
    k.loft([L(.06, -.045), L(.06, .045)], "lamp", cap0=False, cap1=False, wh=.002)      # the light in the groove
    for s in (1, -1): k.loft([L(.10, 0), L(.05, s * .034), L(.0, s * .072), L(.0, s * .115), L(.035, s * .150)], "black", cap0=False, wh=.014)
    for s in (1, -1):      # the decks, above and below
        F = B.Frame((0, 0, s * .150), (1, 0, 0), (0, 1, 0), (0, 0, s))
        for y in (1, -1):
            k.plate(F, [(-.30, y * .20), (1.02, y * .20), (1.02, y * .37), (.96, y * .43), (-.30, y * .43)], .030, "gun", taper=.010, wh=.010); k.bolts(F, [(-.22, y * .38), (.93, y * .36), (.36, y * .38)], r=.018, h=.044)
            for i in range(4): k.rect(F, .02 + i * .075, .055 + i * .075, *sorted((y * .24, y * .34)), .036, "hole", h0=.01, low=False, wh=.002)
            k.rect(F, .56, .86, *sorted((y * .25, y * .32)), .046, "steel", low=False, wh=.008)
        # the dome: five ribs round a dark core
        k.loft([[V((x, y, s * z)) for x, z in ((-.94, .12), (-.70, .46), (-.36, .46), (-.32, .12))] for y in (.20, -.20)], "black", wh=.014)
        for i in range(5):
            x = -.90 + i * .118; z = min(.52, .20 + (x + .94) * 1.75); w = .072; q = lambda e, x_: [V((x_, y, s * zz)) for y, zz in ((-.32 + e, .12), (-.30 + e, .12 + (z - .12) * .45), (-.17 + e, z - e), (.17 - e, z - e), (.30 - e, .12 + (z - .12) * .45), (.32 - e, .12))]
            k.loft([q(0, x), q(0, x + w)], "gun", wh=.010)
    F = B.Frame((1.20, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    for y in (1, -1):
        for z in (1, -1): k.rect(F, *sorted((y * .22, y * .34)), *sorted((z * .075, z * .115)), .02, "steel", low=False, wh=.006)

    # the barrel: six-sided and tall like the original's
    k.group("recoil", mirror=True); Q = lambda f, x: [V((x, y * f, z * f)) for y, z in ((-.17, 0), (-.095, -.27), (.095, -.27), (.17, 0), (.095, .27), (-.095, .27))]
    k.loft([Q(.86, .30), Q(.86, 2.03)], "lamp", cap0=False, cap1=False, wh=.004); k.loft([Q(.98, -.10), Q(.98, .56)], "black", wh=.016)
    for i in range(7): x = .62 + i * .180; k.loft([Q(.80, x), Q(1.05, x), Q(1.05, x + .085), Q(.80, x + .085)], "black", cap0=False, cap1=False, wh=.008)
    for s in (1, -1): k.loft([[V((x, s * y, z)) for y, z in ((.13, -.034), (.19, -.026), (.19, .026), (.13, .034))] for x in (.50, 1.90)], "gun", wh=.008)
    k.loft([Q(.80, 1.90), Q(1.12, 1.90), Q(1.17, 1.93), Q(1.17, 1.975), Q(1.09, 1.985), Q(1.09, 2.005), Q(1.17, 2.015), Q(1.17, 2.07), Q(1.09, 2.12), Q(.90, 2.12), Q(.84, 2.04)], "steel", cap0=False, cap1=False, wh=.010)      # the mouth, its light a little inside
    k.loft([Q(.90, 1.99), Q(.90, 2.05), Q(.30, 2.075)], "lamp", cap0=False, wh=.004)


main("administrator-2-overseer-pulse-hand", "hand-overseer/puls", build, edge=.022, ao=.24)
