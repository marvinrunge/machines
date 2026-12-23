"""The Grunt 2's flame thrower by hand, round its node: gun (long eight-sided barrel, four-sided funnel, pilot flame) and tank (six-sided tank at +y with its bracket and pipe). x forward. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
Z0 = .015


def sec(x, f=1.):
    """barrel section, taller than wide; sides: 0 upper right, 1 right, 2 lower right, 3 bottom, 4 lower left, 5 left, 6 upper left, 7 top"""
    P = [(.095, .30), (.22, .105), (.22, -.105), (.095, -.30)]; return [V((x, y * f, Z0 + z * f)) for y, z in P + [(-y, z) for y, z in reversed(P)]]


def dia(x, r): return [V((x, y * r, Z0 + z * r)) for y, z in ((1, 0), (0, 1), (-1, 0), (0, -1))]


def sweep(k, P, r, mat, n=8, **kw):
    """a stiff bent pipe through the points"""
    P = [V(p) for p in P]; R = []; up = V((0, 0, 1))
    for i, p in enumerate(P): d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = (up - d * up.dot(d)).normalized(); w = d.cross(u); R.append([p + (u * math.cos(2 * math.pi * j / n) + w * math.sin(2 * math.pi * j / n)) * r for j in range(n)])
    k.loft(R, mat, cap0=False, cap1=False, **kw)


def build(k):
    k.stripe = ((.25, .75, .60), .19); g = lambda p, q, f: V(p).lerp(V(q), f)
    k.group("gun", mirror=True); k.loft([sec(-.80, .72), sec(-.73), sec(1.20), sec(1.30, .70)], "black", wh=.016); w = lambda x0, x1, sd, h, mat, **kw: wrap(k, sec(x0), sec(x1), sd, h, mat, **{"inset": .008, "wh": .010, **kw})
    w(-.72, -.36, (6, 7, 0), .034, "gun"); w(-.72, -.36, (2, 3, 4), .034, "gun"); w(-.35, -.22, range(8), .046, "stripe", inset=.003); w(1.02, 1.19, range(8), .046, "stripe", inset=.003)
    w(-.205, 1.005, (6, 7, 0), .040, "steel"); w(-.205, 1.005, (2, 3, 4), .040, "steel")                                   # heat shield, open at the sides
    for s in (1, -1):
        F = B.Frame((0, s * .22, Z0), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.rect(F, -.71, -.37, -.09, .09, .030, "gun", low=False, wh=.008)
        for i in range(4): x = .285 + i * .180; k.rect(F, x, x + .135, -.062, .062, .008, "hole", cut=.03, low=False, wh=.002); k.rect(F, x + .150, x + .165, -.085, .085, .030, "steel", low=False, wh=.005)
        k.rect(F, -.19, 1.0, .078, .098, .034, "gun", low=False, wh=.005); k.rect(F, -.19, 1.0, -.098, -.078, .034, "gun", low=False, wh=.005)
        U = B.Frame((0, s * .1575, Z0 + .2025), (1, 0, 0), V((0, -s * .125, .195)).normalized(), (0, s * .84, .54))
        for i in range(6): x = .06 + i * .150; k.rect(U, x, x + .10, -.042, .042, .046, "hole", h0=.02, cut=.02, low=False, wh=.003)
        k.bolts(U, [(x, 0) for x in (-.14, .97)], r=.018, h=.056); k.bolts(F, [(-.65, 0), (-.43, 0)], r=.018, h=.044)
        k.loft([octo(-.215, .225, -.23, .17, s * .10, .07), octo(-.215, .225, -.23, .17, s * .275, .07)], "gun", cap0=False, wl=.012, wh=.014); F = B.Frame((.005, s * .275, -.03), (1, 0, 0), (0, 0, 1), (0, s, 0)); hoop(k, F, 0, 0, .095, .145, .024, "steel", n=20, wh=.006); disc(k, F, 0, 0, .10, .010, "black", n=20, low=False, wh=.003); disc(k, F, 0, 0, .045, .030, "steel", n=10, low=False, wh=.006)      # the seat of the arm
    T_ = B.Frame((-.54, 0, Z0 + .30), (1, 0, 0), (0, 1, 0), (0, 0, 1)); T.slats(k, B.Frame(T_.o, (0, 1, 0), (1, 0, 0), (0, 0, 1)), -.075, .075, -.14, .14, 5, h=.075, mat="steel")
    k.loft([ringx(.135, -.79, 0, Z0), ringx(.150, -.81, 0, Z0), ringx(.150, -.87, 0, Z0), ringx(.120, -.885, 0, Z0)], "steel", cap0=False, wh=.010); k.loft([ringx(.075, -.88, 0, Z0), ringx(.075, -.90, 0, Z0)], "gun", cap0=False, low=False, wh=.006)

    # funnel: four walls, hollow, burnt dark inside, embers in the throat
    k.loft([ringx(.165, 1.24, 0, Z0), ringx(.185, 1.27, 0, Z0), ringx(.185, 1.36, 0, Z0), ringx(.150, 1.39, 0, Z0)], "steel", cap0=False, wh=.010)
    k.loft([dia(1.34, .150), dia(1.42, .205), dia(2.03, .385), dia(2.12, .395), dia(2.12, .335), dia(2.02, .325), dia(1.45, .150)], "gun", cap0=False, cap1=False, wh=.010); k.loft([dia(1.985, .394), dia(1.995, .412), dia(2.128, .418), dia(2.135, .400), dia(2.135, .330), dia(2.08, .328)], "gun", cap0=False, cap1=False, wh=.008)
    k.loft([dia(1.44, .175), dia(1.455, .172)], "hole", cap0=False, wh=.002); k.loft([ringx(.085, 1.44, 0, Z0, 12), ringx(.080, 1.49, 0, Z0, 12), ringx(.030, 1.53, 0, Z0, 12)], "lamp", cap0=False, wh=.004)
    a, b = dia(1.42, .205), dia(2.03, .385)
    for i in range(4):
        q = [a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]]; c = sum(q, V()) / 4; n = (q[1] - q[0]).cross(q[3] - q[0]).normalized(); n = n if n.dot(c - V((c.x, 0, Z0))) > 0 else -n; P = lambda u, v: g(g(q[0], q[1], v), g(q[3], q[2], v), u)
        k.loft([[P(u, v) - n * .01 for u, v in ((.06, .10), (.90, .07), (.90, .93), (.06, .90))], [P(u, v) + n * .020 for u, v in ((.06, .10), (.90, .07), (.90, .93), (.06, .90))]], "black", cap0=False, low=False, wh=.008)
        for u in (.20, .42, .64): Q = [P(u, .24), P(u + .12, .24), P(u + .12, .76), P(u, .76)]; k.loft([[p - n * .01 for p in Q], [p + n * .024 for p in Q]], "hole", cap0=False, low=False, wh=.003)
    # pilot: a stiff pipe under the funnel, a cup and its little flame
    k.box((1.02, -.05, -.355), (1.17, .05, -.27), "gun", wh=.010); sweep(k, [(1.10, 0, -.335), (1.30, 0, -.335), (1.92, 0, -.445)], .034, "steel", wh=.004); F = B.Frame((1.98, 0, -.456), (0, 1, 0), (.17, 0, .985), (1, 0, -.17)); k.box((1.60, -.028, -.41), (1.66, .028, -.24), "gun", wh=.008)
    cup = lambda prof, mat, **kw: k.loft([[F(math.cos(2 * math.pi * i / 10) * r, math.sin(2 * math.pi * i / 10) * r + b, h) for i in range(10)] for h, r, b in prof], mat, **kw)
    cup([(-.10, .036, 0), (-.07, .058, 0), (.05, .064, 0), (.05, .046, 0), (-.03, .040, 0)], "gun", cap0=False, cap1=False, wh=.005); cup([(-.02, .036, 0), (.06, .050, .005), (.12, .040, .022), (.18, .018, .050), (.215, .004, .075)], "lamp", cap0=False, wh=.004)

    # ---- tank
    k.group("tank"); X, Y = -.775, 1.33; hx = lambda r, z: [V((X + r * math.cos(math.radians(30 + 60 * i)), Y + r * math.sin(math.radians(30 + 60 * i)), z)) for i in range(6)]
    k.loft([hx(.42, -1.28), hx(.505, -1.20), hx(.505, .16), hx(.40, .27), hx(.16, .40)], "black", wl=.030, wh=.024)
    k.loft([hx(.49, -1.225), hx(.555, -1.215), hx(.555, -1.12), hx(.49, -1.10)], "gun", cap0=False, cap1=False, wh=.010); k.loft([hx(.49, .055), hx(.555, .075), hx(.555, .145), hx(.495, .165)], "gun", cap0=False, cap1=False, wh=.010)
    for z0, z1 in ((-1.085, -.79), (-.695, -.31), (-.215, .04)): wrap(k, hx(.505, z0), hx(.505, z1), range(6), .038, "yellow", inset=.004, wh=.014)
    for z in (-.742, -.262): k.loft([hx(.50, z - .030), hx(.535, z - .024), hx(.535, z + .024), hx(.50, z + .030)], "steel", cap0=False, cap1=False, low=False, wh=.006)
    wrap(k, at(hx(.505, .16), hx(.40, .27), .25), hx(.40, .27), range(6), .022, "stripe", inset=.004, wh=.008); wrap(k, hx(.40, .27), hx(.16, .40), range(6), .022, "gun", inset=.012, wh=.010)
    for i in range(6):      # grooves in the yellow bands, the sign on the outer side
        a, b = hx(.505, 0)[i], hx(.505, 0)[(i + 1) % 6]; o = (a + b) / 2; n = V((o.x - X, o.y - Y, 0)).normalized(); F = B.Frame(o, (b - a).normalized(), (0, 0, 1), n)
        for z in (-1.02, -.94, -.86, -.15, -.07, .0): k.rect(F, -.205, .205, z - .016, z + .016, .044, "hole", h0=.02, low=False, wh=.003)
        if i == 2:
            dd = lambda r: [(0, -.505 - r), (r, -.505), (0, -.505 + r), (-r, -.505)]; k.plate(F, dd(.285), .060, "steel", h0=.02, wh=.008); k.plate(F, dd(.250), .068, "red", h0=.04, low=False, wh=.006)
            fl = M.curve([(0, -.13), (.125, -.13), (.095, -.01), (.06, .05), (.035, .015), (.05, .10), (-.03, .16), (-.01, .06), (-.075, .02), (-.135, -.12)], n=6); k.plate(F, [(x * .92, y * .92 - .512) for x, y in fl], .078, "yellow", h0=.05, low=False, wh=.004)
        elif i % 2 == 0: k.rect(F, -.10, .10, -.62, -.39, .056, "gun", cut=.03, h0=.02, low=False, wh=.008); [k.rect(F, -.07, .07, -.585 + j * .062, -.555 + j * .062, .064, "steel", h0=.04, low=False, wh=.005) for j in range(3)]
        else: k.bolts(F, [(x, z) for x in (-.19, .19) for z in (-.64, -.365)], r=.018, h=.052)
    k.tube((X, Y, .37), (X, Y, .47), .105, "steel", n=12, cap0=False, wh=.010); k.tube((X, Y, .46), (X, Y, .53), .060, "gun", n=8, cap0=False, wh=.008); F = B.Frame((X, Y, .52), (1, 0, 0), (0, 1, 0), (0, 0, 1)); hoop(k, F, 0, 0, .100, .150, .040, "red", n=16, wh=.010); k.rect(F, -.115, .115, -.020, .020, .030, "red", h0=.004, wh=.006); k.rect(F, -.020, .020, -.115, .115, .030, "red", h0=.004, wh=.006); disc(k, F, 0, 0, .040, .045, "steel", n=8, wh=.006)      # valve wheel
    # bracket: a bent striped band from the barrel's end to the tank; the fuel pipe above it
    P = [V(p) for p in ((-.70, .02, 0), (-1.00, .20, 0), (-1.13, .46, 0), (-1.12, .74, 0), (-.98, .98, 0))]; T0 = []
    for i, p in enumerate(P): d = (P[min(i + 1, 4)] - P[max(i - 1, 0)]).normalized(); T0.append((p, V((d.y, -d.x, 0)) * (1 if V((d.y, -d.x, 0)).x < 0 else -1)))
    band = lambda h0, h1, z0, z1: [[p + n * h0 + V((0, 0, z0)), p + n * h1 + V((0, 0, z0)), p + n * h1 + V((0, 0, z1)), p + n * h0 + V((0, 0, z1))] for p, n in T0]
    k.loft(band(-.045, .045, -.29, -.02), "gun", cap0=False, cap1=False, wh=.012); k.loft(band(.02, .058, -.255, -.055), "stripe", cap0=False, cap1=False, wh=.005); k.loft(band(-.058, -.02, -.255, -.055), "stripe", cap0=False, cap1=False, wh=.005)
    sweep(k, [(-.84, 0, .075), (-.96, .09, .12), (-1.05, .30, .17), (-1.05, .62, .20), (-.95, .88, .24), (-.80, 1.08, .29)], .058, "black", wh=.004)
    for a, b in (((-.84, 0, .075), (-.93, .07, .11)), ((-.92, .92, .25), (-.82, 1.06, .285))): k.tube(a, b, .080, "steel", n=10, wh=.008)
    for i in (1, 2, 3): p, d = [(-1.012, .21, .148), (-1.05, .46, .185), (-1.005, .74, .218)][i - 1], [(-.4, .9, .2), (0, 1, .1), (.35, .93, .13)][i - 1]; d = V(d).normalized() * .022; k.tube(V(p) - d, V(p) + d, .072, "steel", n=10, low=False, wh=.006)


main("grunt-flame-hand", "hand-gruntwaffen/flamme", build, edge=.022, ao=.25)
