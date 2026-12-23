"""What the hand-built Dozer and Builder share: planes through three points, rows of slats that fill any field, arm segments and claws."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
from turm_teile import prism
lerp = lambda a, b, f: V(a).lerp(V(b), f)


def plane(a, b, c, u, up, out, o=None):
    """frame in the plane of three points: a runs along u, b towards up (both laid into the plane), origin o (laid into it too)"""
    a, b, c = V(a), V(b), V(c); n = (b - a).cross(c - a).normalized(); n = n if n.dot(V(out)) > 0 else -n; o = (a + b + c) / 3 if o is None else V(o); o = o - n * (o - a).dot(n)
    u = V(u); u = (u - n * u.dot(n)).normalized(); v = n.cross(u); v = v if v.dot(V(up)) > 0 else -v; F = B.Frame(o, u, v, n); return F


def flat(F, pts): return [((V(p) - F.o).dot(F.u), (V(p) - F.o).dot(F.v)) for p in pts]


def area(P): return sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))


def shrink(P, d):
    """convex outline moved in by d, always counter-clockwise"""
    n = len(P); P = P if area(P) > 0 else P[::-1]; L = []
    for i in range(n): (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]; l = math.hypot(x1 - x0, y1 - y0); m = (-(y1 - y0) / l, (x1 - x0) / l); L.append((m, m[0] * x0 + m[1] * y0 + d))
    o = []
    for i in range(n): (a, c), (b, e) = L[i - 1], L[i]; q = a[0] * b[1] - a[1] * b[0]; o.append(((c * b[1] - e * a[1]) / q, (a[0] * e - b[0] * c) / q))
    return o


def rows(k, F, P, pitch, h, mat="gun", field="hole", low=False, share=.62, frame=None, w=.06, fh=None, lean=(1., .45)):
    """slats along a that fill the convex outline P; frame: material of a border round it"""
    n = len(P); P = shrink(P, 0)
    if frame:
        Q = shrink(P, -w); t = fh or h * 1.15; k.loft([[F(*q, -.03) for q in Q], [F(*q, t) for q in Q], [F(*q, t) for q in P], [F(*q, 0) for q in P]], frame, cap0=False, cap1=False, wh=.010)
    k.plate(F, P, .014, field, wh=.003); b0, b1 = min(q[1] for q in P), max(q[1] for q in P); m = max(1, round((b1 - b0) / pitch)); p = (b1 - b0) / m
    def span(b):
        X = [P[i][0] + (b - P[i][1]) / (P[(i + 1) % n][1] - P[i][1]) * (P[(i + 1) % n][0] - P[i][0]) for i in range(n) if (P[i][1] - b) * (P[(i + 1) % n][1] - b) < 0]; return (min(X), max(X)) if len(X) > 1 else None
    for i in range(m):
        y0 = b0 + p * (i + .5 - share / 2); y1 = y0 + p * share; s0, s1 = span(y0), span(y1)
        if not s0 or not s1 or min(s0[1] - s0[0], s1[1] - s1[0]) < .06: continue
        q = [F(s0[0], y0, h * lean[0]), F(s0[1], y0, h * lean[0]), F(s1[1], y1, h * lean[1]), F(s1[0], y1, h * lean[1])]; d = F.n * h * .4; k.loft([[v - d for v in q], q], mat, low=low, wh=min(.014, p * .1))


def sec(x, cy, cz, hw, hh, c):
    """an arm's cross section: sides 7 top, 0 6 upper edges, 1 5 flanks, 2 4 lower edges, 3 underside"""
    return [V((x, cy + y, cz + z)) for y, z in ((hw - c, hh), (hw, hh - c), (hw, -hh + c), (hw - c, -hh), (-hw + c, -hh), (-hw, -hh + c), (-hw, hh - c), (-hw + c, hh))]


def drum(k, x, y0, y1, z, r, mat="black", n=14, cap=None, rim=.05, h=.035):
    """a joint across the arm; cap: material of the raised disc on both ends"""
    k.tube((x, y0, z), (x, y1, z), r, mat, n=n, wh=.016)
    if cap:
        for y, s in ((y0, -1), (y1, 1)):
            F = B.Frame((x, y, z), (1, 0, 0), (0, 0, 1), (0, s, 0)); disc(k, F, 0, 0, r - rim, h, cap, n=n, wh=.010); disc(k, F, 0, 0, r * .34, h * 1.9, "steel", n=8, wh=.008, low=False)
            k.bolts(F, [(math.cos(math.pi / 3 * i) * r * .58, math.sin(math.pi / 3 * i) * r * .58) for i in range(6)], r=r * .06, h=h * 1.35)


def finger(k, S, up, body="gun", blade="steel", mark="yellow", split=2, teeth=()):
    """half a claw that bends: S = [(x, z, half width, half height, lean in degrees)...] from the hinge to the tip, crown outwards; up: 1 the upper half, -1 the lower"""
    R = []; mid = lambda r: sum(r, V((0, 0, 0))) / 6; c = lambda r, f: [mid(r) + (p - mid(r)) * f for p in r]
    for x, z, w, h, t in S:
        t = math.radians(t); n = V((-math.sin(t), 0, math.cos(t))); r = [V((x, y * w, z)) + n * (q * h) for y, q in ((-1, -1), (1, -1), (1, .25), (.55, 1), (-.55, 1), (-1, .25))]; R.append([V((p.x, p.y, p.z * up)) for p in r])
    k.loft(R[:split + 1], body, cap0=False, wh=.012); k.loft([c(R[split - 1], .5), c(R[split], .86), *[c(r, .86) for r in R[split + 1:-1]], R[-1]], blade, cap0=False, wh=.010)
    wrap(k, at(R[split - 1], R[split], .25), at(R[split - 1], R[split], .92), (1, 2, 3, 4, 5), .020, mark, inset=0, wh=.006)
    for x, z, w, d in teeth: k.loft([[V((x + a, y * w, z * up)) for a, y in ((-.05, -1), (.05, -1), (.05, 1), (-.05, 1))], [V((x + a, y * w * .9, (z - d) * up)) for a, y in ((-.012, -1), (.02, -1), (.02, 1), (-.012, 1))]], blade, cap0=False, wh=.006)
