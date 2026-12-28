"""Smelter 3, the furnace cone with the melt in its mouth, the gate in front, and one of the three sand-coloured hoods between the arms (laid three times)."""
import sys, importlib.util; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_bergbau import *
_s = importlib.util.spec_from_file_location("arm_modell", "C:/Projekte/machines/renders/hd-parts/bau-smelter-3/arm/modell.py"); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); flaeche, um, MX = _m.flaeche, _m.um, _m.MX
HALF, TOP, C, XF = 3.53, 4.60, .42, 14.34


def build(k):
    k.stripe = ((1, 1, 1), 1.5); k.group("kegel", mirror=True); n = 16; ri = lambda r, z: [P3(math.cos(math.tau * (i + .5) / n) * r, math.sin(math.tau * (i + .5) / n) * r, z) for i in range(n)]
    k.loft([ri(6.3, 10.1), ri(6.3, 10.75), ri(6.0, 11.0)], "red", cap0=False, cap1=False, wh=.06); k.loft([ri(5.85, 10.9), ri(4.35, 13.2)], "gun", cap0=False, cap1=False, wh=.03); k.loft([ri(4.45, 13.1), ri(4.45, 13.45), ri(4.2, 13.6)], "steel", cap0=False, cap1=False, wh=.05); k.loft([ri(4.1, 13.5), ri(2.95, 15.4)], "gun", cap0=False, cap1=False, wh=.03)
    k.loft([ri(3.1, 15.3), ri(3.1, 15.75), ri(2.95, 15.88), ri(2.4, 15.88), ri(2.3, 15.75)], "gun", cap0=False, cap1=False, wh=.04); k.fine = .7; k.loft([ri(2.32, 15.78), ri(2.2, 14.4)], "black", cap0=False, cap1=False, wh=.02); k.fine = 1.
    for i in range(n):      # plates up the cone, slats between some of them
        a = math.tau * i / n; e, t = P3(math.cos(a), math.sin(a), 0), P3(-math.sin(a), math.cos(a), 0); q = math.cos(math.pi / n)
        for r0, u0, r1, u1 in ((5.85, 10.95, 4.35, 13.15), (4.1, 13.55, 2.95, 15.35)):
            F = Frame(e * (r0 * q) + V((0, 0, u0)), t, (e * ((r1 - r0) * q) + V((0, 0, u1 - u0))).normalized(), e * (u1 - u0) + V((0, 0, (r0 - r1) * q))); H = math.hypot((r1 - r0) * q, u1 - u0)
            if r0 > 5: k.plate(F, [(-.92, .3), (.92, .3), (.72, H - .25), (-.72, H - .25)], .12, "black" if i % 2 else "gun", h0=-.03, wh=.04)
            if r0 > 5 and i % 4 == 2: vents(k, F, -.42, .42, .75, 1.9, n=4, h=.20, low=False, on=.11)
            if r0 < 5 and i % 4 == 0: [k.rect(F, -.28, .28, .45 + .38 * j, .65 + .38 * j, .06, "hole", h0=-.02, wh=.01, low=False) for j in range(3)]
        bolt(k, Frame(e * (6.3 * q) + V((0, 0, 10.45)), t, UP, e), 0, 0, .09, 0)
    for s in (1, -1):
        for w, z, r1, zz in ((22, 14.3, 7.6, 8.4), (152, 14.3, 7.4, 8.4)):      # ribbed hoses from the cone down between the arms
            k.tube(P3(math.cos(math.radians(w)) * r1, s * math.sin(math.radians(w)) * r1, 8.9), P3(math.cos(math.radians(w)) * r1, s * math.sin(math.radians(w)) * r1, 10.15), .66, "gun", n=10, cap0=False, r2=.56, wh=.05); e = V((math.cos(math.radians(w)), s * math.sin(math.radians(w)), 0)); q0 = lambda r, z_: e * r + V((0, 0, z_)); pipe(k, [q0(3.2, z), q0(5.6, z + .35), q0(r1, 12.4), q0(r1, zz)], .42, "rubber", n=10, bend=1.0, seg=3, rings=tuple((i, x) for i in range(3) for x in (.2, .5, .8)), ring="gun", cap=(False, False))
    k.group("schmelze"); schmelze(k, (0, 0, 14.5), lambda a: 2.24, n=(4, 7))
    # ---- the gate (built round the doorway's own middle)
    k.group("tor", mirror=True); k.g["proben"] = 15; G = Frame((XF, 0, 0), (0, 1, 0), UP, (1, 0, 0)); W2, Z = 4.70, 5.40; O = 12.39
    for s in (1, -1):
        k.fine = .15; face(k, [(11.25, s * HALF, 0), (11.25, s * (HALF + 3.5), 0), (11.25, s * (HALF + 3.5), 4.8), (11.25, s * HALF, 4.8)], (1, 0, 0), "hole"); k.fine = .7
        for x0, x1 in ((XF, 12.24), (11.55, 10.45)): face(k, [(x0, s * HALF, 0), (x1, s * HALF, 0), (x1, s * HALF, TOP - C), (x0, s * HALF, TOP - C)], (0, -s, 0), "gun")
        k.fine = .5; face(k, [(XF, s * HALF, TOP - C), (10.45, s * HALF, TOP - C), (10.45, s * (HALF - C), TOP), (XF, s * (HALF - C), TOP)], (0, -s, -1), "gun"); k.fine = 1.
        q = [(s * a, b) for a, b in ((HALF, 0), (W2, 0), (W2, Z), (HALF, Z))]; k.plate(G, q, .10, "stripe", h0=-.3, wh=.07); I = Frame((13.3, s * HALF, 0), (1, 0, 0), UP, (0, -s, 0)); k.rect(I, -.5, .6, .6, 3.6, .10, "red", cut=.14, wh=.03); k.rect(I, -.09, .09, 1.3, 2.9, .14, "gun", h0=.05, wh=.02, low=False)
        face(k, [(XF, s * W2, 0), (O - .8, s * W2, 0), (O - .8, s * W2, Z), (XF, s * W2, Z)], (0, s, 0), "gun"); M_ = Frame((0, s * W2, 0), (1, 0, 0), UP, (0, s, 0)); k.rect(M_, O + .1, XF - .1, .7, Z - .2, .12, "stripe", wh=.05)
        flaeche(k, [(6.3, 0, 10.72), (O, s * W2, 5.36), (O, s * W2, 0)], (0, s, .1)); flaeche(k, [(O, s * W2, 0), (13.9, s * 6.86, 0), (O, s * W2, 5.36)], (1, 0, .2)); flaeche(k, [(13.9, s * 6.86, 0), (12.56, s * 9.35, 5.26), (O, s * W2, 5.36)], (1, 0, .2)); flaeche(k, [(6.3, 0, 10.72), (O, s * W2, 5.36), (12.56, s * 9.35, 5.26)], (.5, 0, 1))
    for s in (1, -1): face(k, [(5.5, 0, 10.74), (6.4, 0, 10.72), (12.56, s * 9.35, 5.28)], (0, 0, 1), "red")      # the sliver between the gate's roof and the arm
    k.plate(G, [(-HALF, TOP), (HALF, TOP), (HALF, Z), (-HALF, Z)], .10, "stripe", h0=-.3, wh=.07); k.fine = .5; face(k, [(XF, -HALF + C, TOP), (XF, HALF - C, TOP), (10.45, HALF - C, TOP), (10.45, -HALF + C, TOP)], (0, 0, -1), "gun"); k.fine = .2; face(k, [(10.45, -HALF, 0), (10.45, HALF, 0), (10.45, HALF, TOP), (10.45, -HALF, TOP)], (1, 0, 0), "hole"); k.fine = 1.
    face(k, [(O - .5, -W2, Z), (XF, -W2, Z), (XF, W2, Z), (O - .5, W2, Z)], UP, "gun"); D = ebene(0, 0, Z); k.rect(D, O + .15, XF - .12, -W2 + .12, W2 - .12, .10, "stripe", h0=-.03, wh=.05)
    F, q = flaeche(k, [(O, -W2, 5.36), (O, W2, 5.36), (6.3, 0, 10.72)], (1, 0, 1)); F = F if F.v.z > 0 else Frame(F.o, F.u, -F.v, F.n); k.rect(F, W2 - 1.25, W2 + 1.25, 1.0, 3.6, .26, "gun", h0=.0, cut=.35, wh=.06); U = Frame(F(W2, 0, .26), F.u, F.v, F.n)
    for s in (1, -1): pipe(k, [U(s * .5, 1.45, -.1), U(s * .5, 1.45, .75), U(s * .5, 3.15, .75), U(s * .5, 3.15, -.1)], .34, "rubber", n=10, bend=.55, rings=((1, .2), (1, .5), (1, .8)), ring="steel", cap=(False, False))
    # ---- a hood, x outwards
    k.group("haube", mirror=True); A_, M, N = P3(5.26, 0, 8.28), P3(16.07, 0, 4.75), P3(17.34, 0, 0)
    for s in (1, -1):
        p = lambda x, y, z: P3(x, s * y, z); E_, F_, H_ = p(10.71, 8.36, 1.70), p(14.76, 4.28, 3.99), p(15.82, 5.2, 0); flaeche(k, [A_, M, F_], (.3, s * .2, 1), "extra"); flaeche(k, [A_, F_, E_], (.1, s * .6, .8), "extra", bolts=0); flaeche(k, [E_, F_, H_], (.6, s * .7, .3), "extra", bolts=0)
        F, q = flaeche(k, [N, H_, F_, M], (1, s * .3, .3), "extra"); m = q[1][0] / 2; o = 1 if F.v.z > 0 else -1
        for i in range(3): k.rect(F, m - 1.2, m + 1.2, *sorted((o * (1.3 + .55 * i), o * (1.62 + .55 * i))), .20, "hole", h0=.05, cut=.1, wh=.02, low=False)
        edge_beam(k, A_, F_, .15, "gun", out=(.2, s * .3, 1), cap0=False, cap1=False); edge_beam(k, F_, H_, .15, "gun", out=(1, s, .2), cap0=False, cap1=False); plinth(k, N, H_, (1, s * .3, 0), h=.5, t=.2)


haupt("smelter-3-core-hand", "bau-smelter-3/mitte", build, boden=("tor", "haube"), dreh={"schmelze": (np.eye(3), (MX, .05, 0)), "kegel": (np.eye(3), (MX, .05, 0)), "tor": (np.eye(3), (MX, -.17, 0))}, kopien={"haube0": ("haube", *um(90)), "haube1": ("haube", *um(180, .75)), "haube2": ("haube", *um(270))})
