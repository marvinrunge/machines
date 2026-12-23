"""The kit's parts that neither of the two sample buildings uses, side by side, to see that they work: bau-teile/probe/modell.py -- 512, then probe/zeig.py"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *


def build(k):
    k.group("probe"); G = lambda x, y, r=0: [V((x + a, y + b, r)) for a, b in ((1.6, -1.6), (1.6, 1.6), (-1.6, 1.6), (-1.6, -1.6))]
    k.loft([[c + V((c.x * .25, (c.y + 6) * .25, 0)) for c in G(0, -6)], G(0, -6, 8)], "red", cap0=False, cap1=False, wh=.05); flue(k, G(0, -6, 8), G(0, -6))
    round_chimney(k, 0, 0, 0, 8, 1.7, 1.2)
    F = wall_frame(V((0, 3.5, 0)), V((0, 9.5, 0)), V((0, 9.5, 6)), V((0, 3.5, 6)), (1, 0, 0))[0]; face(k, [(0, 3.5, 0), (0, 9.5, 0), (0, 9.5, 6), (0, 3.5, 6)], (1, 0, 0), "red"); bundle(k, F, -1.6, .2, 5.4); ladder(k, F, 1.6, .2, 5.6)


main("bau-teile-probe", "bau-teile/probe", build)
