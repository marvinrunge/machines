"""The light bolter of Grunt 1 and 2 by hand, round its node. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *


def build(k):
    k.group("gun", mirror=True); G = [(.47, -.24), (.24, -.47), (-.25, -.47), (-.72, 0), (-.72, .25), (.47, .25)]; k.loft([[V((x, y, z)) for x, z in G] for y in (-.19, .19)], "black", wl=.012, wh=.018)
    for s in (1, -1):      # the pale side plates, the original's rack and round let into them
        F = B.Frame((0, s * .19, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.plate(F, [(.20, -.44), (.20, .23), (-.70, .23), (-.70, .01), (-.24, -.44)], .055, "steel", taper=.012, wh=.012); k.rect(F, .235, .455, -.20, .23, .055, "gun", taper=.01, wh=.010); T.slats(k, F, .265, .425, -.17, .20, 7, h=.078, mat="steel")
        hoop(k, F, -.22, -.12, .165, .215, .075, "gun", h0=.04, n=28, wh=.008); disc(k, F, -.22, -.12, .15, .066, "black", h0=.04, n=28, wh=.006); disc(k, F, -.22, -.12, .06, .085, "steel", h0=.04, n=12, wh=.008)
        k.rect(F, -.62, .10, .125, .195, .062, "hole", h0=.03, low=False, wh=.003)
        for i in range(8): k.rect(F, -.60 + i * .088, -.555 + i * .088, .125, .175, .070, "steel", h0=.03, low=False, wh=.005)
        k.bolts(F, [(-.63, .05), (.14, -.39), (.14, .05), (-.24, -.40)], r=.018, h=.070)
    k.box((.44, -.205, -.205), (.50, .205, .215), "gun", wh=.014); k.box((-.27, -.135, .22), (.26, .135, .32), "gun", wh=.014); k.box((-.24, -.118, .30), (.23, .118, .73), "black", wl=.012, wh=.020); k.box((-.255, -.10, .345), (.245, .10, .745), "steel", wh=.012)      # collar, magazine
    for s in (1, -1): F = B.Frame((0, s * .118, .51), (1, 0, 0), (0, 0, 1), (0, s, 0)); T.slats(k, F, -.19, .18, -.16, .18, 7, h=.050, mat="gun", field="black")
    k.tube((.48, 0, 0), (.66, 0, 0), .150, "gun", n=16, cap0=False, wh=.012); k.tube((.64, 0, 0), (.88, 0, 0), .118, "black", n=16, cap0=False, cap1=False, wh=.008); muzzle(k, .84, .985, .155)
    for i in range(3): k.loft([ringx(.118, .675 + i * .05), ringx(.134, .68 + i * .05), ringx(.134, .70 + i * .05), ringx(.118, .705 + i * .05)], "steel", cap0=False, cap1=False, wh=.004)


main("grunt-bolter-hand", "grunts/bolter", build)
