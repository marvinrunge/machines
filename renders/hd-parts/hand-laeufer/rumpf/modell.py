"""The walker's torso (node head) by hand: an egg of two great curved shells, between them the upright crest, below it the dark rim and the ribbed waist, behind it a sunk spine. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-laeufer")
from lteile import *
from gelenke import VORN
S = RUMPF; vz = S.vz; VU, VO = vz(2.12), .972
band = lambda v: np.interp(v, [vz(2.1), vz(3.0), vz(4.6), vz(5.6), 1], [.66, .62, .50, .34, .10])      # half the crest's width in front
hint = lambda v: np.interp(v, [vz(2.1), vz(3), vz(5), 1], [.50, .44, .34, .12])      # and of the channel behind
vv = np.linspace(0, 1, 400); zz = S.raw(vv, 40)[..., 2]


def koerper(k):
    kern(k, S, np.arange(16) * 22.5, [0, vz(1.91), vz(2.15), vz(2.6), vz(3.4), vz(4.4), vz(5.2), vz(5.9), .985], .10)
    schale(k, S, vz(1.93), vz(2.08), 0, 360, .05, "gun", us=16, vs=(0, 1), low=False, n=4)      # the lower rim, a dark hoop


def schalen(k):
    gap = .022; g = [.50]
    for s in (1, -1):
        f = lambda v: s * S.th(v, band(v) + gap); b = lambda v: s * (180 - S.th(v, hint(v) + gap))
        P = schale(k, S, VU, VO, f, b, .12, us=[0, .08, .18, .29, .39, .50, .61, .73, .84, .93, 1], vs=(0, .04, .10, .22, .37, .52, .67, .80, .91, 1), h0=-.10, wh=.035, lift=lambda U, W: groove(U, g, .008, .07) * np.clip(np.minimum(W - .02, .98 - W) / .01, 0, 1), n=8)
        def F(u, w, l=.115): p, n = (np.array(q, float) for q in P(np.array(float(u)), np.array(float(w)))); up = np.array([0, 0, 1.]) - n * n[2]; up /= np.linalg.norm(up); return VF((p + n * l, np.cross(up, n), up, n))
        for u in (.045, .465, .535, .955):
            for w in (.05, .34, .66, .93): k.bolts(F(u, w), [(0, 0)], r=.040, h=.035)
        # the slanted dark opening low on the breast, deeper towards the side
        def Q(U, W): z = 2.34 + .30 * U + (.10 + .17 * U) * W; return S.at(np.interp(z, zz, vv), s * (31 + 27 * U))
        L = np.linspace(0, 1, 17), np.linspace(0, 1, 5); sheet(k, lambda U, W: Q(-.09 + 1.18 * U, -.30 + 1.6 * W), [0, .5, 1], [0, 1], .155, "gun", h0=.05, fine=L, wh=.02); sheet(k, Q, [0, 1], [0, 1], .165, "hole", h0=.08, low=False, fine=L, wh=.004)
        for i in range(3): sheet(k, lambda U, W: Q(.16 + i * .28 + .05 * U + .05 * W, W), [0, 1], [0, 1], .185, "gun", h0=.08, low=False, fine=(L[1], L[1]), wh=.008)


def kamm(k):
    """the crest: a raised band with a keel, from the breast over the top far down the back"""
    schale(k, S, vz(3.40), .985, lambda v: -S.th(v, band(v)), lambda v: S.th(v, band(v)), .20, us=[0, .5, 1], vs=(0, .2, .4, .58, .74, .87, 1), h0=-.08, wh=.03, extra=lambda U, W: (.06 + .22 * np.clip(W / .5, 0, 1)) * (1 - np.abs(2 * U - 1)), n=8)
    schale(k, S, vz(4.55), .985, lambda v: 180 - S.th(v, hint(v)), lambda v: 180 + S.th(v, hint(v)), .20, us=[0, .5, 1], vs=(0, .3, .56, .8, 1), h0=-.08, wh=.03, extra=lambda U, W: .26 * (1 - np.abs(2 * U - 1)), n=8)
    g = lambda q, z: [V((-.55 + math.cos(2 * math.pi * i / 10) * q * 1.1, math.sin(2 * math.pi * i / 10) * q, z)) for i in range(10)]; k.loft([g(.20, 6.32), g(.20, 6.58), g(.08, 6.74)], "red", cap0=False, wh=.03)
    # low between the shells: a plain plate; the Knight 4's finished eye box sits on it (setzen.py)
    schale(k, S, VU, vz(3.36), lambda v: -S.th(v, band(v)), lambda v: S.th(v, band(v)), .12, us=4, vs=(0, .33, .67, 1), h0=-.10, wh=.035)
    for s in (1, -1):
        for q in (3.24,): k.bolts(VF(rahmen(S, vz(q), s * float(S.th(vz(q), band(vz(q)) - .09)), .12)), [(0, 0)], r=.040, h=.035)


def ruecken(k):
    """the sunk spine: ribs between the shells, a louvre at its foot"""
    a, b = vz(2.85), vz(4.50); m = 8
    for i in range(m): schale(k, S, a + (b - a) * (i + .10) / m, a + (b - a) * (i + .82) / m, 167, 193, .06, "steel", us=2, vs=(0, 1), low=False, n=4, wh=.03)
    schale(k, S, a, b, 167, 193, .05, "gun", us=2, vs=(0, .5, 1), high=False)
    vent(k, VF(rahmen(S, vz(2.46), 180., 0.)), -.34, .34, -.20, .20, 4, h=.07, w=.07)


def schultern(k):
    """the hull's socket: a red collar grown out of the shell, in it the small dark joint"""
    for s in (1, -1):
        g = lambda r, y, n=32: [V((-.94 + math.cos(2 * math.pi * i / n) * r, s * y, 4.47 + math.sin(2 * math.pi * i / n) * r)) for i in range(n)]
        k.loft([g(.80, 1.1, 12), g(.74, 1.96, 12), g(.62, 2.02, 12)], "red", cap0=False, high=False); k.loft([g(.80, 1.1), g(.75, 1.90), g(.70, 2.01), g(.62, 2.02), g(.54, 2.00), g(.52, 1.84)], "red", cap0=False, low=False, wh=.02)
        k.loft([g(.46, 1.8, 12), g(.42, 2.16, 12)], "gun", cap0=False, high=False); k.loft([g(.46, 1.8), g(.46, 2.08), g(.40, 2.16)], "gun", cap0=False, low=False, wh=.018)
        k.bolts(B.Frame((-.94, s * 2.01, 4.47), (1, 0, 0), (0, 0, 1), (0, s, 0)), [(math.cos(i * math.pi / 4 + .39) * .65, math.sin(i * math.pi / 4 + .39) * .65) for i in range(8)], r=.030, h=.03)


