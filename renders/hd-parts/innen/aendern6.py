import json, re
def r(a, b, n=1):
    global s
    if s.count(a) < n: print("MISSING", f, a[:80], s.count(a))
    s = s.replace(a, b)
f = "kit/alles/modell.py"; s = open(f, encoding="utf8").read()
i = s.index("    F = tile(k, \"decke_a\""); j = s.index("def pfeiler"); t = s[i:j]; t = t.replace("\"extra\"", "\"rubber\"").replace("gitter(k, F, .45, 1.4, .45, 1.4)", "gitter(k, F, .45, 1.4, .45, 1.4, frame=\"rubber\", mat=\"gun\")"); s = s[:i] + t + s[j:]
r("k.loft([R(.40), R(10.)], \"extra\"", "k.loft([R(.40), R(10.)], \"rubber\""); r("(-.25, .52, 5.0)], .075, \"gun\", n=6", "(-.25, .52, 5.0)], .075, \"gun\", n=4")
r("k.loft([R(.71, -.22), R(.50, -.50)], \"lamp\"", "k.loft([R(.71, -.22), R(.50, -.50)], \"glass\""); r("k.rect(F, -.52, .52, 1.02, 2.06, .10, \"extra\"", "k.rect(F, -.52, .52, 1.02, 2.06, .10, \"rubber\""); open(f, "w", encoding="utf8").write(s)
f = "garrison-1/raum/modell.py"; s = open(f, encoding="utf8").read()
i = s.index("def tor(k)"); j = s.index("def gantry"); t = s[i:j]; t = t.replace("\"red\" if x0 == 9.65 else \"extra\"", "\"extra\"").replace("mat=\"red\"", "mat=\"extra\"").replace("\"extra\"", "\"rubber\"").replace("k.rect(F, x0 + .03, x1 - .03, .06, .66, .13, \"stripe\", h0=-.02, wh=.03)", "fuss(k, F, x0, x1)"); w = s[:i]
w = w.replace("k.rect(F0, x0 + .03, x1 - .03, .06, .66, .13, \"stripe\", h0=-.02, wh=.03)", "fuss(k, F0, x0, x1)").replace("(l * .20, Z3 - .35)], .12, \"red\"", "(l * .20, Z3 - .35)], .12, \"gun\"").replace("(4.65, 7.55, \"red\")", "(4.65, 7.55, \"extra\")").replace("(\"steel\", \"rubber\", \"gun\")", "(\"steel\", \"black\", \"gun\")")
w = w.replace("def wand(", "def fuss(k, F, x0, x1):\n    \"\"\"the guard rail, painted black and yellow only for a short piece in its middle, as the original's dull patches\"\"\"\n    k.rect(F, x0 + .03, x1 - .03, .06, .66, .13, \"extra\", h0=-.02, wh=.03); c, l = (x0 + x1) / 2, min(.95, (x1 - x0) * .28); k.rect(F, c - l, c + l, .18, .54, .15, \"stripe\", low=False, h0=.08, wh=.015)\n\n\ndef wand(", 1)
u = s[j:].replace("(3.12, 3.62, \"rubber\")", "(3.12, 3.62, \"steel\")").replace("(9.62, 10.12, \"rubber\")", "(9.62, 10.12, \"steel\")").replace("bolts=.07); k.rect(D, -e, e, .0, .26, .11, \"stripe\"", "bolts=.07); k.rect(D, -e, e, .0, .26, .11, \"gun\"").replace("ZT - z - .05)], h=.09, mat=\"red\"", "ZT - z - .05)], h=.09, mat=\"extra\"").replace("[\"extra\", \"red\", \"extra\", \"extra\"]", "[\"extra\", \"extra\", \"extra\", \"extra\"]").replace("8.24 + j * .42, .09, \"steel\"", "8.24 + j * .42, .09, \"gun\"")
s = w + t + u; open(f, "w", encoding="utf8").write(s); print("red left:", [l.strip()[:90] for l in s.split("\n") if "\"red\"" in l])
f = "garrison-1/plan.py"; s = open(f).read(); r("i in (0, 3, 4, 6) and j in (1, 4, 7)", "(i, j) in ((1, 4), (4, 1), (4, 7), (6, 4))"); open(f, "w").write(s)
f = "lab-3-civilian/raum/modell.py"; s = open(f, encoding="utf8").read(); r("\"steel\", n=5, bend=.75", "\"gun\", n=4, bend=.75"); open(f, "w", encoding="utf8").write(s)
f = "lauf.py"; s = open(f).read(); r("    elif k == \"setz\"", "    elif k == \"dunkel\": lauf([*B, I + \"dunkel.py\", \"--\", E[\"teile\"][v][\"textur\"], D + v + \"/bau\", json.dumps(E[\"teile\"][v][\"dunkel\"])], D + \"log/dunkel.log\")\n    elif k == \"setz\""); open(f, "w").write(s)
f = "dunkel.py"; s = open(f).read(); r("O = I.copy();", "O = I;"); r("L = lesen(", "if \"lamp_unten\" in q: K[2][(I == IDS[\"lamp\"]) & (np.load(bau + \"/karten.npz\")[\"wn\"][..., 2] < -.5)] = q[\"lamp_unten\"]      # ceiling lamps\nL = lesen("); open(f, "w").write(s)
def cfg(b, p, dunkel, toene=None):
    f = b + "/bau.json"; d = json.load(open(f, encoding="utf8")); d["teile"][p]["dunkel"] = dunkel
    if toene: d["teile"][p].setdefault("toene", {}).update(toene)
    json.dump(d, open(f, "w"), indent=1)
cfg("kit", "alles", {"*": [1, .45, 1], "red": [.52, .25, 1], "gun": [.72, .2, 1], "steel": [.7, .3, 1], "stripe": [.55, .25, 1], "rubber": [.95, .22, 1], "extra": [.97, .5, 1], "lamp_unten": .22}, {"rubber": [[.24, .25, .275], [.15, .155, .17], [.33, .34, .365]]})
cfg("garrison-1", "raum", {"*": [1, .3, 1], "red": [.55, .25, 1], "gun": [.62, .15, 1], "black": [.7, .15, 1], "steel": [.62, .25, 1], "stripe": [.45, .25, 1], "screen": [1, 1, .25], "lamp": [1, 1, .3], "extra": [1, .3, 1]}, {"extra": [[.205, .215, .165], [.13, .14, .105], [.275, .285, .22]], "rubber": [[.36, .365, .29], [.24, .245, .19], [.45, .455, .37]]})
cfg("lab-3-civilian", "raum", {"*": [1, .3, 1], "red": [.50, .25, 1], "gun": [.66, .2, 1], "black": [.7, .2, 1], "steel": [.62, .25, 1], "stripe": [.62, .25, 1], "extra": [.42, .3, 1], "screen": [1, 1, .22], "lamp": [1, 1, .22]})
