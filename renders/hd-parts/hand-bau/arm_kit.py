"""The arms of the construction machines, two sizes from one drawing. Every segment reaches into the joint of the one before; the joints are drums across the arm,
round the pivot of the next segment, so that a bent arm shows no gap. Right arm; the left is :flip."""
from bau_kit import *


def flank(a, b, f0, f1, s, share):
    """frame in the middle of an arm's flank between f0 and f1 of its length: a forward, b up; half length, half height times share"""
    i = 1 if s > 0 else 5; q0, q1 = at(a, b, f0), at(a, b, f1); m0, m1 = (q0[i] + q0[i + 1]) / 2, (q1[i] + q1[i + 1]) / 2
    return B.Frame((m0 + m1) / 2, (m1 - m0).normalized(), (0, 0, 1), (0, s, 0)), (m1 - m0).length / 2, (q1[i] - q1[i + 1]).length / 2 * share


def top(a, b, f0, f1):
    q0, q1 = at(a, b, f0), at(a, b, f1); m0, m1 = (q0[7] + q0[0]) / 2, (q1[7] + q1[0]) / 2; return B.Frame((m0 + m1) / 2, (m1 - m0).normalized(), (0, 1, 0), (0, 0, 1)), (m1 - m0).length / 2


def upper(k, elbow, hub, r0, r1, er, ew, cy=(0., 0.), start=.12):
    """hub: (radius, inner y, outer y), r0 r1: (half width, half height) near the shoulder and the elbow, er ew: elbow drum"""
    r, y0, y1 = hub; ex, ey, ez = elbow; k.tube((0, y0 - .30, 0), (0, y0 + .02, 0), r * .74, "steel", n=12, cap1=False, wh=.012); k.tube((0, y0, 0), (0, y1, 0), r, "black", n=16, wh=.022); k.loft([[V((math.cos(math.pi * i / 8) * q, y, math.sin(math.pi * i / 8) * q)) for i in range(16)] for y, q in ((y0 + (y1 - y0) * .30, r), (y0 + (y1 - y0) * .34, r + .035), (y0 + (y1 - y0) * .84, r + .035), (y0 + (y1 - y0) * .88, r))], "red", cap0=False, cap1=False, wh=.012)
    F = B.Frame((0, y1, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)); disc(k, F, 0, 0, r * .90, .045, "red", n=16, wh=.012); disc(k, F, 0, 0, r * .60, .052, "black", h0=.02, n=16, low=False, wh=.004); disc(k, F, 0, 0, r * .52, .060, "gun", h0=.02, n=16, low=False, wh=.010); disc(k, F, 0, 0, r * .20, .095, "steel", n=8, wh=.012)
    k.bolts(F, [(math.cos(math.pi / 4 * i + .39) * r * .76, math.sin(math.pi / 4 * i + .39) * r * .76) for i in range(8)], r=r * .055, h=.062)
    x1 = ex - er * .55; a = sec(start, cy[0], 0, *r0, .32 * r0[0]); b = sec(x1, ey, ez, *r1, .32 * r1[0]); k.loft([a, b], "black", cap0=False, cap1=False, wh=.018); f = lambda x: (x - start) / (x1 - start); e0 = f(ex - er - .03)
    f0 = f(r + .05); f1 = e0 - .20; wrap(k, at(a, b, f0), at(a, b, f1), (5, 6, 7, 0, 1), .038, "red", inset=0, wh=.014)      # the shell: one plate over the top and both flanks
    wrap(k, at(a, b, f1 + .035), at(a, b, f1 + .115), range(8), .030, "yellow", inset=0, wh=.010); wrap(k, at(a, b, f1 + .15), at(a, b, e0 - .005), range(8), .045, "gun", inset=0, wh=.012)
    for s in (1, -1):      # a vent in either flank, bolts along the shell
        S, l, h = flank(a, b, f0 + .10, f1 - .07, s, .52); k.rect(S, -l * .55, l * .75, -h, h, .052, "gun", cut=h * .5, wh=.009, h0=0)
        for j in range(5): x = -l * .42 + j * l * .205; k.plate(S, [(x, -h * .72), (x + l * .09, -h * .72), (x + l * .17, h * .72), (x + l * .08, h * .72)], .066, "hole", h0=.03, low=False, wh=.002)
    S, l = top(a, b, f0 + .06, f1 - .05); k.bolts(S, [(x, y * r1[0] * .5) for x in (-l, l) for y in (1, -1)], r=.020, h=.052); k.rect(S, -l * .55, l * .55, -r1[0] * .22, r1[0] * .22, .052, "black", cut=.02, wh=.008, low=False)
    drum(k, ex, ey - ew, ey + ew, ez, er, "black", cap="steel")


def lower(k, wrist, r0, r1, er, wr, ww, neck, cy=0.):
    """r0 r1: (half width, half height) behind the elbow and before the wrist; er: radius of the elbow it turns in; wr ww: wrist drum; neck: half width inside the elbow"""
    wx, wy, wz = wrist; g = er + .035; k.loft([sec(0, cy, 0, neck, er * .60, .03), sec(g + .05, cy, 0, neck, er * .72, .03)], "steel", cap0=False, cap1=False, wh=.012); x1 = wx - wr - .04; a, b = sec(g, cy, 0, *r0, .32 * r0[0]), sec(x1, wy, wz, *r1, .32 * r1[0])
    k.loft([a, b, sec(wx, wy, wz, ww * .72, wr * .72, .03)], "black", cap1=False, wh=.016)
    wrap(k, at(a, b, .0), at(a, b, .10), range(8), .040, "gun", inset=0, wh=.012); wrap(k, at(a, b, .14), at(a, b, .74), (5, 6, 7, 0, 1), .036, "red", inset=0, wh=.014); wrap(k, at(a, b, .78), at(a, b, .87), range(8), .028, "yellow", inset=0, wh=.010); wrap(k, at(a, b, .91), at(a, b, 1.), range(8), .040, "gun", inset=0, wh=.010)
    for s in (1, -1):
        S, l, h = flank(a, b, .22, .66, s, .42); k.rect(S, -l, l, -h, h, .048, "black", cut=h * .6, wh=.008, h0=0, low=False); k.rect(S, -l * .82, l * .1, -h * .45, h * .45, .060, "steel", cut=.012, wh=.006, low=False, h0=.02); k.bolts(S, [(l * .4, 0), (l * .75, 0)], r=.024, h=.060)
    S, l = top(a, b, .18, .70); k.bolts(S, [(x, y * r1[0] * .5) for x in (-l, l) for y in (1, -1)], r=.018, h=.050)
    drum(k, wx, wy - ww, wy + ww, wz, wr, "black", cap="steel", rim=.03, h=.022)