def taille(k):
    """the narrow ribbed waist: out of the pelvis's opening it leans forward to the middle of the torso's underside"""
    z0, z1, m = .90, 1.88, 4; mx = lambda z: -.10 - VORN + (VORN - .08) * min(1, max(0, (z - z0) / (z1 - z0))); g = lambda r, z, n=32: [V((mx(z) + math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, z)) for i in range(n)]; p = (z1 - z0) / m; L = [g(.62, z0 - .1, 12)]
    for i in range(m): z = z0 + p * i; L += [g(.74, z, 12), g(.86, z + p * .5, 12)]; k.loft([g(.70, z + .02), g(.84, z + .05), g(.86, z + p * .5), g(.84, z + p - .05), g(.70, z + p - .02)], "steel", low=False, wh=.02)
    k.loft(L + [g(.80, z1 + .05, 12)], "steel", cap1=False, high=False); k.loft([g(.72, z0 - .1), g(.72, z0), g(.72, z1), g(.72, z1 + .1)], "black", low=False, wh=.01)


def stuetze(k):
    """the launcher's plain dark bracket on the left shoulder: out of the shell under the box, a flat seat on it; the Multi Launcher 5's lowest band stands at 5.42 (setzen.py), the seat reaches .08 into it"""
    k.group("stuetze"); k.mid = V((-.1, -1.4, 5.0)); b = lambda x0, x1, z0, z1, y: [V((x, y, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    k.loft([b(-.75, .42, 4.45, 5.05, -1.10), b(-.62, .52, 4.85, 5.22, -1.60), b(-.50, .54, 5.06, 5.28, -2.16)], "gun", cap0=False, wh=.03)
    g = lambda q, z: [V((.02 + a * .42 * q, -1.88 + c * .40 * q, z)) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; k.loft([g(1, 5.18), g(1, 5.50)], "gun", cap0=False, cap1=False, wh=.025)


def build(k): k.group("trunk", mirror=True); k.mid = V((-.3, 0, 3.2)); koerper(k); schalen(k); kamm(k); ruecken(k); schultern(k); taille(k); stuetze(k)


main("walker-proto-body-hand", "hand-laeufer/rumpf", build, edge=.045, ao=.42, ext=.20, dist=.40)
