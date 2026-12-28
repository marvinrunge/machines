import re
D = "C:/Projekte/machines/renders/hd-parts/hand-gorilla/"


def edit(f, *pairs):
    s = open(D + f, encoding="utf8").read()
    for a, b in pairs:
        if s.count(a) != 1: print("NOT ONCE", f, s.count(a), a[:70])
        s = s.replace(a, b)
    open(D + f, "w", encoding="utf8", newline="\n").write(s)


edit("gteile.py", ("return r + .17 * np.exp", "return r + .25 * np.exp"))
edit("rumpf/modell.py",
     ("(.06, 0, 6.80)", "(.06, 0, 7.05)"), ("S = Trunk(H)", "S = Trunk(H, 3.9, .12)"),
     ("(a < 3.5) & (t > 40) & (t < 158) | (a < 1.75) & (t > -26) & (t < 158)", "(a < 3.5) & (t > 40) & (t < 146) | (a < 1.75) & (t > -26) & (t < 146)"),
     ("/ 16) * r, math.sin(2 * math.pi * i / 16) * r, z)) for i in range(16)]", "/ q) * r, math.sin(2 * math.pi * i / q) * r, z)) for i in range(q)]"), ("g = lambda r, z: [c", "g = lambda r, z, q=20: [c"),
     ("k.loft([g(.86, 5.0), g(.86, 5.50), g(.78, 5.58), g(.52, 5.58), g(.48, 5.50)], \"gun\", cap0=False, wh=.02)",
      "k.loft([g(.86, 5.0), g(.86, 5.50), g(.78, 5.58), g(.52, 5.58), g(.48, 5.50)], \"gun\", cap0=False, wh=.02, low=False); k.loft([g(.86, 5.05, 12), g(.86, 5.52, 12), g(.78, 5.58, 12)], \"gun\", cap0=False, high=False)"))
s = open(D + "rumpf/modell.py", encoding="utf8").read(); i = s.index("    e = lambda w, z0, z1, x:"); j = s.index("\n\n\ndef build")
s = s[:i] + '''    # a dark curved cheek plate round the eye box, laid on the shell
    def P(U, W): Y = 1.02 * U * (1 - .16 * W); p = S.at(Y, S.th(np.abs(Y), .62 + 1.12 * W)); return p, S.nor(p)
    sheet(k, P, [-1, -.5, 0, .5, 1], [0, .5, 1], .20, "gun", h0=0, wh=.03); F = S.frame(0, float(S.th(0, 1.16))); k.rect(F, -.78, .78, -.27, .27, .24, "hole", h0=.1, cut=.03, low=False, wh=.005)
    for a in (-.88, .88):
        for z in (.76, 1.56): k.bolts(S.frame(a * (1 - .10 * (z > 1)), float(S.th(abs(a), z))), [(0, 0)], r=.045, h=.24)''' + s[j:]
open(D + "rumpf/modell.py", "w", encoding="utf8", newline="\n").write(s)

s = open(D + "arm/modell.py", encoding="utf8").read(); i = s.index("    for s in (1, -1):\n        G = B.Frame((b0"); j = s.index("    k.tube((0, -1.0, 0)"); s = s[:i] + s[j:]; open(D + "arm/modell.py", "w", encoding="utf8", newline="\n").write(s)
edit("arm/modell.py",
     ("[5, 0, 1, 2, 3], .09, \"red\", inset=.03, wh=.03)", "[5, 0, 1, 2, 3], .07, \"gun\", inset=.03, wh=.03)"),
     ("six(-1.52, 1.98, 1.30, -1.38, -1.86, -.92, .02, 1.12), six(-2.02, 1.88, 1.25, -1.33, -1.78, -.78, .02, .92)", "six(-1.52, 2.10, 1.72, -1.66, -2.02, -.90, .02, 1.10), six(-2.02, 2.02, 1.66, -1.60, -1.95, -.76, .02, .92)"),
     ("0, -.04, .82, .66, 3, h=.08, lean=-.16)", "0, -.02, .95, .64, 3, h=.08, lean=-.16)"),
     ("def joint(k, name, axis, prof, bands, n=10):", "def joint(k, name, axis, prof, bands, n=9):"),
     ("[(-.36, .24), (-.02, .52), (1.24, .53), (1.34, .40)]", "[(-.26, .24), (-.02, .52), (1.30, .52)]"),
     ("[(-.26, .24), (.04, .48), (.34, .48), (1.37, .045)]", "[(-.24, .26), (.04, .48), (.34, .48), (1.37, .045)]"),
     ("[(-.28, .26), (.06, .50), (1.34, .50), (1.52, .36)]", "[(-.24, .26), (.06, .50), (1.44, .47)]"))
edit("gteile.py", ("def oval(k, F, a, b, ra, rb, bars=3, h=.09, n=16, low=True", "def oval(k, F, a, b, ra, rb, bars=3, h=.09, low=True"),
     ("    def P(q, z, e=0.):\n        o = []", "    n = 14\n    def P(q, z, e=0.):\n        o = []"),
     ("    k.loft([P(1, -.05), P(1, h), P(1, h + .03, .05), P(1, h + .03, .14), P(1, h * .25, .20)], \"gun\", cap0=False, cap1=False, wh=.016, low=low, soft=lambda i, j: i % n != j % n and i // n == j // n); k.loft([P(1, -.04, .16), P(1, h * .3, .16)], \"black\", cap0=False, wh=.004, low=low)",
      "    if low: k.loft([P(1, 0), P(1, h + .02), P(1, h + .02, .15), P(1, h * .3, .19)], \"gun\", cap0=False, high=False)\n    n = 42; k.loft([P(1, -.05), P(1, h), P(1, h + .03, .05), P(1, h + .03, .14), P(1, h * .25, .20)], \"gun\", cap0=False, cap1=False, wh=.012, low=False, soft=lambda i, j: i // n == j // n); k.loft([P(1, -.04, .16), P(1, h * .3, .16)], \"black\", cap0=False, wh=.004, low=False, soft=lambda i, j: i // n == j // n)"))
