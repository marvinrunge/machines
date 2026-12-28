import re
f = "C:/Projekte/machines/renders/hd-parts/hand-colossus/wanne/modell.py"; s = open(f, encoding="utf8").read()


def r(a, b, n=1):      # everything that is only in the maps has to stay below the shell the rays start from (.14)
    global s
    if s.count(a) != n: raise SystemExit(f"{s.count(a)} times: {a}")
    s = s.replace(a, b)


r(".11, \"red\", .03, .03, inset=.03, wh=.045, fold=2.0, low=False)", ".085, \"red\", .03, .03, inset=.03, wh=.045, fold=2.0, low=False)")
r(".11, \"red\", inset=.03, wh=.045, fold=2.0, low=False)", ".085, \"red\", inset=.03, wh=.045, fold=2.0, low=False)")
i = s.index("S.bolts(k, 5"); s = s[:i] + s[i:].replace("h=.165", "h=.125")
r(".125, \"gun\", h0=.05, cut=.06", ".100, \"gun\", h0=.05, cut=.06"); r("F.n * .118", "F.n * .094"); r("3, h=.030)", "3, h=.032)")
r(".17, \"gun\", h0=.03, wh=.02, low=False)", ".125, \"gun\", h0=.03, wh=.02, low=False)"); r(".17, \"steel\", taper=.02, wh=.03, low=False)", ".125, \"steel\", taper=.02, wh=.03, low=False)")
# the twisted root of the shoulder in two steps
r("O(1.7, 1.34), O(.42, 1.22), O(.26, 1.10)]; k.loft(r,", "O(1.7, 1.34), O(.42, 1.22), O(.26, 1.10)]; r.insert(1, at(r[0], r[1], .5)); k.loft(r,")
i = s.index("r.insert(1"); h, t = s[:i], s[i:]
t = t.replace("(r[1][i] + r[1][(i + 1) % 8]", "(r[2][i] + r[2][(i + 1) % 8]", 1).replace(".10 if i in c else .05", ".075 if i in c else .05", 1).replace("((0, .35, .97), (1, .03, .62))", "((1, .08, .94), (2, .03, .62))", 1).replace("at(r[1], r[2], .68), at(r[1], r[2], .97)", "at(r[2], r[3], .68), at(r[2], r[3], .97)", 1)
s = h + t; open(f, "w", encoding="utf8").write(s); print(s.count("((1, .08"), s.count("r[2], r[3], .68"))
