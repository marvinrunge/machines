"""What the two Overseers share: the kit, the blade that stands on a shoulder, a deep window, an oval grille."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *


def fin(k, x, s, pts, foot):
    """a blade across the machine at x: red, its core yellow, a dark shoe at its foot (y, z, half width, height, normal (y, z))"""
    P = [V((x, s * y, z)) for y, z in pts]; c = sum(P, V((0, 0, 0))) / len(P); D = V((.032, 0, 0)); k.loft([[p - D for p in P], [p + D for p in P]], "red", wh=.012)
    q = [c.lerp(p, .60) for p in P]; k.loft([[p - D * 1.3 for p in q], [p + D * 1.3 for p in q]], "yellow", low=False, wh=.005)
    y, z, w, h, n = foot; F = B.Frame((x, s * y, z), (1, 0, 0), V((0, s * n[1], -n[0])).normalized(), (0, s * n[0], n[1])); k.plate(F, [(-.15, -w), (.15, -w), (.15, w), (-.15, w)], h, "gun", taper=.03, wh=.012)


def deep(k, F, a0, a1, b0, b1, n, h=.10, w=.05, mat="lamp", frame="gun", upright=False):
    """a window with a high frame, the slats lie deep inside and glow"""
    k.rect(F, a0, a1, b0, b1, .012, "hole", h0=-.02, wh=.003, low=False)
    for x0, x1, y0, y1 in ((a0 - w, a1 + w, b0 - w, b0), (a0 - w, a1 + w, b1, b1 + w), (a0 - w, a0, b0, b1), (a1, a1 + w, b0, b1)): k.rect(F, x0, x1, y0, y1, h, frame, h0=-.02, wh=.010)
    p = ((a1 - a0) if upright else (b1 - b0)) / n
    for i in range(n):
        q = (a0 + p * (i + .22), a0 + p * (i + .78), b0, b1) if upright else (a0, a1, b0 + p * (i + .22), b0 + p * (i + .78)); k.rect(F, *q, h * .44, mat, h0=0, low=False, wh=.010)


def oval(k, F, a, b, r, sx, bars=5, h=.10, n=16):
    T.grille(k, F, a, b, r, bars=bars, h=h, n=n, sx=sx); P = lambda q, z: [F(a + math.cos(2 * math.pi * i / n) * (r + q), b + math.sin(2 * math.pi * i / n) * (r * sx + q), z) for i in range(n)]
    k.loft([P(.045, .02), P(.045, .068), P(-.01, .068), P(-.01, .02)], "black", cap0=False, cap1=False, low=False, wh=.006)


def flame(k, P, s, up, f=1., h=.060):
    """two yellow tongues on the red plate over the outline P (its first edge the inner one, from below upwards), growing out of the yellow field below"""
    c = sum(P, V((0, 0, 0))) / len(P); u = ((P[1] + P[2]) / 2 - (P[0] + P[3]) / 2).normalized(); n = (P[1] - P[0]).cross(P[3] - P[0]).normalized(); v = n.cross(u); v = v if v.z > 0 else -v; F = B.Frame(c, u, v, up)
    k.plate(F, [(a * f, b * f) for a, b in M.curve([(-.58, -.25), (-.56, .05), (-.24, .23), (-.34, -.02), (-.01, .09), (-.10, -.17), (.14, -.25), (-.20, -.25)], 6)], h, "yellow", h0=.02, low=False, wh=.004)


def rotor(k, F, a, b, r, h=.115, blades=9, n=20):
    """a round exhaust: steel ring, broad leaning blades and a hub in the picture maps, no higher than the bake can see"""
    P = lambda q, z: [F(a + math.cos(2 * math.pi * i / n) * q, b + math.sin(2 * math.pi * i / n) * q, z) for i in range(n)]
    k.loft([P(r, -.02), P(r, h * .75), P(r * .94, h), P(r * .82, h), P(r * .80, .03)], "steel", cap0=False, cap1=False, wh=.012); k.loft([P(r * .84, 0), P(r * .84, .034)], "hole", cap0=False, wh=.003)
    for i in range(blades):
        t = 2 * math.pi * i / blades; w = 2 * math.pi / blades * .62; q = [(t, .22), (t + .10, .80), (t + .10 + w, .80), (t + w * .9, .22)]; z = [.066, .070, .040, .040]; L = [F(a + math.cos(u) * v * r, b + math.sin(u) * v * r, y) for (u, v), y in zip(q, z)]; k.loft([[p - F.n * .03 for p in L], L], "steel", low=False, wh=.005)
    k.loft([P(r * .27, 0), P(r * .24, .078)], "gun", cap0=False, low=False, wh=.012)
