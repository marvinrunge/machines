"""third round: bolts no longer cut off, slanting stripes on the ramp, plates closer at the corners, stouter aerials; and a check of the way the leaves take"""
D = "C:/Projekte/machines/renders/hd-parts/bau-bunker/"


def tausch(f, *paare):
    s = open(D + f, encoding="utf8", newline="").read()
    for a, b, n in paare: assert s.count(a) == n, (f, a, s.count(a)); s = s.replace(a, b)
    open(D + f, "w", encoding="utf8", newline="").write(s)


tausch("vorn/modell.py", ("k.stripe = ((.75, .65, .001), .62)", "k.stripe = ((1, 1, 1), .62)", 1), ("k.stripe = ((.001, 1, 1), .55); w =", "w =", 1), ("F, *_ = FRONT(1); e = edge(9.)", "F, *_ = FRONT(1); e = edge(9.09)", 1))
tausch("wand/modell.py", ("reihen(k, F, edge(9.5),", "reihen(k, F, edge(9.59),", 1), ("reihen(k, F, edge(9.),", "reihen(k, F, edge(9.09),", 1))
tausch("dach/modell.py", ("h=.08, gap=.05, bolts=.09, bolt_in=.42, low=False)", "h=.08, gap=.05, bolts=.09, bolt_in=.42)", 1), (".065, \"steel\"", ".09, \"steel\"", 1), ("face(k, [(x0 - g", "leib(k, [(x0 - g", 1))
tausch("innen/modell.py", ("h=.08, mat=\"gun\"", "h=.05, mat=\"gun\"", 2))
bad = 0
for i in range(101):
    t = i / 100
    for y, z in ((4.35, .06), (3.70, 6.56)):
        Y, Z = y + 4.25 * t, z - 2.7 * t
        if Z > 0: d = min(9 - .27 * Z - Y, 9 - .27 * Z - 7.15); bad = min(bad, d)
print("leaf outside the walls by at most", round(-bad, 3), "| open: inner edge at", 4.25 + .015)
