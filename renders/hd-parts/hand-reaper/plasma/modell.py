"""The plasma rifle by hand (Reaper 2 and 3, turrets): two long cheeks round a green core, steel hoops over it. The lamps are turned green afterwards (gruen.py). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *


def build(k):
    k.group("gun", mirror=True); C = lambda x, hy, hz, c=.08: [V((x, y, z)) for y, z in ((hy, -hz + c), (hy, hz - c), (hy - c, hz), (-hy + c, hz), (-hy, hz - c), (-hy, -hz + c), (-hy + c, -hz), (hy - c, -hz))]
    R = [C(-.81, .19, .15, .05), C(-.76, .235, .20, .06), C(.10, .27, .35), C(.62, .285, .435), C(.80, .285, .435)]; k.loft(R, "black", wl=.0, wh=.022); k.mid = V((0, 0, 0))
    for i in range(3): f = .02 + i * .10; wrap(k, at(R[1], R[2], f), at(R[1], R[2], f + .055), range(8), .025, "gun", inset=0, wh=.008, low=i < 2)
    F = B.Frame((-.81, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.rect(F, -.12, .12, -.08, .08, .02, "gun", low=False, wh=.008); k.rect(F, -.08, .08, -.02, .02, .03, "lamp", low=False, wh=.006)
    wrap(k, at(R[3], R[4], .10), at(R[3], R[4], .55), range(8), .035, "steel", inset=0, wh=.012)
    # the core: green from the housing to the mouth, a dark bridge above and below where it leaves the housing
    K = [(.70, -.36), (.70, .36), (1.02, .385), (1.69, .262), (1.69, -.262), (1.02, -.385)]; k.loft([[V((x, y, z)) for x, z in K] for y in (-.185, .185)], "lamp", wh=.012)
    for s in (1, -1):
        k.hull([V((x, y, s * z)) for x, z in ((.70, .30), (.70, .43), (.86, .43), (.93, .30)) for y in (-.19, .19)], "gun", wh=.014)
        u = V((.67, 0, -s * .123)).normalized(); F = B.Frame((1.355, 0, s * .3235), (0, 1, 0), u, (0, 0, s))      # hoops over the sloping back of the core
        for b in (-.20, .06): k.rect(F, -.19, .19, b - .024, b + .024, .035, "steel", h0=-.03, wh=.009)
    # the cheeks: dark, long ribs along them as on the original, two green lines
    for s in (1, -1):
        E0 = [(.66, -.445), (.66, .445), (1.03, .455), (1.69, .330), (1.69, -.330), (1.03, -.455)]; E1 = [(.70, -.40), (.70, .40), (1.03, .41), (1.63, .295), (1.63, -.295), (1.03, -.41)]
        k.loft([[V((x, s * y, z)) for x, z in E] for y, E in ((.170, E0), (.262, E0), (.325, E1))], "black", wh=.018); F = B.Frame((1.16, s * .325, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); g = lambda x: .41 if x < 1.03 else .41 - (x - 1.03) * .1917
        for i in range(5):
            z = -.27 + i * .135; m = abs(z) + .05; x1 = 1.60 if m < g(1.60) - .02 else 1.03 + (.39 - m) / .1917; k.plate(F, [(-.42, z - .048), (x1 - 1.19, z - .048), (x1 - 1.16, z), (x1 - 1.19, z + .048), (-.42, z + .048)], .030, "gun" if i % 2 else "steel", taper=.010, wh=.010)
        for z in (-.2025, .2025): k.rect(F, -.38, .30, z - .011, z + .011, .012, "lamp", low=False, wh=.003)
        k.bolts(F, [(-.36, z) for z in (-.27, 0, .27)] + [(.36, 0)], r=.020, h=.044)


main("plasma-rifle-hand", "hand-reaper/plasma", build, edge=.022, ao=.26)
