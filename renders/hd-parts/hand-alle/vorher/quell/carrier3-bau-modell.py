"""Resource Carrier 3, the six-legged crab, modelled by hand with baukasten.py: head shell with ribbed dome and warning belt, blade holder and
scanner arm, hip block with six sockets, one thigh and one shin (each used six times). One texture for all.
blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys, math; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, numpy as np
NAME = "resource-carrier-3-hull"; OUT = "C:/Projekte/machines/renders/hd-parts/carrier3/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
Z = [-.67, -.55, -.13, .18, .30, 1.21, 1.38]; a_ = [1.67, 1.79, 1.98, 1.98, 1.89, .95, .30]; b_ = [.60, .74, .68, .68, .76, .39, .12]
def oc(z, d=0.): a, b = np.interp(z, Z, a_) + d, np.interp(z, Z, b_) + d * .414; return a, b
def ring(z, d=0.): a, b = oc(z, d); return [(a, -b, z), (a, b, z), (b, a, z), (-b, a, z), (-a, b, z), (-a, -b, z), (-b, -a, z), (b, -a, z)]
def top(x, y):
    lo, hi = .30, 1.38
    for _ in range(30):
        m = (lo + hi) / 2; a, b = oc(m); lo, hi = (m, hi) if abs(x) <= a and abs(y) <= a and abs(x) + abs(y) <= a + b else (lo, m)
    return lo
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((0, 2.0, .8), .3491)
    # ------------------------------------------------ head
    k.group("head", mirror=True); H0 = dict(cap0=False, cap1=False)
    k.loft([ring(-.67, -.06), ring(-.55, -.05), ring(.30, -.05), ring(1.21, -.05), ring(1.36, -.05)], "black", wh=.012)
    k.loft([ring(-.665, -.09), ring(-.665, -.01), ring(-.55, 0), ring(-.17, 0), ring(-.17, -.07)], "red", wh=.02, **H0)
    k.loft([ring(-.13, -.07), ring(-.13, .012), ring(.18, .012), ring(.18, -.07)], "stripe", wh=.014, **H0)
    k.loft([ring(.22, -.07), ring(.22, 0), ring(.30, 0), ring(.84, 0), ring(.88, -.09)], "red", wh=.02, **H0)
    Fv = B.Frame((1.885, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(Fv, -.66, .66, -.13, .19, .125, "red", h0=-.05, cut=.05, taper=.02, wh=.016)     # over the eye box
    a0, a1 = oc(.30)[0], oc(1.21)[0]; sl = (a1 - a0) / .91
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):                                                 # plates on the four main facets of the dome
        o = [0, 0, 0]; o[ax] = s * (a0 - .30 * sl); v = [0, 0, 1]; v[ax] = s * sl; u = [0, 0, 0]; u[1 - ax] = 1; n = [0, 0, .3]; n[ax] = s; F = B.Frame(o, u, v, n)
        k.plate(F, [(-.60, .37), (.60, .37), (.44, .76), (-.44, .76)], .042, "red", h0=-.02, taper=.025, wh=.018)
        k.bolts(F, [(-.50, .43), (.50, .43), (.37, .70), (-.37, .70)], r=.028, h=.056)
        if ax == 0: k.rect(F, -.20, .20, .52, .61, .062, "lamp" if s < 0 else "gun", h0=0, cut=.03, wh=.012, low=False)
    for sx in (1, -1):                                                                               # vents on the lower diagonals
        for sy in (1, -1):
            p, q = np.array(ring(-.50)[1][:2]), np.array(ring(-.50)[2][:2]); m0 = (p + q) / 2 * [sx, sy]; p, q = np.array(ring(-.20)[1][:2]), np.array(ring(-.20)[2][:2]); m1 = (p + q) / 2 * [sx, sy]
            d = (m1 - m0) / .30; o = m0 + d * .5; u = np.array([-sy, sx]) * .7071; F = B.Frame((*o, 0), (*u, 0), (*d, 1), (sx, sy, 0))
            k.rect(F, -.42, .42, -.50, -.22, .016, "hole", h0=-.02, cut=.04, wh=.006, low=False)
            for z in (-.475, -.385, -.295): k.rect(F, -.40, .40, z, z + .052, .045, "gun", h0=0, taper=.01, wh=.012)
    for i in range(6):                                                                               # the golden ribs
        x = -.98 + .392 * i; ys = [y for y in np.linspace(-1.6, 1.6, 65) if top(x, y) > .90]; Y = ys[-1]; st = [-Y, -Y * .80, -Y * .40, 0, Y * .40, Y * .80, Y]; R = []
        for j, y in enumerate(st):
            h = .015 if j in (0, 6) else .085; zl, zr = top(x - .10, y), top(x + .10, y); R.append([(x - .125, y, zl - .05), (x + .125, y, zr - .05), (x + .085, y, zr + h), (x - .085, y, zl + h)])
        k.loft(R, "yellow", wh=.030, hide=[j * 4 for j in range(6)])
    # ------------------------------------------------ holder with blade, scanner arm
    k.group("arme")
    for s in (1, -1):
        k.loft([[(-.30, s * 1.74, -.38), (.30, s * 1.74, -.38), (.30, s * 1.74, .20), (-.30, s * 1.74, .20)], [(-.27, s * 2.04, -.32), (.27, s * 2.04, -.32), (.27, s * 2.04, .14), (-.27, s * 2.04, .14)], [(-.15, s * 2.16, -.24), (.15, s * 2.16, -.24), (.15, s * 2.16, .04), (-.15, s * 2.16, .04)]], "red", cap0=False, wl=.03, wh=.03)
        k.tube((0, s * 2.08, -.11), (0, s * 2.44, -.11), .20, "gun", n=10, mid=[(.12, .235), (.80, .235)], cap0=False, wh=.02)
        k.tube((-.25, s * 2.27, -.11), (.25, s * 2.27, -.11), .10, "steel", n=8, wh=.012)
    k.loft([[(-.055, 2.36, -.02), (.055, 2.36, -.02), (.055, 2.36, -.22), (-.055, 2.36, -.22)], [(-.045, 2.62, .01), (.045, 2.62, .01), (.020, 2.72, -.24), (-.020, 2.72, -.24)], [(-.035, 2.86, .01), (.035, 2.86, .01), (.006, 2.86, -.36), (-.006, 2.86, -.36)], [(-.012, 3.58, .01), (.012, 3.58, .01), (.004, 3.56, -.02), (-.004, 3.56, -.02)]], "steel", cap0=False, wh=.004)
    k.box((-.075, 2.44, -.20), (.075, 2.60, .035), "red", wh=.02)
    k.tube((0, -2.27, .02), (0, -2.36, .40), .10, "gun", n=8, mid=[(.35, .10), (.40, .125), (.60, .125), (.65, .10)], cap0=False, cap1=False, wh=.01)
    c, s_ = math.cos(math.radians(15)), math.sin(math.radians(15)); F = B.Frame((-.01, -2.42, .32), (1, 0, 0), (0, c, s_), (0, 0, 1))
    k.loft([[F(-.35, -.24), F(.35, -.24), F(.35, .24), F(-.35, .24)], [F(-.35, -.24, .27), F(.35, -.24, .27), F(.35, .24, .27), F(-.35, .24, .27)], [F(-.27, -.16, .345), F(.27, -.16, .345), F(.27, .16, .345), F(-.27, .16, .345)]], "gun", wl=.0, wh=.025)
    G = B.Frame(F(.35, 0, .135), (0, c, s_), F.n, (1, 0, 0)); k.rect(G, -.19, .19, -.10, .10, .03, "black", h0=-.01, cut=.03, wh=.01); k.rect(G, -.15, .15, -.065, .065, .036, "lamp", h0=0, low=False, wh=.006)
    G = B.Frame(F(-.35, 0, .135), (0, c, s_), F.n, (-1, 0, 0))
    for z in (-.08, -.02, .04): k.rect(G, -.17, .17, z, z + .035, .022, "steel", h0=0, low=False, wh=.006)
    # ------------------------------------------------ hip
    k.group("hip", mirror=True); reg = lambda z, a, q=.5: [(a, -a * q, z), (a, a * q, z), (a * q, a, z), (-a * q, a, z), (-a, a * q, z), (-a, -a * q, z), (-a * q, -a, z), (a * q, -a, z)]
    k.loft([reg(-1.18, .80), reg(-1.04, 1.02), reg(-.58, 1.02)], "black", cap1=False, wl=.0, wh=.03); k.loft([reg(-1.335, .16), reg(-1.16, .62)], "red", cap1=False, wh=.02)
    k.loft([reg(-.62, .90), reg(-.62, 1.06), reg(-.14, 1.30), reg(-.03, 1.26)], "red", cap0=False, wh=.03)
    for i, z in enumerate((-.05, .06, .17)): k.loft([reg(z, .95 - .06 * i), reg(z + .035, 1.02 - .06 * i), reg(z + .07, 1.02 - .06 * i), reg(z + .11, .95 - .06 * i)], "gun", cap0=False, cap1=False, wh=.015)
    for x, y in ((1.02, 1.02), (.01, 1.44), (-1.01, 1.02)):
        for s in (1, -1):
            r = math.hypot(x, y); u = (x / r, s * y / r); k.tube((u[0] * .62, u[1] * .62, -.93), (x - u[0] * .04, s * y - u[1] * .04, -.968), .33, "gun", n=8, r2=.25, turn=.5, mid=[(.55, .33), (.62, .29)], cap0=False, wh=.02)
    # ------------------------------------------------ thigh: x along the leg, z up
    sec = lambda x, yt, yb, zt, zb: [(x, -yt, zt), (x, yt, zt), (x, yb, zb), (x, -yb, zb)]
    k.group("thigh", mirror=True)
    k.loft([sec(-.10, .20, .15, .16, -.20), sec(.22, .40, .20, .46, -.26), sec(1.42, .38, .20, .46, -.20), sec(1.62, .28, .18, .30, -.12)], "black", wh=.03)
    k.tube((0, -.30, 0), (0, .30, 0), .245, "gun", n=12, mid=[(.10, .245)], wh=.02)
    F = B.Frame((0, 0, .46), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.plate(F, [(.12, -.50), (1.68, -.55), (1.82, -.36), (1.82, .36), (1.68, .55), (.12, .50)], .10, "black", h0=-.03, taper=.02, wh=.02)
    for i in range(5): x = .20 + .205 * i; k.plate(F, [(x, -.47), (x + .13, -.47), (x + .13, .47), (x, .47)], .185, "yellow", h0=.08, taper=.025, wh=.022)
    k.plate(F, [(1.24, -.50), (1.64, -.50), (1.76, -.33), (1.76, .33), (1.64, .50), (1.24, .50)], .175, "red", h0=.08, taper=.04, wh=.025); k.bolts(F, [(1.36, -.36), (1.36, .36)], r=.04, h=.195)
    for s in (1, -1):
        G = B.Frame((0, s * .295, .10), (1, 0, 0), (0, s * .27, 1), (0, s, -.2)); k.plate(G, [(.42, -.22), (1.30, -.20), (1.36, .22), (.36, .24)], .035, "red", h0=-.02, taper=.03, wh=.018)
        k.tube((1.759, s * .34, 0), (1.759, s * .47, 0), .27, "gun", n=12, r2=.23, mid=[(.6, .27)], cap0=False, wh=.02); k.loft([sec(1.36, .0, .0, 0, 0)[:0] or [(1.40, s * .34, -.18), (1.40, s * .44, -.18), (1.40, s * .44, .42), (1.40, s * .34, .42)], [(1.74, s * .34, -.24), (1.74, s * .44, -.24), (1.74, s * .44, .25), (1.74, s * .34, .25)]], "gun", cap0=False, cap1=False, wh=.02)
    # ------------------------------------------------ shin: x to the tip, +z outside
    k.group("shin", mirror=True)
    k.tube((0, -.33, 0), (0, .33, 0), .30, "steel", n=14, mid=[(.06, .31), (.94, .31)], wh=.02)
    k.loft([sec(.10, .24, .20, .24, -.24), sec(.36, .43, .20, .47, -.31), sec(1.34, .19, .10, .16, -.22)], "black", cap0=False, cap1=False, wh=.03)
    k.loft([sec(1.24, .235, .13, .205, -.245), sec(1.38, .20, .11, .165, -.235), sec(2.05, .012, .008, -.075, -.10)], "steel", wh=.012)
    F = B.Frame((.36, 0, .47), (.98, 0, -.31), (0, 1, 0), (0, 0, 1))
    for i in range(4):
        t = .02 + .205 * i; w = lambda t: .41 - .235 * t; k.plate(F, [(t, -w(t)), (t + .14, -w(t + .14)), (t + .14, w(t + .14)), (t, w(t))], .085, "yellow", h0=-.02, taper=.022, wh=.022)
    for s in (1, -1):
        p0, p1, p2 = np.array([.36, s * .43, .47]), np.array([1.34, s * .19, .16]), np.array([.36, s * .20, -.31]); G = B.Frame(p2, (1.34 - .36, s * (.10 - .20), -.22 + .31), p0 - p2, (0, s, -.3))
        k.plate(G, [(.06, .16), (.74, .16), (.78, .78), (.06, .84)], .035, "red", h0=-.02, taper=.04, wh=.018)
    k.run(int(A[0]), ext=.065, dist=.12, ao=.35, edge=.026)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("head", [(0, 0, .74)]), ("arme", [(0, 0, .74)]), ("hip", [(0, 0, 0)]), ("thigh", [(3.2, 0, .3)]), ("shin", [(3.2, 1.6, .3)])], OUT + "sicht.png", [(35, 25), (145, 20), (0, 0), (90, 0)])
