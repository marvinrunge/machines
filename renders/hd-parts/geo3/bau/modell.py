"""Geo Locator 3 after drawing B: body, tail spindle, fins, engine ring with arm, flaps; by hand with baukasten.py. blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys, math; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B, teile as T, teile_mehr as M, bmesh
from mathutils import Vector
NAME = "geo-locator-3-hull"; OUT = "C:/Projekte/machines/renders/hd-parts/geo3/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((1, 1, 0), .19); k.group("body", mirror=True); q = lambda x, y, z: [(x, y, z), (x, -y, z)]
    pts = [(-.25, 0, 2.83), *q(-.25, .465, 2.47), (.53, 0, 1.79), *q(.43, 1.165, .49), (1.08, 0, .18), *q(-.06, .935, -.06), (-.18, 0, -1.05), *q(-.60, .28, 2.66), *q(-.82, .56, .30), *q(-.72, .70, .30)]; k.hull(pts, "black", mid=(0, 0, .7), wl=.02, wh=.035)
    def cut(z, f=1.):      # outline of the hull at a height, f further out
        b = bmesh.new(); [b.verts.new(p) for p in pts]; bmesh.ops.convex_hull(b, input=b.verts); P = []
        for e in b.edges:
            u, w = e.verts[0].co, e.verts[1].co
            if (u.z - z) * (w.z - z) < 0: P.append(u.lerp(w, (z - u.z) / (w.z - u.z)))
        b.free(); c = sum(P, Vector()) / len(P); P.sort(key=lambda p: math.atan2(p.y - c.y, p.x - c.x)); L = [(p - c).length for p in P]; n = 24; R = []
        for i in range(n):      # where 24 rays leave the outline
            t = 2 * math.pi * i / n; d = Vector((math.cos(t), math.sin(t), 0)); best = 0
            for j, p in enumerate(P):
                r = P[(j + 1) % len(P)] - p; det = d.x * -r.y + d.y * r.x
                if abs(det) < 1e-9: continue
                g = p - c; s = (g.x * -r.y + g.y * r.x) / det; m = (d.x * g.y - d.y * g.x) / det
                if s > 0 and -1e-6 <= m <= 1 + 1e-6: best = max(best, s)
            R.append(c + d * (best + f))
        return R
    band = lambda z0, z1, o, mat, low=False: k.loft([cut(z0, -.04), cut(z0 + .008, o), cut(z1 - .008, o), cut(z1, -.04)], mat, wh=.006, low=low)
    for z in (1.98, 1.28, .62, -.62): band(z, z + .045, .022, "yellow", low=True)
    for z0 in (1.02, .40):
        for i in range(3): band(z0 + i * .065, z0 + i * .065 + .034, .014, "gun")
    for z in (2.42, -.12): band(z, z + .03, .012, "gun")
    # red shell in front: three plates a side with slanting slits, a ridge down the middle, two lamps
    a_, b_, c_ = Vector((.53, 0, 1.79)), Vector((1.08, 0, .18)), Vector((-.25, 0, 2.83))
    for s in (1, -1):
        w, v, d = Vector((.43, s * 1.165, .49)), Vector((-.25, s * .465, 2.47)), Vector((-.06, s * .935, -.06)); up = Vector((0, -s * .50, 1)); O = lambda t: ((0, s, 0), t, 9)
        k.panel([a_, v, c_], "red", inset=.03, h=.05, clip=[O(.03)], wh=.014); k.panel([a_, w, v], "red", inset=.022, h=.05, clip=[(up, .37, 9)], wh=.014); k.panel([a_, b_, w], "red", inset=.022, h=.05, clip=[(up, .62, 9), O(.05)], wh=.014)
        k.panel([a_, b_, w], "red", inset=.022, h=.045, clip=[(up, -9, .53), O(.05)], wh=.014); k.panel([b_, w, d], "red", inset=.03, h=.045, clip=[O(.05)], bolts=.024, wh=.014); k.panel([b_, d, (-.18, 0, -1.05)], "red", inset=.03, h=.045, clip=[((0, 0, 1), -.50, 9), O(.03)], wh=.014)
        m = [a_.lerp(v, .30).lerp(w, .10), a_.lerp(v, .42).lerp(w, .12), a_.lerp(v, .20).lerp(w, .32), a_.lerp(v, .10).lerp(w, .26)]; k.panel(m, "gun", inset=.0, h=.07, h0=0, wh=.010, low=False); k.panel(m, "lamp", inset=.03, h=.085, h0=0, wh=.012)
    k.loft([[(x - .16, -.0 - w_, z), (x + h, -.012, z), (x + h, .012, z), (x - .16, w_, z)] for x, z, h, w_ in ((.33, 2.22, .02, .02), (.52, 1.80, .11, .085), (.80, .98, .13, .10), (1.03, .30, .06, .05))], "red", wh=.012)
    # spine at the rear with a dark slot
    k.hull([(-1.08, 0, 1.28), (-.86, 0, 2.38), (-.76, 0, .50), *q(-.70, .24, 1.42), *q(-.55, .14, 2.2), *q(-.62, .16, .80)], "red", mid=(-.4, 0, 1.4), wh=.016)
    # tail spindle and blades
    di = lambda x, r, w_, z: [(x + r, 0, z), (x + r * .15, w_, z), (x - r, 0, z), (x + r * .15, -w_, z)]
    k.loft([di(-.15, .10, .08, -.70), di(-.19, .25, .15, -2.35), di(-.20, .15, .10, -3.10)], "red", cap0=False, cap1=False, wh=.012); k.loft([di(-.20, .148, .098, -3.09), di(-.21, .015, .012, -5.07)], "black", cap0=False, wh=.006)
    for z, r, w_ in ((-1.30, .158, .108), (-1.80, .210, .134), (-3.10, .158, .108)): k.loft([di(-.17 - (.02 if z < -1.5 else 0), r + .022, w_ + .022, z + e) for e in (-.03, .03)], "black", wh=.006)
    M.blade(k, [(-.24, 0, 2.60), (-.46, 0, 3.16), (-.73, 0, 3.40), (-.45, 0, 4.32)][::-1], th=.075, inlay="black")
    for s in (1, -1): M.blade(k, [(-.18, s * .50, .02), (-.28, s * .84, -.58), (-.50, s * 1.10, -.83), (-.35, s * 1.385, -1.95)], th=.07, inlay="black")
    # ---- engine, right side: a ring with five flanks, dark barrel, arm to the body
    k.group("wing", place=(-.09, 2.03, .71)); cor = [Vector(p) for p in ((.92, .30, 0), (0, .97, 0), (-.92, .30, 0), (-.57, -.78, 0), (.57, -.78, 0))]; n = 25; out = [cor[i // 5].lerp(cor[(i // 5 + 1) % 5], (i % 5) / 5) for i in range(n)]; an = [math.atan2(p.y, p.x) for p in out]
    ro = lambda f, z: [(p.x * f, p.y * f, z) for p in out]; ri = lambda r, z: [(math.cos(t) * r, math.sin(t) * r, z) for t in an]
    def torus(rs, mat, **kw): m = len(rs); k.solid([p for r in rs for p in r], [(i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j) for i in range(m) for j in range(n)], mat, **kw)
    torus([ri(.59, -.35), ro(.90, -.37), ro(1., -.03), ro(1., .03), ro(.90, .37), ri(.59, .35)], "red", high=False)
    torus([ri(.62, .03), ro(1., .03), ro(.90, .37), ri(.62, .37)], "red", low=False, wh=.016); torus([ri(.62, -.37), ro(.90, -.37), ro(1., -.03), ri(.62, -.03)], "red", low=False, wh=.016); torus([ri(.64, -.05), ro(.965, -.05), ro(.965, .05), ri(.64, .05)], "gun", low=False, wh=.006)
    torus([ri(.585, -.36), ri(.655, -.36), ri(.655, .385), ri(.585, .385)], "gun", low=False, wh=.012)
    for z, u in ((.37, 1), (-.37, -1)):
        U = B.Frame((0, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, u)); k.bolts(U, [(p.x * .79, p.y * .79) for p in cor], r=.030, h=.022)
    for i in range(5):      # grilles low on the two front flanks, marks and bolts on the others
        a, b = cor[i], cor[(i + 1) % 5]; m = (a + b) / 2; u = (b - a).normalized(); L = (b - a).length
        if u.cross(Vector((0, 0, 1))).dot(m) < 0: u = -u
        V = B.Frame(m * 1. + Vector((0, 0, -.03)), u, (-m * .1 + Vector((0, 0, -.34))).normalized(), m)
        if i in (0, 4): T.slats(k, V, -.26, .26, .07, .27, 6, h=.045, field="lamp", frame="steel", w=.035)
        elif i != 3: k.bolts(V, [(s * L * .38, t) for s in (1, -1) for t in (.06, .27)], r=.028, h=.022)
        if i == 0:
            W = B.Frame(m + Vector((0, 0, .03)), u, (-m * .1 + Vector((0, 0, .34))).normalized(), m); [k.plate(W, [(t, .05), (t + .07, .05), (t + .13, .30), (t + .06, .30)], .012, "yellow", h0=-.01, wh=.004, low=False) for t in (-.12, .02)]
    ar = lambda t, f=1.: [Vector(p).lerp(Vector((.01, -2.68, .05)), t) for p in ((-.46 * f, -.70, .06), (-.28 * f, -.70, -.20 * f), (.30 * f, -.70, -.20 * f), (.48 * f, -.70, .06), (.01, -.70, .22 * f))]
    k.loft([ar(0), ar(1.)], "black", cap0=False, wh=.012); k.loft([[(x * 1.12, y, z * 1.25) for x, _, z in ar(0)] for y in (-.68, -.90)], "gun", cap0=False, wh=.018); k.bolts(B.Frame((0, -.80, .20), (1, 0, 0), (0, 1, 0), (0, 0, 1)), [(-.22, 0), (.22, 0)], r=.028, h=.03)
    for t in (.18, .30, .42, .55, .69): k.loft([ar(t, 1.10), ar(t + .022, 1.10)], "yellow", wh=.006, low=False)
    # ---- flaps
    k.group("flap", place=(0, 2.0, .40)); T.hazard(k, (-.09, -.60, .0), (-.09, .60, .0), (-.32, .26, -.64), (-.32, -.26, -.64), th=.06)
    k.group("rear", place=(-1.17, .03, 1.87)); T.hazard(k, (.18, 0, -.55), (.36, 0, .46), (-.92, 0, .28), (-.96, 0, -.21), th=.07)
    k.run(int(A[0]), ext=.045, dist=.10, ao=.25, edge=.016)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("body", [(0, 0, 0)]), ("wing", [(-.09, 2.03, .71)]), ("flap", [(0, 2.0, .40)]), ("rear", [(-1.17, .03, 1.87)])], OUT + "sicht.png", [(35, 25), (215, 20), (0, 0), (90, 0)], size=900)
