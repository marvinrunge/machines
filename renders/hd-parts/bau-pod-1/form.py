"""The pod's skin, measured on the owner's own pod (classic/meshy/models/red, "Crimson Spike Fortress"): a round dome above, a square with cut corners below.
All pieces are drawn round the axis its spikes turn about (AX in the building's space); quarters are drawn once and turned (twin)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_rest import *
AX = (-.527, .2366, 0)
RZ = [(-1, 14.55), (0, 14.5), (4.8, 14.35), (9, 14.1), (10.8, 13.8), (12.3, 13.35), (13.8, 12.8), (15.3, 12.3), (16.8, 11.75), (18.3, 11.2), (19.8, 10.45), (21.3, 9.35), (22.8, 8.0), (24.3, 6.5), (25.6, 5.2)]
RD = [(-1, 17.7), (0, 17.6), (3.3, 17.0), (6.3, 15.6), (9.3, 14.3), (10.8, 13.8), (30, 0)]
ip = lambda T, z: float(np.interp(z, [t[0] for t in T], [t[1] for t in T]))
smooth = lambda T, z: (ip(T, z - .7) + 2 * ip(T, z) + ip(T, z + .7)) / 4


def rad(a, z):
    f = math.radians((a + 45) % 90 - 45); r0 = smooth(RZ, z)
    if z >= 10.8: return r0
    p, q, s = r0 / math.cos(f), max(r0, smooth(RD, z)), .5 * min(1, (10.8 - z) / 5) + 1e-3; m = min(p, q); return m - s * math.log(math.exp(-(p - m) / s) + math.exp(-(q - m) / s))


def raw(a, z): r = rad(a, z); a = math.radians(a); return V((r * math.cos(a), r * math.sin(a), z))


def nrm(a, z): u, v = raw(a + .8, z) - raw(a - .8, z), raw(a, z + .3) - raw(a, z - .3); return u.cross(v).normalized()


def S(a, z, h=0.): return raw(a, z) + nrm(a, z) * h


def on(a, z, h=0.):
    """a frame lying on the skin: a to the side (angle grows), b up"""
    n = nrm(a, z); u = V((-n.y, n.x, 0)).normalized(); F = Frame(S(a, z, h), u, n.cross(u), n); return Frame(F.o, F.u, F.v if F.v.z > 0 else -F.v, n)


def tile(k, rows, mat="red", h=.15, cols=4, h0=-.05, bolts=(), lift=0., wh=.04, **kw):
    """a plate bent over the skin; rows: (height, angle left, angle right) from below; bolts: (row share 0..1, side share 0..1)"""
    n = cols + 1; G = [[(l + (r - l) * i / cols, z) for i in range(n)] for z, l, r in rows]; m = len(G); at = lambda g, e: S(*g, e)
    P = [at(g, h + lift) for R in G for g in R] + [at(g, h0 + lift) for R in G for g in R]; q = n * m; I = lambda j, i: j * n + i; F = [(I(j, i), I(j, i + 1), I(j + 1, i + 1), I(j + 1, i)) for j in range(m - 1) for i in range(cols)]; B = [tuple(v + q for v in reversed(f)) for f in F]
    rim = [I(0, i) for i in range(n)] + [I(j, cols) for j in range(1, m)] + [I(m - 1, i) for i in range(cols - 1, -1, -1)] + [I(j, 0) for j in range(m - 2, 0, -1)]; W_ = [(a, a + q, b + q, b) for a, b in zip(rim, rim[1:] + rim[:1])]
    k.solid(P, F + B + W_, mat, hide=range(len(F), 2 * len(F)), wh=wh, soft=lambda i, j: True, fold=0, **kw)
    for a, z in bolts: bolt(k, on(a, z, h + lift), 0, 0, .09, 0)


def back(k, pts, w, h=-.03, mat="black"):
    """a dark strip under a joint: pts (angle, height) along it, w half its width in metres"""
    P = [S(a, z, h) for a, z in pts]; N = [nrm(a, z) for a, z in pts]; L, R = [], []
    for i, p in enumerate(P): d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); s = d.cross(N[i]).normalized() * w; L.append(p - s); R.append(p + s)
    n = len(P); lo = [p - m * .08 for p, m in zip(L + R, N + N)]; f = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; q = 2 * n
    rim = [*range(n), *range(2 * n - 1, n - 1, -1)]; fine, k.fine = k.fine, .35; k.solid(L + R + lo, f + [tuple(v + q for v in reversed(g)) for g in f] + [(a, a + q, b + q, b) for a, b in zip(rim, rim[1:] + rim[:1])], mat, hide=range(len(f), 2 * len(f) + len(rim)), wh=0, fold=0); k.fine = fine


# ------------------------------------------------ the dark arch round each corner: half width in degrees, height
AW, AH = 24., 12.4; HALF = .62
def arch(z, d=0.):
    """half width (degrees) of the arch at height z, d metres outside (+) or inside (-) of its middle line"""
    w, t = AW + d * 4.1, AH + d; return w * math.sqrt(max(0., 1 - (z / t) ** 2)) if z < t else 0.
g_ = lambda z, d=.045: math.degrees(d / rad(0, z))      # half a joint, in degrees


def quarters(folder, group, n=4, start=0):
    for i in range(n): twin(folder, group, str(start + i * 90), rot(start + i * 90), at=AX)
