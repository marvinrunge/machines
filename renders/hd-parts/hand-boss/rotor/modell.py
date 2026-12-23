"""The rotor of the Bosses' engines, round about z, radius .73 (Boss 2: the same, scaled). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-boss")
from gemein import *


def build(k):
    k.group("rotor"); N = 9; r = lambda q, z: [V((q * math.cos(2 * math.pi * i / 12), q * math.sin(2 * math.pi * i / 12), z)) for i in range(12)]
    k.loft([r(.205, -.15), r(.215, .02), r(.15, .085), r(.055, .115)], "gun", cap0=False, wh=.012); k.loft([r(.20, -.015), r(.228, -.010), r(.228, .012), r(.20, .018)], "steel", cap0=False, cap1=False, low=False, wh=.005)
    for j in range(N):
        t = 2 * math.pi * j / N; e, f, u = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0)), V((0, 0, 1)); L = []
        for q, w, p, h in ((.19, .050, .95, .014), (.46, .098, .62, .010), (.725, .128, .40, .006)):      # radius, half chord, pitch, half thickness
            c = f * math.cos(p) + u * math.sin(p); n = u * math.cos(p) - f * math.sin(p); o = e * q + f * (q - .19) * .10 - u * .03; L.append([o - c * w - n * h, o + c * w - n * h, o + c * w * .8 + n * h, o - c * w * .6 + n * h])
        k.loft(L, "steel", cap0=False, wh=.004); G = []
        for s in (.78, .93): q = [a.lerp(b, s) for a, b in zip(L[1], L[2])]; m = sum(q, V()) / 4; G.append([p + (p - m).normalized() * .004 for p in q])
        k.loft(G, "yellow", low=False, cap0=False, cap1=False, wh=.001)
    for j in range(7): t = 2 * math.pi * j / 7; p = V((.182 * math.cos(t), .182 * math.sin(t), .045)); k.tube(p, p + V((math.cos(t) * .5, math.sin(t) * .5, 1)).normalized() * .028, .017, "steel", n=6, low=False, wh=.003)


main("boss-rotor-hand", "hand-boss/rotor", build, edge=.010, ao=.14)
