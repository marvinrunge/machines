"""One-off (user 2026-12-22): Commander 5 trial with shinier metal, larger head plates, worn edges, the original's warm yellow, glowing lamps."""
R = "C:/Projekte/machines/renders/hd-parts/"
rd = lambda f: open(R + f, encoding="utf8").read()
def wr(f, t): open(R + f, "w", encoding="utf8", newline="\n").write(t)
def one(t, a, b): assert t.count(a) == 1, (t.count(a), a[:100]); return t.replace(a, b)
t = rd("rad/baukasten.py")
t = one(t, "seed=0, black=None):", "seed=0, black=None, look=None, rim=0., floor=.3, glow=(1., .50, .10)):")
t = one(t, 'in place of the black paint"""', 'in place of the black paint; look: other LOOK entries; rim: more wear along the edges; floor: smoothest roughness; glow: the lamps\' light"""\n    LOOK = {**globals()["LOOK"], **(look or {})}')
t = one(t, "edge = ss(.02, .14, Ed) *", "edge = ss(.02 / (1 + rim), .14 / (1 + rim), Ed) *")
t = one(t, "chip = coat * edge * ss(.43, .52, n3 * .45 + n2 * .55)", "chip = coat * edge * ss(.43 - .10 * rim, .52 - .08 * rim, n3 * .45 + n2 * .55)")
t = one(t, "metal = np.where(chip > .5, .65, metal); rough = np.where(chip > .5, .5, rough)", "metal = np.where(chip > .5, .65 + .25 * min(rim, 1), metal); rough = np.where(chip > .5, .5 - .18 * min(rim, 1), rough)")
t = one(t, "ed_ = g * ss(.015, .09, Ed) *", "ed_ = g * ss(.015 / (1 + rim), .09 / (1 + rim), Ed) *")
t = one(t, "np.clip(rough - .10 * rub - .08 * ed_, .3, 1)", "np.clip(rough - .10 * rub - .08 * ed_, floor, 1)"); t = one(t, "np.clip(metal + .2 * ed_, 0, .85)", "np.clip(metal + .2 * ed_, 0, .95)")
t = one(t, "rough = np.clip(rough + (n2 - .5) * .16 + .15 * cav, .3, 1)", "rough = np.clip(rough + (n2 - .5) * .16 + .15 * cav, floor, 1)"); t = one(t, "np.array([1., .50, .10]) *", "np.array(glow) *")
wr("rad/baukasten.py", t)
wr("rad/c5_farbe.py", '''"""The Commander 5's own finish: bare dark metal, half gloss paint, bright bolts, the original's warm yellow (measured), lamps dark until they glow"""
FINISH = dict(black=((.33, .328, .335), .27, .90, 1.5), rim=.9, floor=.20, wear=1.15, glow=(1., .36, .035), look={
    "red": ((.66, .150, .125), .40, .25), "yellow": ((.93, .655, .235), .42, .20), "stripe": ((.90, .66, .12), .45, .15), "steel": ((.62, .61, .59), .24, .95), "gun": ((.30, .295, .30), .32, .90), "lamp": ((.42, .15, .02), .35, 0)})
''')
for f in ("c5rumpf", "c5duese"):
    t = rd(f + "/bau/modell.py"); t = one(t, "B.paint(NAME, OUT, black=((.275, .27, .272), .46, .55, 1.))", "B.paint(NAME, OUT, **FINISH)"); t = one(t, "\nfrom mathutils import Vector", "\nfrom c5_farbe import FINISH\nfrom mathutils import Vector"); wr(f + "/bau/modell.py", t)
t = rd("rad/c5_eigen.py"); t = one(t, "B.paint(n, o, black=((.275, .27, .272), .46, .55, 1.))", "B.paint(n, o, **FINISH)"); t = one(t, "import baukasten as B\n", "import baukasten as B; from c5_farbe import FINISH\n"); wr("rad/c5_eigen.py", t)

# the helmet: one band from brow to nape, one large plate on each quarter, one over each side of the crown
f = "c5rumpf/bau/modell.py"; t = rd(f); i = t.index("    for w, mid in"); j = t.index("    for s in (1, -1):\n        # the black buttress")
t = t[:i] + '''    F_, K_ = [plane(w(B1), w(m(B1, -1)), w(C1), w((1, 0, 0))) for w in (lambda v: v, bk)]; top = (0, 0, 1.89); CW = lambda w, s: w(m(C1, s)); AP = lambda w: w((.74, 0, 1.42)); band = []
    for F, w in ((F_, lambda v: v), (K_, bk)): band += [[F(.36, -.02), CW(w, 1), AP(w), CW(w, -1), F(-.36, -.02)], [AP(w), CW(w, 1), m(A1, 1), top], [AP(w), CW(w, -1), m(A1, -1), top]]
    k.skin(band, .055, "yellow", inset=.012, wh=.022)
    for s in (1, -1):
        k.skin([[m(p, s) for p in (C1, S, A1)], [m(p, s) for p in (S, S_, A1)], [m(p, s) for p in (S_, bk(C1), A1)]], .04, "black", inset=.014, wh=.02)
        for F, w, S0 in ((F_, lambda v: v, S), (K_, bk, S_)): k.skin([[F(s * .36, -.02), w(m(B1, s)), CW(w, s)], [w(m(B1, s)), CW(w, s), m(S0, s)]], .05, "red", inset=.028, wh=.022); k.bolts(F, [(s * .30, .08), (s * .29, 1.12), (s * .74, .08)], r=.026, h=.08)
''' + t[j:]
wr(f, t)
# the pulse cannon's core nearer to its cage (only in the trial's model), lamps brighter
t = rd("rad/c5_probe.sh"); t = one(t, "; cp $J c5rumpf/$2.json", '; "$BP" rad/c5_kern.py $J; cp $J c5rumpf/$2.json'); wr("rad/c5_probe.sh", t)
wr("rad/c5_kern.py", '''"""Commander 5 trial: the glowing core of the pulse cannons fills its cage, the hull's lamps shine stronger.   c5_kern.py <model.json>"""
import json, sys, numpy as np
m = json.load(open(sys.argv[1]))
for n in m["rig"]["nodes"]:
    for p in n["parts"]:
        a = (p.get("maps") or {}).get("albedo", "")
        if "pulse-core" in a:
            v = np.array(p["positions"]).reshape(-1, 3); c = (v.min(0) + v.max(0)) / 2; f = np.array([1.03, 1.20, 1.24]); q = np.array(p["normals"]).reshape(-1, 3) / f; q /= np.linalg.norm(q, axis=1, keepdims=True); p["positions"] = [round(float(x), 5) for x in ((v - c) * f + c).ravel()]; p["normals"] = [round(float(x), 4) for x in q.ravel()]; print("core", v.min(0).round(2), v.max(0).round(2), "->", ((v - c) * f + c).min(0).round(2), ((v - c) * f + c).max(0).round(2))
        elif "commander-hand" in a and p.get("emissionEnergy"): p["emissionEnergy"] = 3.2
json.dump(m, open(sys.argv[1], "w"), separators=(",", ":"))
''')
