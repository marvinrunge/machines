"""Civilian Lab 3, the two arms that slope down to the slat mouths (fluegel) and the grey pyramids in the four corners between them (node lac3e). Built round the axis (0, -.13), facing +x."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-lab-3/seiten"


def build(k):
    # ---- the short arms: length from 7.95 to 21.12, height from 9.86 to 3.54
    k.group("fluegel", mirror=True); Y = 5.40; X0, X1 = 7.95, 21.12; top = lambda x: 9.86 - (x - X0) * 6.32 / (X1 - X0)
    for s in (1, -1):
        F = Frame((0, s * Y, 0), (1, 0, 0), UP, (0, s, 0)); q = [(7.5, 8.2), (20.6, 0), (X1, 0), (X1, 3.54), (7.5, top(7.5))]; leib(k, [(a, s * Y, b) for a, b in q], (0, s, 0)); courses(k, F, [(7.5, 8.15), (20.6, .0), (X1, .0), (X1, 3.50), (7.5, top(7.5) - .06)], [[18.2], [14.2], [10.8]], [.0, 2.5, 5.0, 10.2], h=.18, bolts=.08); edge_beam(k, (7.8, s * Y, top(7.8) + .02), (X1, s * Y, top(X1) + .02), .20, "gun", out=(0, 0, 1), cap0=False)
        G = Frame((0, s * (Y + .15), 0), (1, 0, 0), UP, (0, s, 0)); vents(k, G, 18.9, 20.4, 1.45, 2.6, n=4, h=.17)
    M = Frame((X1, 0, 0), (0, 1, 0), UP, (1, 0, 0)); m = 4.55; k.rect(M, -Y - .1, Y + .1, .02, .77, .22, "red", wh=.06); k.rect(M, -Y - .1, Y + .1, 2.79, 3.56, .22, "red", wh=.06); [k.rect(M, *sorted((s * m, s * (Y + .1))), .77, 2.79, .22, "red", h0=-.02, wh=.05) for s in (1, -1)]; [bolt(k, M, a, b, .08, .22) for a in (-4.9, -2.5, 0, 2.5, 4.9) for b in (.4, 3.18)]
    # the mouth: a dark throat with four heavy slats
    k.fine = .3; d = 1.3; face(k, [(X1 - d, -m, .77), (X1 - d, m, .77), (X1 - d, m, 2.79), (X1 - d, -m, 2.79)], (1, 0, 0), "hole"); face(k, [(X1, -m, .77), (X1, m, .77), (X1 - d, m, .77), (X1 - d, -m, .77)], (0, 0, 1), "hole"); face(k, [(X1, -m, 2.79), (X1, m, 2.79), (X1 - d, m, 2.79), (X1 - d, -m, 2.79)], (0, 0, -1), "hole")
    for s in (1, -1): face(k, [(X1, s * m, .77), (X1 - d, s * m, .77), (X1 - d, s * m, 2.79), (X1, s * m, 2.79)], (0, -s, 0), "hole")
    k.fine = 1.
    for i in range(4): z = .98 + .46 * i; k.loft([[V((x, y, b)) for x, b in ((X1 - .04, z), (X1 - .04, z + .12), (X1 - .70, z + .42), (X1 - .70, z + .30))] for y in (-m, m)], "steel", cap0=False, cap1=False, wh=.03)
    for y in (-1.55, 1.55): k.rect(M, y - .12, y + .12, .77, 2.79, .08, "gun", h0=-.1, wh=.03)
    # ---- the pyramid between them, in the quarter +x +y (both turned the same way as the building)
    k.group("ecke"); A, B, C_ = V((5.40, 6.90, 9.0)), V((17.0, 6.90, 0)), V((5.40, 20.9, 0)); u = (C_ - B).normalized(); n = u.cross(A - B).normalized(); n = n if n.z > 0 else -n; v = n.cross(u); v = v if v.z > 0 else -v; F = Frame(B, u, v, n); w = (C_ - B).length; ap = ((A - B).dot(u), (A - B).dot(v)); T = [(0, 0), (w, 0), ap]
    leib(k, [B, C_, A], n); S = shrink(T, .75); low = 2.3; armour(k, F, cut(shrink(T, .62), 1, .6, low), h=.22, mat="extra", bolts=.09, bolt_in=.45); up = cut(shrink(T, .62), 1, low, None); c = ap[0]; armour(k, F, cut(up, 0, None, c - .30), h=.22, mat="extra", bolts=.09, bolt_in=.5); armour(k, F, cut(up, 0, c + .30, None), h=.22, mat="extra", bolts=.09, bolt_in=.5)
    for p, q in ((T[0], T[1]), (T[1], T[2]), (T[2], T[0])):      # the dark border
        P, Q = V((*p, 0)), V((*q, 0)); d = (Q - P).normalized(); i = V((-d.y, d.x, 0)); e = .58; L = [P, Q, Q + i * e, P + i * e]; t = [(P.x, P.y), (Q.x, Q.y)]; z = shrink(T, e); near = lambda o: min(z, key=lambda r: math.dist(r, o)); k.plate(F, [t[0], t[1], near(t[1]), near(t[0])], .34, "gun", wh=.06)
    pipe(k, [F(c, low - .2, .12), F(c, ap[1] - 1.6, .12)], .20, "gun", n=8, cap=(False, False), rings=((0, .2), (0, .55), (0, .88))); r = c - 3.0 if c > w / 2 else c + 3.0; porthole(k, F, r, low + 2.35, 1.45, bars=6, h=.42, mat="gun", n=20, on=.22)


main("civilian-lab-3-side-hand", D, build); O = (0, -.13, 0)
for n, d in (("r", 90), ("l", -90)): stellen(D, "fluegel", n, d, O)
for n, d, f in (("vr", 0, 0), ("vl", 0, 1), ("hl", 180, 0), ("hr", 180, 1)): stellen(D, "ecke", n, d, O, flip=bool(f))
