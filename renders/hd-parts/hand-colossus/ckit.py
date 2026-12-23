"""What the pieces of the Colossus share: hip space, metres of the rig (x forward, y right, z up from the ground)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
sys.path.insert(0, W + "hand-reaper"); from rteile import vent
sys.path.insert(0, W + "hand-harvester"); from hteile import Hull, hose, rost
Q16 = [(1, .36), (.925, .68), (.73, .91), (.42, 1), (-.42, 1), (-.74, .91), (-.93, .68), (-1, .36)]      # a quarter-round plan: sides 0 1 2 front corner, 3 flank, 4 5 6 back corner, 7 back, 8-14 the same of the left, 15 front


def plan(z, x1, x0, w): c, a = (x1 + x0) / 2, (x1 - x0) / 2; R = [V((c + a * x, w * y, z)) for x, y in Q16]; return R + [V((p.x, -p.y, p.z)) for p in reversed(R)]


class Body(Hull):
    """plates and frames for both sides at once: j 0-7 and 15 name the right side's faces, s = -1 the left's; u runs from the front to the back"""
    def J(s, j, sd): return j if sd > 0 or j in (7, 15) else 14 - j
    def cells(s, j, sd, u0, u1, v0, v1): return s.sheet(s.J(j, sd), *((u0, u1) if sd > 0 or j in (7, 15) else (1 - u1, 1 - u0)), v0, v1)
    def F(s, j, sd, u, v): return s.fr(s.J(j, sd), u if sd > 0 or j in (7, 15) else 1 - u, v)
    def at(s, j, sd, u, v): return s.P(s.J(j, sd), u if sd > 0 or j in (7, 15) else 1 - u, v)
    def plate(s, k, js, v0, v1, h, mat, e0=.03, e1=.03, **kw):
        """one plate folded over the faces js (front to back), e0 and e1 the parts left free at its two ends"""
        for sd in (1,) if js[0] in (7, 15) else (1, -1):      # the middle faces only once
            f = []
            for i, j in enumerate(js): f += s.cells(j, sd, e0 if i == 0 else 0, 1 - e1 if i == len(js) - 1 else 1, v0, v1)
            k.mid = s.mid; k.skin(f, h, mat, **kw)
    def bolts(s, k, j, L, r=.06, h=.12):
        for sd in (1, -1): [k.bolts(s.F(j, sd, u, v), [(0, 0)], r=r, h=h) for u, v in L]


def circ(o, u, w, r, n, turn=0.): return [o + (u * math.cos(2 * math.pi * (i + turn) / n) + w * math.sin(2 * math.pi * (i + turn) / n)) * r for i in range(n)]


def drum(k, o, d, L, mat, n=16, nh=48, low=True, cap0=False, cap1=False, wh=.02, coarse=None):
    """a round body along d from rings (way along d, radius): coarse in the game's mesh, fine in the maps; coarse: fewer rings for the game's mesh"""
    o, d = V(o), V(d).normalized(); u = (V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).cross(d).normalized(); w = d.cross(u)
    if low: k.loft([circ(o + d * t, u, w, r, n) for t, r in coarse or L], mat, cap0=cap0, cap1=cap1, high=False)
    k.loft([circ(o + d * t, u, w, r, nh) for t, r in L], mat, cap0=cap0, cap1=cap1, low=False, wh=wh); return B.Frame(o, u, w, d)


def run(name, piece, build, ext=.14, dist=.30, ao=.50, edge=.055):
    a = sys.argv[sys.argv.index("--") + 1:]; k = B.Kit(name, W + "hand-colossus/" + piece + "/bau/"); k.mid = V((0, 0, 0)); build(k); k.run(int(a[0]), ext=ext, dist=dist, ao=ao, edge=edge)
