D = "C:/Projekte/machines/renders/hd-parts/"


def edit(f, L):
    s = open(D + f, encoding="utf8").read()
    for a, b in L:
        if a not in s: raise SystemExit("not found: " + a[:90])
        s = s.replace(a, b)
    open(D + f, "w", encoding="utf8").write(s)


edit("hand-harvester/rumpf/modell.py", [
    ("zt = lambda x: 2.93 - .05 * x", "zt = lambda x: 3.03 - .05 * x"),
    ("r = [o8(.80, -2.02, .84, .30,", "r = [o8(1.00, -2.02, .92, .30,"), ("o8(.50, -1.84, .70, .26, lambda x: zt(x) - .06), o8(.45, -1.80, .66, .24, zt)]", "o8(.76, -1.84, .80, .28, lambda x: zt(x) - .06), o8(.71, -1.80, .76, .26, zt)]"),
    ("V((-.675, 0, zt(-.675)))", "V((-.545, 0, zt(-.545)))"),
    ("k.bolts(B.Frame((.25, 0, zt(.25)), (0, 1, 0), (-1, 0, .05), (0, 0, 1)), [(-.33, 0), (.33, 0)], r=.036, h=.09)", "a, b, c_, d = r[0][0], r[0][1], r[1][1], r[1][0]; k.panel([a.lerp(d, .42), b.lerp(c_, .42), c_.lerp(b, .02), d.lerp(a, .02)], \"red\", inset=.03, h=.055, wh=.020, out=(1, 0, .4))"),
    ("k.loft([C(.60, 2.88, 14), C(.57, 3.12, 14), C(.44, 3.24, 14)], \"gun\", cap0=False, high=False); k.loft([C(.60, 2.88, 42), C(.60, 3.05, 42), C(.56, 3.09, 42), C(.56, 3.13, 42), C(.44, 3.24, 42)]", "k.loft([C(.74, 2.95, 16), C(.72, 3.24, 16), C(.56, 3.38, 16)], \"gun\", cap0=False, high=False); k.loft([C(.74, 2.95, 48), C(.74, 3.16, 48), C(.70, 3.20, 48), C(.70, 3.26, 48), C(.56, 3.38, 48)]"),
    ("k.loft([C(.37, 3.20, 12), C(.37, 3.66, 12), C(.33, 3.70, 12)], \"steel\", cap0=False, high=False); k.loft([C(.37, 3.20, 36), C(.37, 3.34, 36), C(.34, 3.37, 36), C(.34, 3.45, 36), C(.37, 3.48, 36), C(.37, 3.66, 36), C(.34, 3.695, 36)]", "k.loft([C(.52, 3.34, 14), C(.52, 3.63, 14), C(.46, 3.70, 14)], \"steel\", cap0=False, high=False); k.loft([C(.52, 3.34, 42), C(.52, 3.44, 42), C(.49, 3.47, 42), C(.49, 3.53, 42), C(.52, 3.56, 42), C(.52, 3.63, 42), C(.46, 3.695, 42)]"),
    ("disc(k, F, 0, 0, .24, .088,", "disc(k, F, 0, 0, .36, .088,"), ("(.15 * math.cos(t_), .15 * math.sin(t_)) for t_ in (.8, 2.37, 3.94, 5.5)", "(.27 * math.cos(t_), .27 * math.sin(t_)) for t_ in (.8, 2.37, 3.94, 5.5)"),
    ("q = P(1, .66, 3.50); n = fr(1, .66, 3.50).n; p = [(-.90, 2.72, 2.08), (-2.20, 3.35, 3.55), q + n * 1.25 + V((-.55, .10, .75)), q - n * .10]", "q = P(1, .84, 3.50); n = fr(1, .84, 3.50).n; p = [(-.90, 2.72, 2.08), (-.75, 3.25, 3.85), (-2.55, 1.95, 4.05), q - n * .10]"),
    ("hose(k, p, .212, .250, 24, \"gun\")", "hose(k, p, .212, .250, 24, \"gun\", m=16)")])
edit("hand-harvester/kette.py", [
    ("say(*L); L and shutil.copy(L[0], B + f\"hand-{N}-rassen.png\")", "say(*L); s = L[0] + \"@\"; go(\"sheet\", [BL, \"-b\", \"--factory-startup\", \"-P\", H + \"hand-colossus/schild.py\", \"--\", B + f\"hand-{N}-rassen.png\", \"4\", \"900\", s + \"0:0:.5:.467=Rot\", s + \".5:0:1:.467=Blau\", s + \"0:.5:.5:.967=Grün\", s + \".5:.5:1:.967=Gelb\"], \"k.log\")"),
    ("tiles(f\"hand-{N}.png\", 4, 900, V); tiles(f\"hand-{N}-vergleich.png\", 4, 1000, [R + f\"renders/concepts/endgame/{ref}.png\", B + f\"hand-harvester-alt-{n}-35_25.png\", V[0], B + f\"hand-harvester-paar{m}-0_10.png\"])",
     "s = [BL, \"-b\", \"--factory-startup\", \"-P\", H + \"hand-colossus/schild.py\", \"--\"]; nm = N.capitalize(); go(\"sheet\", [*s, B + f\"hand-{N}.png\", \"4\", \"900\", *[f\"{f}={t}\" for f, t in zip(V, (nm + \" – schräg vorn\", \"schräg hinten\", \"vorn\", \"Seite\"))]], \"k.log\")\n        go(\"sheet\", [*s, B + f\"hand-{N}-vergleich.png\", \"4\", \"1000\", R + f\"renders/concepts/endgame/{ref}.png=Zeichnung\", B + f\"hand-harvester-alt-{n}-35_25.png=Original (Wired)\", V[0] + \"=neu gebaut\", B + f\"hand-harvester-paar{m}-0_10.png=neu neben \" + {\"h\": \"Thresher\", \"w\": \"Reaper 3\"}[m]], \"k.log\"); say(\"sheets\", N)")])
edit("hand-colossus/kette.py", [("say(*L); L and shutil.copy(L[0], B + \"hand-colossus-rassen.png\")", "say(*L); s = L[0] + \"@\"; go(\"blatt\", [BL, \"-b\", \"--factory-startup\", \"-P\", D + \"schild.py\", \"--\", B + \"hand-colossus-rassen.png\", \"4\", \"900\", s + \"0:0:.5:.467=Rot\", s + \".5:0:1:.467=Blau\", s + \"0:.5:.5:.967=Grün\", s + \".5:.5:1:.967=Gelb\"], \"k.log\")")])
edit("hand-colossus/schild.py", [("<picture>=<text>...", "<picture>[@x0:y0:x1:y1]=<text>...   (@: a part of it, from the top left)"), ("def load(f, box=None):\n    i =", "def load(f, box=None):\n    f, _, cut = f.partition(\"@\"); i ="),
    ("w, h = i.size\n    if box:", "w, h = i.size\n    if cut: x0, y0, x1, y1 = map(float, cut.split(\":\")); q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); bpy.data.images.remove(i); q = q.reshape(h, w, 4)[::-1][int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)][::-1]; h, w = q.shape[:2]; i = bpy.data.images.new(\"c\", w, h); i.pixels.foreach_set(q.ravel())\n    if box:")])
