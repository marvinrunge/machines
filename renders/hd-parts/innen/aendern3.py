def r(a, b, n=1):
    global s
    if s.count(a) < n: print("MISSING", f, a[:80], s.count(a))
    s = s.replace(a, b)
f = "garrison-1/raum/modell.py"; s = open(f).read(); r("c - .27, c + .27, .06, \"steel\"", "c - .27, c + .27, .06, \"gun\""); open(f, "w").write(s)
f = "lab-3-civilian/raum/modell.py"; s = open(f).read(); r("(16.44, 7.95, .02)", "(16.505, 7.95, -.03)"); r("(6.2, 21.05, .02)", "(6.2, 21.133, -.03)"); r("(16.44, .02)", "(16.44, -.03)"); r("(21.15, .02)", "(21.15, -.03)"); r("(21.05, .02)", "(21.05, -.03)"); r("(21.08, .02)", "(21.08, -.03)")
i = s.index("    # ceiling: red"); j = s.index("    feld(k, F, a, b, y1, h)"); t = s[i:j]; print(t.count("bolts=.075)"), "ceiling plates"); t = t.replace("bolts=.075)", "bolts=.075, low=False)").replace("F(L, h), F(0, h)], DOWN)", "F(L, h), F(0, h)], DOWN, \"gun\", share=1.)"); s = s[:i] + t + s[j:]; open(f, "w").write(s)
f = "lab-3-civilian/plan.py"; s = open(f).read(); r("P(\"raum\", \"army\", w + 90, (0, Y, 0))", "P(\"raum\", \"army\", w + 90, (0, Y, 0), schnitt=[((0, 1., 0), -21.23) if w else ((0, -1., 0), -20.99)])"); open(f, "w").write(s)
