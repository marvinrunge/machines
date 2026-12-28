"""Turret 2 (two Gatlings, the Reaper's): foot, turning body, shoulder by hand. -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from turm_teile import *


def build(k):
    k.group("hip"); c = dict(cx=.03, cy=-.02); k.loft([ring(1.29, 0, **c), ring(1.29, .07, **c), ring(1.20, .13, **c)], "black", cap0=False, wh=.02)
    a, b = ring(1.02, .10, **c), ring(.78, 1.10, **c); k.loft([a, b, ring(.70, 1.20, **c), ring(.62, 1.30, **c)], "black", cap0=False, wl=.02, wh=.03)
    # the foot plate: four red pieces; the cone: one big plate in front, one behind, slats left and right, a yellow collar
    p, q = ring(1.18, .10, **c), ring(1.05, .10, **c); F = B.Frame((.03, -.02, .12), (1, 0, 0), (0, 1, 0), (0, 0, 1)); f = lambda v: (v.x - .03, v.y + .02)
    for i in (0, 2, 4, 6): k.plate(F, [f(p[i]), f(p[i + 1]), f(q[i + 1]), f(q[i])], .045, "red", wh=.014)
    for s in ((-2, -1, 0), (2, 3, 4)): wrap(k, at(a, b, .10), at(a, b, .80), s, .055, "red", inset=.02, wh=.022)
    wrap(k, at(a, b, .86), at(a, b, .985), range(8), .05, "yellow", inset=0, wh=.016)
    for i in (1, 5): F, w0, w1, h = face(a, b, i); T.slats(k, F, -.27, .27, -.30, .26, 5, h=.075, mat="steel", field="lamp", frame="gun", w=.04)
    for i in (-2, 0, 2, 4): F, w0, w1, h = face(a, b, i); k.bolts(F, [(s * (w0 - .13), -.34) for s in (1, -1)] + [(s * (w1 - .06), .24) for s in (1, -1)], r=.022, h=.075)
    for i in (3, 7): F, *_ = face(a, b, i); T.lamp(k, F, -.13, .13, .12, .17, h=.085, frame="gun", w=.035)
    k.group("body", place=(0, 0, 1.33)); r = [ring(.66, -.12), ring(.84, .14), ring(.66, .86), ring(.46, 1.06)]; k.loft(r, "black", cap0=False, wl=.02, wh=.03); k.tube((0, -.95, .49), (0, .95, .49), .34, "gun", n=12, wh=.02)
    # front: one red shell from chest to brow, a visor slit; behind the big dark vent of the original in a red frame; the crown in one piece
    wrap(k, at(r[1], r[2], .03), at(r[1], r[2], .60), (-2, -1, 0), .06, "red", inset=.02, wh=.024); wrap(k, at(r[1], r[2], .80), r[3], range(8), .05, "red", inset=0, wh=.024)
    F, w0, w1, h = face(r[1], r[2], 7); k.rect(F, -.24, .24, .115, .205, .035, "hole", h0=0, wh=.004); k.rect(F, -.20, .20, .135, .185, .05, "lamp", h0=0, wh=.008, low=False)
    F, w0, w1, h = face(r[1], r[2], 3); T.slats(k, F, -.24, .24, -.30, .10, 6, h=.07, mat="steel", frame="red", w=.055)
    for i in (2, 4): wrap(k, at(r[1], r[2], .03), at(r[1], r[2], .72), (i,), .05, "red", inset=.03, wh=.02)
    for i in (-2, 0): F, *_ = face(r[1], r[2], i); s = 1 if i else -1; k.bolts(F, [(.20 * s, -.28), (.14 * s, .03)], r=.022, h=.08)
    for y in (-.31, .31): M.blade(k, [(-.06, y - .02, 1.0), (.10, y - .02, 1.0), (.05, y, 1.88), (.02, y, 1.88)], th=.035, mat="red", inlay="black")
    k.group("schulter", place=(0, 1.2, 1.82)); S = [(-.24, -.60), (.28, -.60), (.44, -.40), (.57, .22), (.40, .46), (0, .54), (-.50, .46), (-.54, .30), (-.44, -.40)]; g = lambda f, x: [Vector((x, y * f, z * f)) for y, z in S]
    R = [g(.86, -.73), g(1, -.62), g(1, .50), g(.92, .60)]; k.loft(R, "black", wh=.03)
    wrap(k, at(R[1], R[2], .02), at(R[1], R[2], .98), (1, 2, 3, 4, 5), .05, "red", inset=.018, wh=.022); wrap(k, at(R[1], R[2], .02), at(R[1], R[2], .98), (6, 7), .04, "red", inset=.02, wh=.02)
    # a yellow band folded over the plate, the round vent behind, a steel seat for the drum
    wrap(k, at(R[1], R[2], .66), at(R[1], R[2], .84), (1, 2, 3, 4, 5), .068, "yellow", inset=0, wh=.010, low=False)
    F = B.Frame((-.73, 0, -.03), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); T.grille(k, F, .01, .02, .36, bars=6, h=.07)
    k.tube((.56, 0, 0), (.66, 0, 0), .56, "steel", n=16, wh=.014, cap0=False); k.tube((.66, 0, 0), (.74, 0, 0), .50, "gun", n=16, r2=.44, wh=.014, cap0=False)
    F, w0, w1, h = face(R[1], R[2], 2); k.bolts(F, [(x, y) for x in (.24, -.24) for y in (-.26, .24)], r=.022, h=.07)


main("emplacement-turret-2", "turm2", build, show=(("hip", [(0, 0, 0)]), ("body", [(0, 0, 1.33)]), ("schulter", [(0, 1.2, 1.82)])))
