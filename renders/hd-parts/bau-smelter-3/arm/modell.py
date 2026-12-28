"""Smelter 3, one of the four armoured arms (built along x from the building's middle, laid four times) and the hollow between two of them (laid three times)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_bergbau import *
MX = 1.65
wr = lambda t: float(np.interp(t, (5, 6.1, 15.5, 20.1, 24.9), (0, .1, 1.5, .8, .1))); z0 = lambda t: float(np.interp(t, (5, 6.1, 15.5, 20.1, 24.9), (11.36, 10.72, 5.30, 6.12, 4.63)))
wc = lambda t: float(np.interp(t, (3.9, 15.5, 19.3, 22.9, 24.9), (3.9, 2.27, 3.93, 2.76, .5))); zc = lambda t: float(np.interp(t, (3.9, 15.5, 19.3, 22.9, 24.9), (10.72, 5.26, 4.72, 4.63, 4.6)))


def flaeche(k, pts, out, mat="red", bolts=.09, h=.16, **kw):
    """a face with one armour plate on it"""
    P = [V(p) for p in pts]; k.fine = .3; face(k, P, out); k.fine = 1.; u = (P[1] - P[0]).normalized(); n = V()
    for i in range(1, len(P) - 1): n += (P[i] - P[0]).cross(P[i + 1] - P[0])
    n.normalize(); n = n if n.dot(V(out)) > 0 else -n; F = Frame(P[0], u, n.cross(u), n); q = [((p - P[0]).dot(u), (p - P[0]).dot(F.v)) for p in P]; armour(k, F, q, h=h, mat=mat, bolts=bolts, bolt_in=.45, gap=.07, **kw); return F, q


def build(k):
    k.group("arm", mirror=True); k.g["proben"] = 15
    for s in (1, -1):
        p = lambda t, w, z: P3(t, s * w, z); S, G1, B_, G2, C, G3, T, G4, P_, R0, R1 = p(15.5, 2.27, 5.26), p(14.7, 5.0, 0), p(19.3, 3.93, 4.72), p(19.2, 6.37, 0), p(22.9, 2.76, 4.63), p(24.6, 4.5, 0), p(24.9, 0, 4.63), p(27.4, 0, 0), p(20.1, 0, 6.12), p(6.1, 0, 10.72), p(3.9, 3.9, 10.72)
        flaeche(k, [G1, G2, B_, S], (0, s, .4)); F, q = flaeche(k, [G2, G3, C, B_], (.4, s, .4)); flaeche(k, [G3, G4, T, C], (1, s * .5, .4), "extra")
        flaeche(k, [C, T, p(22.5, 0, 5.36)], (.3, 0, 1), "extra", bolts=0)
        m = q[1][0] / 2; o = 1 if F.v.z > 0 else -1; vents(k, F, m - 1.1, m + 1.1, *sorted((o * 1.1, o * 2.7)), n=5, h=.27)
        k.fine = .3
        for f in ([R0, R1, S], [R0, S, p(15.5, 0, 5.26)], [p(15.5, 0, 5.26), S, P_], [S, B_, P_], [B_, C, P_], [C, T, P_]): face(k, f, UP)
        k.fine = 1.
        for a, b in ((G1, G2), (G2, G3), (G3, G4)): d = b - a; plinth(k, a, b, V((d.y * s, -d.x * s, 0)), h=.55, t=.22)
    # ---- the back plates: tiles over the ridge, each under the edge of the one above it
    st = (6.2, 8.0, 9.9, 11.8, 13.7, 15.6, 17.7, 20.1, 22.7)

    def ring(t, h):
        w, c, e = wr(t), wc(t) + .12, wc(t) + (.95 if t < 24 else .5); O = [(e, zc(t) - 1.55 * (e - wc(t))), (c, zc(t)), (w, z0(t)), (-w, z0(t)), (-c, zc(t)), (-e, zc(t) - 1.55 * (e - wc(t)))]; return [P3(t, y, z + h) for y, z in O] + [P3(t, y * .985, z - .20) for y, z in reversed(O)]
    for a, b in zip(st, st[1:]):
        k.loft([ring(a - .1, .14), ring(b + .16, .36)], "extra", cap0=False, hide=range(6, 11), wh=.09)
        A, B_ = ring(a - .1, .14), ring(b + .16, .36); p, q = (A[1] + A[2]) / 2, (B_[1] + B_[2]) / 2; n = (q - p).cross(A[2] - A[1]); n = (n if n.z > 0 else -n).normalized(); c = p.lerp(q, .62)      # the bolt sits on the tile itself
        for s in (1, -1): m = V((n.x, s * n.y, n.z)); u = V((0, 1, 0)); u = (u - m * u.dot(m)).normalized(); bolt(k, Frame((c.x, s * c.y, c.z), u, m.cross(u), m), 0, 0, .13, 0)
    # ---- the hollow between two arms, x outwards along the building's axis
    k.group("tal", mirror=True)
    for s in (1, -1): p = lambda x, y, z: P3(x, s * y, z); flaeche(k, [p(11.6, 0, 0), p(12.56, 9.35, 5.26), p(5.5, 0, 10.72)], (1, s * -.6, .8)); face(k, [p(11.6, 0, 0), p(13.9, 6.86, 0), p(12.56, 9.35, 5.26)], (1, -s * .3, .3))


def um(w, d=0.): w = math.radians(w); c, s = math.cos(w), math.sin(w); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]), (MX + d * c, d * s, 0)


if __name__ == "__main__": haupt("smelter-3-arm-hand", "bau-smelter-3/arm", build, boden=("arm", "tal"), kopien={**{f"arm{i}": ("arm", *um(45 + 90 * i)) for i in range(4)}, **{f"tal{i}": ("tal", *um(90 * i)) for i in (1, 2, 3)}})