s = open(D + "gteile.py", encoding="utf8").read(); s = s.replace("            t = 2 * math.pi * (i + .5) / n; c, s = math.cos(t)", "            t = 2 * math.pi * (i + .5) / n; c, s = math.cos(t)"); open(D + "gteile.py", "w", encoding="utf8", newline="\n").write(s)

edit("bein/modell.py",
     ("[5, 0, 1, 2, 3], .08, \"red\", inset=.03, wh=.028); wrap(k, at(r[1], r[2], .02)", "[5, 0, 1, 2, 3], .06, \"gun\", inset=.03, wh=.028); wrap(k, at(r[1], r[2], .02)"),
     ("ap = f(m(.44), 0, 1, .5)", "ap = f(m(.38), 0, 1, .5)"), ("f(b, i0, i1, .13)", "f(b, i0, i1, .06)"),
     ("h * .46, h * .46 + .34, h=.18", "-h * .46 - .34, -h * .46, h=.18"),
     ("lo - .06, hi + .06, -h + .24, -h + .82, .16", "lo - .06, hi + .06, h - .82, h - .24, .16"), ("lo, hi, -h + .30, -h + .76, .175", "lo, hi, h - .76, h - .30, .175"),
     ("[(x(-1.20), -h + .22), (x(-.52), h - .22), (x(.46), h - .22)]", "[(x(-1.20), h - .22), (x(-.42), -h + .22), (x(.42), -h + .22)]"),
     ("k.tube((0, -.98, 0), (0, 1.02, 0), .60, \"steel\", n=14, wh=.03); [k.tube((0, s * (1.0 if s > 0 else .96), 0), (0, s * 1.06, 0), .26, \"hole\", n=6, low=False, wh=.01) for s in (1, -1)]", "k.tube((0, -.66, 0), (0, .70, 0), .56, \"steel\", n=14, wh=.03)"))
s = open(D + "bein/modell.py", encoding="utf8").read(); i = s.index("def toe(k):"); j = s.index("\n\ndef build")
s = s[:i] + '''def toe(k):
    """the original's wedge: a ridge that falls to a blunt tip, on both slopes yellow chevrons that point forward"""
    k.group("toe", mirror=True); k.mid = V((.4, 0, .3)); S = lambda x, w, z1, w2, z2: [V((x, y, z)) for y, z in ((-w, .02), (w, .02), (w * .97, z1), (w2, z2), (-w2, z2), (-w * .97, z1))]
    r = [S(-.50, 1.12, .34, .20, 1.66), S(.10, 1.12, .32, .20, 1.50), S(1.78, .58, .16, .16, .30)]; k.loft(r, "black", cap0=False, wh=.035, fold=0); a, b = r[1], r[2]
    for s in (1, -1):
        p, q, u, w = (V((x.x, s * x.y, x.z)) for x in (a[2], a[3], b[3], b[2])); at_ = lambda e, f: p.lerp(w, e).lerp(q.lerp(u, e), f); n = (q - p).cross(w - p).normalized(); n = n if n.z > 0 else -n      # e: towards the tip, f: up to the ridge
        for i in range(5):
            e = -.16 + i * .205; m = [at_(max(-.3, e), .04), at_(e + .115, .04), at_(e + .115 + .17, .97), at_(e + .17, .97)]; k.loft([[x - n * .04 for x in m], [x + n * .035 for x in m]], "yellow", low=False, wh=.010)
    k.loft([[V((x, y, z)) for x, y in ((1.60, -.62), (1.90, -.50), (1.90, .50), (1.60, .62))] for z in (.02, .20)], "steel", wh=.025)
''' + s[j:]
open(D + "bein/modell.py", "w", encoding="utf8", newline="\n").write(s)
edit("werfer/modell.py",
     ("k.loft([g(.262, 1.00, 10), g(.258, 1.26, 10), g(.200, 1.275, 10), g(.185, 1.06, 10)], \"steel\", cap0=False, cap1=False, high=False); k.loft([g(.19, 1.0, 10), g(.19, 1.065, 10)], \"hole\", cap0=False, high=False)",
      "k.loft([g(.262, 1.00, 10), g(.260, 1.27, 10), g(.198, 1.272, 10), g(.03, 1.05, 10)], \"steel\", cap0=False, cap1=False, high=False)"),
     ("g(.200, 1.276, 20), g(.186, 1.05, 20)], \"steel\", cap0=False, cap1=False, low=False, wh=.010); k.loft([g(.195, 1.0, 20), g(.195, 1.064, 20)], \"hole\", cap0=False, low=False, wh=.002)",
      "g(.200, 1.276, 20), g(.186, 1.235, 20)], \"steel\", cap0=False, cap1=False, low=False, wh=.010); k.loft([g(.03, 1.04, 20), g(.190, 1.252, 20), g(.20, 1.252, 20), g(.03, 1.03, 20)], \"hole\", cap0=False, cap1=False, low=False, wh=0)"))
import json
f = D + "einheit.json"; E = json.load(open(f)); E["teile"]["rumpf"]["mass"] = 1.5; E["teile"]["arm"]["mass"] = E["teile"]["bein"]["mass"] = 1.2; json.dump(E, open(f, "w"), indent=1)
