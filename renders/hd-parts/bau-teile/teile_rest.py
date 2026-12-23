"""Parts of the last group: Beacon 1 and 3, Pod 1, the ICBM silo. trunk(...): the sides of a regular tapered body; twin(...): a further copy of a finished group in any place; blade(...): the beacons' framed blade."""
from bau_teile import *


def twin(folder, group, name, R=((1, 0, 0), (0, 1, 0), (0, 0, 1)), at=(0, 0, 0), mid=(0, 0, 0)):
    """after main(): group once more, its points p at R (p - mid) + mid + at (R may mirror); stands in bau.json as <piece>/<group>@<name>"""
    d = W + folder + "/bau/"; z = np.load(d + group + ".npz"); M = np.array(R, float); c = np.array(mid, float); np.savez(d + group + "@" + name + ".npz", p=(z["p"] - c) @ M.T + c + np.array(at), n=z["n"] @ np.linalg.inv(M), uv=z["uv"])


def rot(deg): c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return ((c, -s, 0), (s, c, 0), (0, 0, 1))


def ring(n, r, z, phase=0., c=(0, 0)): return [V((c[0] + r * math.cos(math.tau * i / n + math.radians(phase)), c[1] + r * math.sin(math.tau * i / n + math.radians(phase)), z)) for i in range(n)]


def trunk(k, n, r0, z0, r1, z1, phase=0., body="black"):
    """a tapered regular body (r: to its corners), open above and below: its dark skin, and for every side its frame, outline, height"""
    A, B_ = ring(n, r0, z0, phase), ring(n, r1, z1, phase); out = []
    for i in range(n):
        j = (i + 1) % n; m = (A[i] + A[j]) / 2; o = V((m.x, m.y, .1)); body and face(k, [A[i], A[j], B_[j], B_[i]], o, body); out.append(wall(A[i], A[j], B_[j], B_[i], o))
    return out


def edges(k, n, r0, z0, r1, z1, r=.08, mat="gun", phase=0.):
    for a, b in zip(ring(n, r0, z0, phase), ring(n, r1, z1, phase)): edge_beam(k, a, b, r, mat, out=(a.x, a.y, .1), cap0=False, cap1=False)


def blade(k, O, I, core="black", rim="red", ribs=5, rib="steel"):
    """a red frame, open on both faces, round a dark core with ribs. O: [(outer face point, inner face point)] round the outline, foot left, mid left, tip, mid right, foot right; I: the same for the opening"""
    n = len(O); pts = [V(p) for (a, b), (c, d) in zip(O, I) for p in (a, c, d, b)]; k.solid(pts, [(i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) % n * 4 + (j + 1) % 4, (i + 1) % n * 4 + j) for i in range(n) for j in range(4)], rim, wh=.05, fold=1.)
    m = [(V(a).lerp(V(b), .30), V(a).lerp(V(b), .70)) for a, b in I]
    for s in (0, 1):
        q = [p[s] for p in m]; o = (q[0] + q[4]) / 2 - (m[0][1 - s] + m[4][1 - s]) / 2
        face(k, [q[0], q[1], q[3], q[4]], o, core, t=.03); face(k, [q[1], q[2], q[3]], o, core, t=.03)
        L, R, L1, R1 = q[0], q[4], q[1], q[3]; u = (R - L).normalized()
        for i in range(ribs):
            t = (i + .6) / (ribs + .4); a, b = L.lerp(L1, t), R.lerp(R1, t); h = (b - a).length * .40; F = Frame((a + b) / 2, u, (L1 + R1 - L - R).normalized(), o)
            k.rect(F, -h, h, -.13, .13, .11, rib if i % 2 == 0 else "gun", h0=-.02, wh=.035, low=False)
        F = Frame((L1 + R1) / 2, u, (q[2] * 2 - L1 - R1).normalized(), o); H = (q[2] - (L1 + R1) / 2).length; w0 = (R1 - L1).length * .20
        k.plate(F, [(-w0, .12), (w0, .12), (w0 * .3, H * .7), (-w0 * .3, H * .7)], .10, "gun", low=False, wh=.03)
