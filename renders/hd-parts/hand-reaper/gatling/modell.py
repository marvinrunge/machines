"""The auto cannon by hand (Reaper 2 and 3, turrets): gun = the drum with its six barrels, all of it spins round x; sitz = the seat that stands still, it belongs to the gun's parent. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *


def build(k):
    k.group("gun"); R = .355; P = [(R * math.cos(math.radians(30 + 60 * i)), R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    k.loft([ringx(.50, .74, n=20), ringx(.585, .79, n=20), ringx(.585, .97, n=20), ringx(.53, 1.03, n=20)], "black", wh=.018)
    k.loft([ringx(.575, .845, n=20), ringx(.602, .85, n=20), ringx(.602, .905, n=20), ringx(.575, .91, n=20)], "yellow", cap0=False, cap1=False, low=False, wh=.006)
    for i in range(6):      # clamps round the drum between the barrels, the original's toothed rim
        t = math.radians(60 * i); F = B.Frame((.88, .575 * math.cos(t), .575 * math.sin(t)), (1, 0, 0), (0, -math.sin(t), math.cos(t)), (0, math.cos(t), math.sin(t))); k.rect(F, -.115, .115, -.085, .085, .05, "gun", taper=.02, wh=.010); k.bolts(F, [(a, 0) for a in (-.06, .06)], r=.020, h=.066)
        F = B.Frame((1.03, 0, 0), (0, -math.sin(t), math.cos(t)), (0, math.cos(t), math.sin(t)), (1, 0, 0)); k.plate(F, [(-.05, .30), (.05, .30), (.075, .47), (-.075, .47)], .03, "steel", low=False, wh=.010)
    k.tube((1.0, 0, 0), (1.90, 0, 0), .10, "gun", n=8, cap0=False, wh=.012); k.tube((1.84, 0, 0), (1.95, 0, 0), .15, "steel", n=10, r2=.09, wh=.012)
    k.loft([ringx(.475, 1.555, n=16), ringx(.475, 1.635, n=16)], "gun", wh=.010)      # the cage plate the barrels run through
    for y, z in P:
        c = lambda q, x: ringx(q, x, y, z, 12); k.loft([c(.128, 1.00), c(.122, 1.96)], "black", cap0=False, cap1=False, wh=.010); k.loft([c(.165, 1.00), c(.165, 1.09), c(.13, 1.12)], "gun", cap0=False, cap1=False, wh=.010, low=False)
        k.loft([c(.120, 1.92), c(.172, 1.945), c(.170, 2.22), c(.112, 2.22), c(.100, 2.02)], "steel", cap0=False, cap1=False, wh=.007); k.loft([c(.105, 2.02), c(.105, 2.035)], "hole", cap0=False, wh=.002)
        k.loft([c(.174, 2.04), c(.180, 2.05), c(.180, 2.09), c(.174, 2.10)], "gun", cap0=False, cap1=False, low=False, wh=.004)
        for j in range(5):
            t = 2 * math.pi * (j + .5) / 5
            for x, l in ((1.33, .16), (1.78, .09)): F = B.Frame((x, y + .120 * math.cos(t), z + .120 * math.sin(t)), (1, 0, 0), (0, -math.sin(t), math.cos(t)), (0, math.cos(t), math.sin(t))); k.rect(F, -l, l, -.022, .022, .014, "gun", low=False, wh=.005)
    k.group("sitz"); k.loft([ringx(.40, .40, n=16), ringx(.40, .62, n=16), ringx(.47, .64, n=16), ringx(.47, .745, n=16)], "gun", cap0=False, wh=.014)
    k.loft([ringx(.465, .655, n=16), ringx(.485, .66, n=16), ringx(.485, .70, n=16), ringx(.465, .705, n=16)], "steel", cap0=False, cap1=False, low=False, wh=.005)


main("auto-cannon-hand", "hand-reaper/gatling", build, edge=.022, ao=.26)
