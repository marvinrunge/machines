"""Mine 5, behind and on top: the plates round the ten great fans, one housing (laid ten times), one rotor (the ten nodes fan01 .. fan10), the underside of the leaning head."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-mine-5"); from mass import *
FAN = luefter(); ORT = {n: P3(t[10], .78 - t[9], t[11]) for n, t in FAN.items()}; HINTEN, OBEN = [["fan10", "fan02"], ["fan03", "fan04"], ["fan05", "fan06"]], [["fan09", "fan08"], ["fan01", "fan07"]]
L = 2.86      # half a housing with its joint


def rahmen(k, F, H, hb, reihen, bis, mitte="gun"):
    """plates on the face F (height H, half width hb(v)) round pairs of housings; reihen: [(their middle v, their middle b)]; deep dark behind"""
    g0, g1 = reihen[0][0] - L - .1, reihen[-1][0] + L + .1; d0 = g0 - 1.7; k.fine = .12; face(k, [F(b, v, -1.75) for b, v in ((-hb(g0) + .3, d0), (hb(g0) - .3, d0), (hb(g1) - .3, g1), (-hb(g1) + .3, g1))], F.n, "hole")
    for v0, v1 in ((0, g0 + .2), (g1 - .2, H)): face(k, [F(b, v) for b, v in ((-hb(v0), v0), (hb(v0), v0), (hb(v1), v1), (-hb(v1), v1))], F.n)      # dark behind the joints below and above
    k.fine = 1.
    for i, (v, b) in enumerate(reihen):
        u, o = v - L, v + L; armour(k, F, [(-b + L, u), (b - L, u), (b - L, o), (-b + L, o)], h=.13, mat=mitte, gap=.05)
        for s in (1, -1): armour(k, F, [(s * (b + L), u), (s * hb(u), u), (s * hb(o), o), (s * (b + L), o)], h=.17, bolts=.09, bolt_in=.40)
        n = reihen[i + 1][0] - L if i + 1 < len(reihen) else None
        if n and n - o > 1.2: armour(k, F, [(-hb(o), o), (-3.4, o), (-3.4, n), (-hb(n), n)], h=.17, bolts=.09); armour(k, F, [(hb(o), o), (3.4, o), (3.4, n), (hb(n), n)], h=.17, bolts=.09); armour(k, F, [(-3.4, o), (3.4, o), (3.4, n), (-3.4, n)], h=.17, bolts=.09)
        elif n: k.plate(F, [(-hb(o), o + .03), (hb(o), o + .03), (hb(n), n - .03), (-hb(n), n - .03)], .20, "gun", h0=-.2, wh=.04)
    a, b = bis; u, o = reihen[0][0] - L, reihen[-1][0] + L
    for v0, v1, c in ((a, u, 3.6), (o, b, 4.4)):
        for x0, x1 in ((-99, -c), (-c, c), (c, 99)): q = [(max(-hb(v0), x0), v0), (min(hb(v0), x1), v0), (min(hb(v1), x1), v1), (max(-hb(v1), x0), v1)]; armour(k, F, q, h=.17, bolts=.09 if v1 - v0 > 1.4 else 0, bolt_in=.38)


def build(k):
    k.group("kopf", mirror=True); k.g["proben"] = 15
    # ---- behind
    R = Frame((-12.70, 0, Z0), (0, 1, 0), V((.2586, 0, 1)).normalized(), (-1, 0, 0)); H = (25.82 - Z0) * 1.0329; hb = lambda v: bc(Z0 + v / 1.0329) - .1; at = lambda F, l: [((ORT[a] - F.o).dot(F.v), (abs(ORT[a].y) + abs(ORT[b].y)) / 2) for a, b in l]; rh = at(R, HINTEN); rahmen(k, R, H, hb, rh, (.12, H - .1))
    for s in (1, -1): bundle(k, R, s * .72, .6, H - .8, r=.20, n=2, pitch=.62, h=.34, rings=5, sides=6)
    # ---- on top
    T = Frame((RP.x, 0, RP.z), (0, 1, 0), V((SP.x - RP.x, 0, SP.z - RP.z)).normalized(), UP); HT = V((SP.x - RP.x, 0, SP.z - RP.z)).length; ht = lambda v: 8.965 + 1.52 * v / HT - .1; ro = at(T, OBEN); rahmen(k, T, HT, ht, ro, (.12, HT - .12), "red")
    edge_beam(k, (RP.x, -8.9, RP.z), (RP.x, 8.9, RP.z), .24, "gun", out=(.6, 0, 1), cap0=False, cap1=False, wh=.06); edge_beam(k, (SP.x, -10.4, SP.z - .05), (SP.x, 10.4, SP.z - .05), .28, "gun", out=(-.4, 0, 1), cap0=False, cap1=False, wh=.06)
    for i in (-1, 0, 1): k.rect(T, i * .75 - .2, i * .75 + .2, ro[1][0] + L + .7, HT - .9, .20, "hole", h0=.05, cut=.15, wh=.02, low=False)
    for s in (1, -1): a, b = sorted((s * 6.2, s * 7.6)); lamp_strip(k, T, a, b, HT - 2.0, HT - 1.6, h=.27)
    # ---- the underside
    U = Frame((NP.x, 0, NP.z), (0, 1, 0), V((SP.x - NP.x, 0, SP.z - NP.z)).normalized(), (-1, 0, -.4)); HU = V((SP.x - NP.x, 0, SP.z - NP.z)).length; hu = lambda v: 9.56 + .82 * v / HU; k.fine = .5
    face(k, [U(b, v) for b, v in ((-hu(0), 0), (hu(0), 0), (hu(HU), HU), (-hu(HU), HU))], U.n); vs = (.1, 1.3, 6.7, 8.2, 13.7, HU - .1); q = [(-hu(0), 0), (hu(0), 0), (hu(HU), HU), (-hu(HU), HU)]; courses(k, U, q, [[-3.3, 3.3], [-8.4, 8.4], [-3.3, 3.3], [-8.6, 8.6], [-3.3, 3.3]], vs, h=.15, bolts=0, mat=["red", "gun", "red", "gun", "red"])
    for s in (1, -1):
        for a, b in ((1.7, 6.3), (8.6, 13.3)): x0, x1 = sorted((s * 1.1, s * 7.9)); vents(k, U, x0, x1, a, b, n=8, h=.27, low=False, on=.13)
    k.fine = 1.; edge_beam(k, (NP.x - .02, -9.6, NP.z), (NP.x - .02, 9.6, NP.z), .24, "gun", out=(-1, 0, 0), cap0=False, cap1=False)
    # ---- one housing, in the space of a fan's node: x runs into the building, its face at -1.06
    k.group("gitter"); n = 16; k.stripe = ((0, 1, 1), 1.); W_ = [math.tau * i / n for i in range(n)]
    def eck(h, x): return [P3(x, h * math.cos(a) / max(abs(math.cos(a)), abs(math.sin(a))), h * math.sin(a) / max(abs(math.cos(a)), abs(math.sin(a)))) for a in W_]
    C = lambda r, x: [P3(x, r * math.cos(a), r * math.sin(a)) for a in W_]
    reifen(k, [eck(2.82, -.88), eck(2.82, -1.06), C(2.58, -1.06), C(2.58, -.88)], "red", hide=(0, 2, 3), wh=.02)
    reifen(k, [C(2.66, -1.03), C(2.36, -1.22), C(2.30, .55), C(2.52, .55)], "gun", hide=(2, 3), wh=.03); k.loft([C(2.32, .56), C(2.32, .50)], "hole", cap0=False, wh=.01, hide=range(n))
    for a in (45, 135): c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); k.loft([[P3(x, c * r - s_ * q, s_ * r + c * q) for x, q in ((-.92, -.17), (-1.14, -.17), (-1.14, .17), (-.92, .17))] for r in (-2.4, 2.4)], "red", cap0=False, cap1=False, hide=(3,), wh=.03)
    k.tube((-.9, 0, 0), (-1.23, 0, 0), .42, "gun", n=12, cap0=False, wh=.04, low=False); F = Frame((-1.06, 0, 0), (0, 1, 0), UP, (-1, 0, 0))
    for a in (-2.45, 2.45):
        for b in (-2.45, 2.45): bolt(k, F, a, b, .10, 0)
    # ---- the rotor: seven pitched blades with a yellow tip on every one
    k.group("fan"); k.tube((-.55, 0, 0), (.35, 0, 0), .56, "steel", n=8, cap1=False, wh=.05)
    for i in range(6):
        a = math.tau * i / 6; e, t = P3(0, math.cos(a), math.sin(a)), P3(0, -math.sin(a), math.cos(a)); X = V((1, 0, 0)); ring = lambda r, b, p, d: [e * r + t * (u * b) + X * (u * p + q * d) for u, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        k.loft([ring(.45, .24, .20, .05), ring(1.88, .50, .24, .035)], "steel", cap0=False, cap1=False, hide=(1, 3), wh=.02); k.loft([ring(1.88, .50, .24, .035), ring(2.20, .54, .24, .03)], "yellow", cap0=False, cap1=False, hide=(1, 3), wh=.02)


D = {"kopf": (M, SH)}; K = {}
for i, (n, t) in enumerate(sorted(FAN.items())): R_ = t[:9].reshape(3, 3).T; K[f"gitter{i}"] = ("gitter", R_, t[9:] + R_ @ np.array([.0 if n not in ("fan01", "fan07", "fan08", "fan09") else -.12, 0, 0]))
haupt("mine-5-head-hand", "bau-mine-5/kopf", build, dreh=D, kopien=K)
