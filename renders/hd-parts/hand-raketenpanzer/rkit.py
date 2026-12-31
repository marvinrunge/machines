"""What the pieces of the rocket tank share (user 2026-12-30: "A", after renders/concepts/raketenpanzer). Metres of the prototype, x forward, y right, z up from the ground; setzen.py makes it 1.7 times as big."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
sys.path.insert(0, W + "hand-reaper"); from rteile import vent


def ring(o, d, r, n, turn=.5):
    d = V(d).normalized(); u = (V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).cross(d).normalized(); w = d.cross(u); return [V(o) + (u * math.cos(2 * math.pi * (i + turn) / n) + w * math.sin(2 * math.pi * (i + turn) / n)) * r for i in range(n)]


def drum(k, o, d, L, mat, n=14, nh=48, coarse=None, low=True, cap0=False, cap1=False, wh=.008):
    """round along d from (way, radius): few sides in the game's mesh, many in the maps"""
    d = V(d).normalized(); f = lambda q, m, t: [ring(V(o) + d * a, d, r, m, t) for a, r in q]
    if low: k.loft(f(coarse or L, n, .5), mat, cap0=cap0, cap1=cap1, high=False)
    k.loft(f(L, nh, 0), mat, cap0=cap0, cap1=cap1, low=False, wh=wh)


def handle(k, a, b, out, r=.027, mat="gun", low=True):
    """a bent grip from a to b, standing off by out"""
    a, b, out = V(a), V(b), V(out); t = (b - a).normalized(); e = out.length * .45; s = t.cross(out).normalized()
    for P, n, hi in (([a, a + out * .72, a + out + t * e, b + out - t * e, b + out * .72, b], 4, False), ([a, a + out * .6, a + out * .88 + t * e * .35, a + out + t * e, b + out - t * e, b + out * .88 - t * e * .35, b + out * .6, b], 14, True)):
        R = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); w = d.cross(s).normalized(); R.append([p + (s * math.cos(2 * math.pi * (j + .5) / n) + w * math.sin(2 * math.pi * (j + .5) / n)) * r * (1.12 if n == 4 else 1) for j in range(n)])
        if hi or low: k.loft(R, mat, cap0=False, cap1=False, low=not hi, high=hi, wh=0)
    for p in (a, b): drum(k, p, out, [(-.01, r * 1.9), (.022, r * 1.9)], mat, low=False, cap1=True, nh=20, wh=.004)


def slabx(k, P, y0, y1, mat, **kw): k.loft([[V((x, y0, z)) for x, z in P], [V((x, y1, z)) for x, z in P]], mat, **kw)      # an outline in x, z drawn out to the side
def boltline(k, a, b, n, out, r=.036, h=.026):
    a, b = V(a), V(b); d = (b - a).normalized(); F = B.Frame(a, d, V(out).cross(d), out); k.bolts(F, [((b - a).length * (i + .5) / n, 0) for i in range(n)], r=r, h=h)


def run(name, piece, build):
    a = sys.argv[sys.argv.index("--") + 1:]; k = B.Kit(name, W + "hand-raketenpanzer/" + piece + "/bau/"); k.mid = V((0, 0, 0)); build(k); k.run(int(a[0]), ext=.05, dist=.11, ao=.28, edge=.024)
