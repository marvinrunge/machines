import json
def r(a, b):
    global s
    if a not in s: print("MISSING", f, a[:80])
    s = s.replace(a, b)
f = "kit/alles/modell.py"; s = open(f).read(); r("for z, m in ((0, 1), (.42, 1), (.62, .80))]", "for z, m in ((0, 1), (.62, .82))]"); open(f, "w").write(s)
f = "garrison-1/raum/modell.py"; s = open(f).read(); r("c - .09, c + .09, .085", "c - .13, c + .13, .085"); open(f, "w").write(s)
f = "lab-3-civilian/raum/modell.py"; s = open(f).read()
r("n = 14; R =", "n = 10; R ="); r("n=6, bend=.7, seg=2, cap", "n=5, bend=.75, seg=1, cap"); r("mat=\"rubber\" if i == 1 else \"gun\"", "mat=\"gun\"")
r("k.rect(F, x - .42, x + .42, y1 + .25, h - .30, .06, \"black\", cut=.08, low=False, wh=.02, h0=.0); k.rect(F, x - .09, x + .09, y1 + .40, h - .45, .09, \"lamp\", low=False, wh=.02, h0=.05)", "k.rect(F, x - .42, x + .42, y1 + .22, h - .27, .07, \"black\", cut=.08, low=False, wh=.02, h0=.0); k.rect(F, x - .15, x + .15, y1 + .40, h - .45, .10, \"lamp\", low=False, wh=.02, h0=.05)")
r("int(2 * w / .30)", "int(2 * w / .44)"); r("y - .11, y + .11, zb + .10, zm - .06, .06, \"extra\"", "y - .18, y + .18, zb + .08, zm - .05, .06, \"black\""); r("y - .065, y + .065, zb + .20, zb + .24 + (zm - zb - .42) * u", "y - .10, y + .10, zb + .18, zb + .30 + (zm - zb - .48) * u")
r("for i in range(5): v = zm + .16 + (zt - zm - .62) * i / 4;", "for i in range(4): v = zm + .18 + (zt - zm - .72) * i / 3;"); r("v, v + .07, .065, \"screen\"", "v, v + .13, .065, \"screen\""); r("zt - .24, zt - .10, .09, \"lamp\"", "zt - .27, zt - .09, .09, \"lamp\""); open(f, "w").write(s)
f = "lab-3-civilian/plan.py"; s = open(f).read(); r("/ 2 > .75", "/ 2 > .95"); open(f, "w").write(s)
f = "weiss.py"; s = open(f).read(); r("tex, bau = sys.argv[sys.argv.index(\"--\") + 1:];", "tex, bau, *ab = sys.argv[sys.argv.index(\"--\") + 1:];"); r("I = np.load(bau + \"/karten.npz\")[\"id\"]; w = I == 6;", "z = np.load(bau + \"/karten.npz\"); I = z[\"id\"]; w = I == 6; w = w & (z[\"p\"][..., 2] > float(ab[0])) if ab else w;"); open(f, "w").write(s)
f = "lauf.py"; s = open(f).read(); r("elif k == \"weiss\": lauf([*B, I + \"weiss.py\", \"--\", E[\"teile\"][v][\"textur\"], D + v + \"/bau\"],", "elif k == \"weiss\": v, _, z = v.partition(\",\"); lauf([*B, I + \"weiss.py\", \"--\", E[\"teile\"][v][\"textur\"], D + v + \"/bau\", *([z] if z else [])],"); open(f, "w").write(s)
f = "spiel.py"; s = open(f).read(); r("for i, (x, y, tx, ty, t) in", "for i, (d, t, w) in"); r("\"MACHINES_SCREENSHOT_STAND\": f\"{X + x},{Y + y},{X + tx},{Y + ty}\", \"MACHINES_SCREENSHOT_LOOK\": str(t)", "\"MACHINES_SCREENSHOT_DOOR\": str(-d), \"MACHINES_SCREENSHOT_LOOK\": f\"{t},{w}\""); r("[[x, y, towards x, towards y, tilt], ...] in the building's metres", "[[metres behind the door, tilt, turn], ...]"); open(f, "w").write(s)
for b, q in (("garrison-1", [[4, 2, 0], [26, 2, 165], [16, 2, 90]]), ("lab-3-civilian", [[5, 3, 0], [18.7, 3, 90], [29, 0, 40], [22, 2, 180]])): d = json.load(open(b + "/bau.json")); d["spiel"] = q; json.dump(d, open(b + "/bau.json", "w"), indent=1)
