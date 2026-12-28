"""The Harvester's leg by hand (harvester-a.png): the thigh a long red-backed beam with a window of yellow ribs underneath; the shin of stacked blocks only: a guard that rises past the knee, a waist, a second
block, the pointed foot. All four legs wear it. x runs back towards the hip in both, the shin's x along the leg, its z outwards. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
sys.path.insert(0, W + "hand-reaper"); from rteile import vent
sys.path.insert(0, W + "hand-harvester"); from hteile import Limb, ribs, block, shell
TH = [(-.05, -.08, .16, .26, .16, .15, -.62), (-1.00, -.14, .26, .42, .18, .20, -1.36), (-1.75, -.20, .46, .64, .20, .24, -1.58), (-2.12, -.22, .60, .78, .22, .25, -1.58), (-3.36, -.24, .72, .90, .24, .30, -1.34), (-3.58, -.31, .64, .80, .22, .29, -1.10)]


def thigh(k):
    k.group("thigh", mirror=True); L = Limb(TH); r = [L.ring(q[0]) for q in TH]; k.loft(r, "black", cap0=False, wh=.036, fold=1.4)
    k.mid = V((-2.7, 0, -.8)); a, b = L.ring(-2.12), L.ring(-3.36); k.skin([[a[i], a[j], b[j], b[i]] for i, j in ((5, 0), (0, 1), (1, 2))], .080, "red", inset=.014, wh=.028)      # the red back, folded over both edges
    k.mid = V((-1.9, 0, -.8)); a, b = L.ring(-1.80), L.ring(-2.06); k.skin([[a[i], a[j], b[j], b[i]] for i, j in ((5, 0), (0, 1), (1, 2))], .055, "yellow", inset=.012, wh=.016, low=False)
    F = L.top(-2.42, -3.02); vent(k, F, -.22, .22, -.34, .34, 5, h=.108, mat="gun", w=.055)
    for s in (1, -1): k.bolts(F, [(s * .40, -.44), (s * .50, .50)], r=.040, h=.105)
    for s in (1, -1):
        F = L.frame(-.70, -1.70, s); k.plate(F, L.flat(F, s, [(-.70, .20), (-1.05, .08), (-1.70, .06), (-1.70, .94), (-.88, .94)]), .055, "red", wh=.022); k.bolts(F, L.flat(F, s, [(-1.58, .16), (-1.58, .84), (-1.02, .82), (-1.10, .20)]), r=.034, h=.078)
        ribs(k, L, -1.90, -3.20, [(0, .30), (.14, .62), (.45, .78), (.80, .70), (1, .40)], 6, s, .070, ylow=True, glow=.52)
    k.plate(B.Frame((-3.57, 0, -.66), (0, 1, 0), (0, 0, 1), (-1, 0, -.1)), [(-.24, -.20), (.24, -.20), (.52, .12), (.46, .24), (-.46, .24), (-.52, .12)], .050, "red", wh=.020, low=False)
    c = V((-3.352, 0, -1.029)); k.tube(c + V((0, -.40, 0)), c + V((0, .40, 0)), .42, "steel", n=10, wh=.024)


def shin(k):
    k.group("shin")      # unwrapped whole: no mirrored stains on its broad plates
    block(k, [(-.12, .36, .30, -.02, .56, .10), (-1.10, .40, .30, -.50, .40, .10), (-2.95, .26, .20, -.60, -.04, .08)], "gun", cap0=False, cap1=False, wh=.022)      # inside: a dark core from the knee to the foot
    for s in (1, -1):      # the fork round the thigh's knuckle
        o = [(.43 * math.cos(t), .43 * math.sin(t)) for t in (math.radians(v) for v in (-140, -95, -50, -5, 45))] + [(-.05, .66), (-.62, .60), (-.68, -.10)]
        k.loft([[V((x, s * .425, z)) for x, z in o], [V((x, s * .625, z)) for x, z in o]], "gun", cap0=False, wh=.024); k.tube((0, s * .60, 0), (0, s * .69, 0), .23, "steel", n=6, cap0=False, wh=.016); k.tube((0, s * .68, 0), (0, s * .71, 0), .12, "hole", n=6, low=False, wh=.006)
    # the first block with the guard past the knee: (x, z of the outer face, half width, bevel, thickness)
    k.mid = V((-.4, 0, .5)); G = lambda x, z, w, c, t: [V((x, y, q)) for y, q in ((-w + c, z), (w - c, z), (w, z - c * .8), (w * .94, z - t), (-w * .94, z - t), (-w, z - c * .8))]
    r = [G(1.06, .98, .42, .13, .16), G(.34, 1.06, .72, .20, .32), G(-.44, .92, .80, .22, .36), G(-1.12, .62, .62, .18, .66), G(-1.34, .50, .50, .14, .70)]; k.loft(r, "steel", wh=.030, fold=1.2)
    k.skin([[r[i][a], r[i][b], r[i + 1][b], r[i + 1][a]] for i in (0, 1, 2) for a, b in ((5, 0), (0, 1), (1, 2))], .065, "red", inset=.060, wh=.024, fold=1.3)
    def F(x): i = next(i for i in range(4) if r[i][0].x >= x >= r[i + 1][0].x); a, b = r[i][0], r[i + 1][0]; o = a.lerp(b, (x - a.x) / (b.x - a.x)); return B.Frame((o.x, 0, o.z), (0, 1, 0), V((b.x - a.x, 0, b.z - a.z)).normalized(), (0, 0, 1))
    k.bolts(F(.90), [(-.20, 0), (.20, 0)], r=.046, h=.100); k.bolts(F(-.36), [(-.48, 0), (.48, 0)], r=.046, h=.100)
    f = F(-.80); k.rect(f, -.27, .27, -.19, .19, .120, "gun", h0=.03, cut=.05, wh=.018); k.rect(f, -.185, .185, -.115, .115, .126, "hole", h0=.06, cut=.03, low=False, wh=.004); [k.rect(f, -.17, .17, z - .018, z + .018, .132, "steel", h0=.06, low=False, wh=.005) for z in (-.05, .05)]
    # the waist, then the second block
    a = block(k, [(-1.28, .48, .38, -.56, .40, .12), (-1.92, .44, .36, -.64, .24, .12)], "black", cap0=False, cap1=False, wh=.024); shell(k, a, 0, (0,), .045, "red", .16, .86, inset=.03, wh=.016, low=False)
    for q in ((1, 2), (4, 5)): shell(k, a, 0, q, .040, "gun", .16, .86, inset=.03, wh=.014, low=False)
    b = block(k, [(-1.80, .52, .42, -.66, .34, .14), (-2.02, .66, .52, -.74, .36, .18), (-2.62, .60, .46, -.76, .16, .17), (-2.96, .40, .32, -.70, -.06, .11)], "steel", wh=.028, fold=1.2)
    k.mid = V((-2.3, 0, -.2)); k.skin([[b[1][p], b[1][q], b[2][q], b[2][p]] for p, q in ((4, 5), (5, 0), (0, 1), (1, 2), (2, 3))], .060, "red", inset=.018, wh=.024, fold=1.3)
    shell(k, b, 2, (5, 0, 1), .050, "yellow", .12, .58, inset=.012, wh=.014)
    for s in (1, -1):
        for x in (-2.12, -2.50): p = b[1][1].lerp(b[2][1], (x + 2.02) / -.60); o = V((x, s * (p.y - .07), p.z)); k.tube(o, o + V((.31, 0, .95)).normalized() * .095, .042, "steel", n=6, r2=.036, low=False, wh=.006)
    # the foot: a collar and the point, dark worn steel at its tip, red cheeks above
    block(k, [(-2.86, .36, .30, -.74, -.04, .10), (-3.10, .33, .27, -.72, -.14, .10)], "gun", cap0=False, wh=.020)
    c = block(k, [(-3.02, .27, .20, -.70, -.12, .07), (-3.42, .165, .11, -.56, -.21, .05), (-3.75, .022, .018, -.35, -.31, .008)], "gun", cap0=False, cap1=False, wh=.018); shell(k, c, 0, (5, 0, 1), .040, "red", .24, .95, inset=.014, wh=.014, low=False)


def build(k): thigh(k); shin(k)


main("aggressor-5-assassin-leg-hand", "hand-harvester/bein", build, edge=.036, ao=.38)
