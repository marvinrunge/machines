"""What the three hand-built Grunts and their bolters share (user 2026-12-22: rebuild Meshy machines by hand, "erstmal die Grunts")."""
import math, sys
from mathutils import Vector as V
import baukasten as B, teile as T, teile_mehr as M
from turm_teile import cross, turnx, at, wrap, W


def slope(p, q, out, y=0.):
    """frame on the face through the outline points p, q = (x, z): a runs along y, b from p to q in metres from the middle; and half its length"""
    d = V((q[0] - p[0], 0, q[1] - p[1])); return B.Frame(((p[0] + q[0]) / 2, y, (p[1] + q[1]) / 2), (0, 1, 0), d.normalized(), out), d.length / 2


def chevron(k, F, a, b, w, t, h, mat="yellow", up=1, n=2, gap=.05, low=False):
    """n nested chevrons, the first tip at (a, b), half width w, bar t, opening towards up"""
    for i in range(n):
        c = b - up * i * (t + gap)
        for s in (1, -1): k.plate(F, [(a, c), (a + s * w, c + up * w * .75), (a + s * w, c + up * (w * .75 + t)), (a, c + up * t)], h, mat, h0=0, low=low, wh=.005)


def octo(x0, x1, z0, z1, y, c=.05):
    """a ring round the y axis with cut corners"""
    return [V((x, y, z)) for x, z in ((x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c))]


def disc(k, F, a, b, r, h, mat, h0=0., n=24, r1=None, **kw):
    P = lambda q, z: [F(a + math.cos(2 * math.pi * i / n) * q, b + math.sin(2 * math.pi * i / n) * q, z) for i in range(n)]; k.loft([P(r, h0), P(r1 or r, h)], mat, cap0=False, **kw)


def hoop(k, F, a, b, r0, r1, h, mat, h0=0., n=24, **kw):
    """a flat ring between the radii"""
    P = lambda q, z: [F(a + math.cos(2 * math.pi * i / n) * q, b + math.sin(2 * math.pi * i / n) * q, z) for i in range(n)]; k.loft([P(r1, h0), P(r1, h), P(r0, h), P(r0, h0)], mat, cap0=False, cap1=False, **kw)


def ringx(q, x, y=0., z=0., n=16): return [V((x, y + math.cos(2 * math.pi * i / n) * q, z + math.sin(2 * math.pi * i / n) * q)) for i in range(n)]


def muzzle(k, x0, x1, r, y=0., z=0., n=16):
    """a hollow steel mouth from x0 to x1"""
    k.loft([ringx(r * .87, x0, y, z, n), ringx(r, x0 + .02, y, z, n), ringx(r, x1 - .02, y, z, n), ringx(r * .87, x1, y, z, n), ringx(r * .58, x1, y, z, n), ringx(r * .5, x0 + .02, y, z, n)], "steel", cap0=False, cap1=False, wh=.007); k.loft([ringx(r * .55, x0, y, z, n), ringx(r * .55, x0 + .025, y, z, n)], "hole", cap0=False, wh=.002)


def main(name, folder, build, edge=.022, ao=.25):
    a = sys.argv[sys.argv.index("--") + 1:]; k = B.Kit(name, W + folder + "/bau/"); k.mid = V((0, 0, 0)); build(k); k.run(int(a[0]), ext=.05, dist=.11, ao=ao, edge=edge)
