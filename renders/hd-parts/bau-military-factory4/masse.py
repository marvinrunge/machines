"""Military Factory 4: the corners of the hull (half of it, y > 0) and the plates bent over its twisted fields, for ../rumpf and ../deck"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_militaer import *
P = lambda x, y, z: V((x, y, z))
A0, B0, C0 = P(11.03, 10.91, 0), P(0, 10.91, 0), P(-8.65, 8.20, 0); A1, B1, C1 = P(13.55, 9.61, 5.19), P(2.05, 9.61, 5.75), P(-8.66, 8.20, 3.40); A2, B2, C2 = P(17.94, 6.12, 9.12), P(6.23, 7.22, 9.57), P(-6.04, 7.23, 6.77)
D, E, G = P(12.28, 5.57, 10.87), P(8.93, 4.19, 11.04), P(.56, 5.43, 10.29); CM, CB, TB, TV = P(-7.75, 0, 7.06), P(-10.26, 0, 3.33), P(-2.12, 0, 10.8), P(7.36, 0, 11.16); H1, H2, H3, HB, HV, NASE = P(17.35, 2.66, 13.40), P(14.24, 3.38, 13.43), P(12.07, 2.54, 13.51), P(11.05, 0, 13.57), P(18.88, 0, 13.41), P(21.58, 0, 9.11)
MID = P(4, 0, 5)


def tri(k, *q, mat="black"): c = sum(q, V()) / len(q); [face(k, [q[0], a, b], (c - MID), mat) for a, b in zip(q[1:], q[2:])]


def bi(q, u, v): return (q[0].lerp(q[1], u)).lerp(q[3].lerp(q[2], u), v)


def base(k, q, a0, a1, b0, b1): k.fine = .4; c = [bi(q, a0, b0), bi(q, a1, b0), bi(q, a1, b1), bi(q, a0, b1)]; [face(k, t, sum(t, V()) / 3 - MID) for t in (c[:3], [c[0], c[2], c[3]])]; k.fine = 1.


def tile(k, q, u0, u1, v0, v1, h=.20, mat="red", gap=.05, bolts=.085, n=1):
    """one plate on the bent field q (four corners, the first two its foot): folded along its diagonal; n: so many steps along u"""
    us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]; T = []
    for a, b in zip(us, us[1:]): c = [bi(q, a, v0), bi(q, b, v0), bi(q, b, v1), bi(q, a, v1)]; T += [[c[0], c[1], c[2]], [c[0], c[2], c[3]]] if (c[2] - c[3]).length > .05 else [[c[0], c[1], c[2]]]
    b0, b1 = (0 if v0 < .14 else v0), (1 if v1 > .9 else v1); a0, a1 = (0 if u0 < .03 else u0), (1 if u1 > .96 else u1); base(k, q, a0, a1, b0, b1)      # the dark skin below bends along the plate's own diagonal
    k.mid = MID; k.skin(T, h, mat, inset=gap, wh=.045)
    if bolts:
        c = [bi(q, u0, v0), bi(q, u1, v0), bi(q, u1, v1), bi(q, u0, v1)]; m = sum(c, V()) / 4
        for i in range(4):
            a, b, d = c[i], c[(i + 1) % 4], c[(i + 3) % 4]
            if (b - a).length < 1 or (d - a).length < 1: continue
            u, v = (b - a).normalized(), (d - a).normalized(); F = Frame(a, u, (v - u * v.dot(u)).normalized(), m - MID); bolt(k, F, *[((u * .40 + v * .40).dot(w)) for w in (F.u, F.v)], bolts, h)


def on(q, u0, u1, v0, v1, upper):
    """a frame in the middle of one half of a plate on q: the lower or the upper triangle"""
    c = [bi(q, u0, v0), bi(q, u1, v0), bi(q, u1, v1), bi(q, u0, v1)]; t = [c[0], c[2], c[3]] if upper else c[:3]; m = sum(t, V()) / 3; n = (t[1] - t[0]).cross(t[2] - t[0]).normalized(); n = n if n.dot(m - MID) > 0 else -n; u = ((c[2] - c[3]) if upper else (c[1] - c[0])).normalized(); u = u if u.x > 0 else -u; v = n.cross(u); return Frame(m, u, v if v.z > 0 else -v, n)


def mir(q, s): return [P(p.x, p.y * s, p.z) for p in q]
