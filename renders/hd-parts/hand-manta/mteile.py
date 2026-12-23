"""What the Manta's pieces share."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-reaper")
from mathutils import Vector as V
import baukasten as B
from rteile import vent


def lie(o, up): o = V(o); u = V(up).normalized(); n = u.cross(V((0, 1, 0))); n = n if n.z > 0 else -n; return B.Frame(o, (0, 1, 0), u, n)      # a frame on a face that runs level across: a to the right, b along up


def torus(k, rings, mat, **kw):
    """a closed ring: the last ring joins the first again, nothing is capped (a loft without caps is closed in the fine mesh)"""
    n, m = len(rings[0]), len(rings); k.solid([p for r in rings for p in r], [(i * n + j, i * n + (j + 1) % n, (i + 1) % m * n + (j + 1) % n, (i + 1) % m * n + j) for i in range(m) for j in range(n)], mat, **kw)


class Along:
    """a limb's own straight frame in the x-z plane: t along it from o, n to its front"""
    def __init__(s, o, e): s.o = V(o); s.d = (V(e) - s.o).normalized(); s.L = (V(e) - s.o).length; s.n = V((-s.d.z, 0, s.d.x))
    def __call__(s, t, n, y=0.): return s.o + s.d * t + s.n * n + V((0, y, 0))
    def ring(s, t, front, back, w, c, wb=None):
        """six corners: a front face half w wide, bevels of c, the sides, the back half wb wide; order: front left, front right, right edge, back right, back left, left edge"""
        wb = w if wb is None else wb; return [s(t, front, -w), s(t, front, w), s(t, front - c, w + c), s(t, back, wb), s(t, back, -wb), s(t, front - c, -w - c)]
    def flat(s, F, pts): return [((p - F.o).dot(F.u), (p - F.o).dot(F.v)) for p in pts]
