"""what the rooms of the second round share, on top of masse.py: faces at full sharpness with plates drawn into the maps, fields of small light slots, ribs"""
import random
from masse import *
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


def flach(k, F, poly, mat="black", h=0., share=1.):
    """a bare face of the room"""
    leib(k, [F(a, b, h) for a, b in poly], F.n, mat, share=share)


def platten(k, F, poly, xs, zs, mats, h=.05, bolts=.055, low=False, gap=.05, **kw):
    """the face poly in plates: joints at xs and zs (the outer bounds included), paints taken in turn: mats[row][column]; None leaves a field open"""
    for j, (b0, b1) in enumerate(zip(zs, zs[1:])):
        for i, (a0, a1) in enumerate(zip(xs, xs[1:])):
            m = mats[j % len(mats)]; m = m[i % len(m)] if isinstance(m, (list, tuple)) else m; q = cut(cut(poly, 0, a0, a1), 1, b0, b1)
            q = [p for n, p in enumerate(q) if math.dist(p, q[n - 1]) > .02]
            if m is None or len(q) < 3 or min(max(p[0] for p in q) - min(p[0] for p in q), max(p[1] for p in q) - min(p[1] for p in q)) < .3: continue
            armour(k, F, q, h=h, mat=m, gap=gap, bolts=bolts if min(a1 - a0, b1 - b0) > 1.1 else 0, bolt_in=.24, low=low, wh=.025, **kw)


def schlitze(k, F, a0, a1, b0, b1, na, nb, saat=1, voll=.55, h=.03, mat="lamp"):
    """pale light slots of different sizes in rows on a dark field, as the original draws them; na along a, nb along b"""
    r = random.Random(saat); k.rect(F, a0, a1, b0, b1, h - .02, "gun", low=False, wh=.02); da, db = (a1 - a0) / na, (b1 - b0) / nb
    for j in range(nb):
        i = 0
        while i < na:
            n = 2 if r.random() < .3 and i + 1 < na else 1; a, b = a0 + da * i + da * .12, b0 + db * j + db * .2; e, f = a + da * (n - .24), b + db * .6; m = mat if r.random() < voll else "black"
            k.rect(F, a, e, b, f, h + .05, "gun", cut=.04, low=False, wh=.02); k.rect(F, a + .06, e - .06, b + .06, f - .06, h + .06, m, cut=.02, low=False, wh=.01, h0=h + .02); i += n


def leiste(k, F, a0, a1, b0, b1, h, mat="steel", ends=False, **kw):
    """a ledge along a: three faces in the mesh, its ends left out"""
    k.rect(F, a0, a1, b0, b1, h, mat, h0=-.02, hide=() if ends else (1, 3), **{"wh": .025, **kw})


def wulst(k, F, poly, h, n, a0, a1, b0, b1, mat="gun", rippe="black"):
    """a dark box with upright ribs in front, as the vents in the labs' corners"""
    k.plate(F, poly, h, mat, wh=.05); G = Frame(F(0, 0, h), F.u, F.v, F.n); d = (a1 - a0) / n
    for i in range(n): a = a0 + d * (i + .5); k.tube(G(a, b0, .0), G(a, b1, .0), d * .40, rippe, n=16, low=False, wh=.01)


def facette(k, pts, out, rows=(0, 1), cols=(-99, 99), mats="extra", body="black", share=1., h=.06, bolts=.07, gap=.07, low=False):
    """a flat piece of a vault: corners pts (the first two its foot), plates in the maps; rows: shares of its height, cols: places along its foot from the foot's middle"""
    mats = [mats] if isinstance(mats, str) else mats; q = [V(p) for p in pts]; n = (q[1] - q[0]).cross(q[2] - q[0]).normalized(); n = n if n.dot(V(out)) > 0 else -n; leib(k, q, n, body, share=share); u = (q[1] - q[0]).normalized(); v = n.cross(u); v = v if v.dot(q[2] - q[0]) > 0 else -v
    G = Frame((q[0] + q[1]) / 2, u, v, n); poly = [((p - G.o).dot(u), (p - G.o).dot(v)) for p in q]; b1 = max(p[1] for p in poly); f = k.fine; k.fine = share; platten(k, G, poly, list(cols), [b1 * r for r in rows], mats, h=h, bolts=bolts, gap=gap, low=low); k.fine = f; return G


def grat(k, pts, out, w=.18, h=.16, mat="gun", rund=False):
    """a rib along a line of points, standing out towards out (one vector, or one for each point)"""
    P_ = [V(p) for p in pts]; R = []
    for i, p in enumerate(P_):
        d = ((P_[i + 1] if i + 1 < len(P_) else p) - (P_[i - 1] if i else p)).normalized(); o = V(out[i] if isinstance(out[0], (tuple, list, V)) else out); o = (o - d * o.dot(d)).normalized(); s = d.cross(o); R.append([p - s * w - o * .06, p - s * w * .7 + o * h, p + s * w * .7 + o * h, p + s * w - o * .06])
    k.loft(R, mat, cap0=False, cap1=False, hide=[4 * i + 3 for i in range(len(R) - 1)], wh=.03)
