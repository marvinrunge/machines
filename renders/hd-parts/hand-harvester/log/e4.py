import re
def sub(f, L):
    s = open(f, encoding="utf8").read()
    for a, b in L: assert s.count(a) >= 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(f, "w", encoding="utf8").write(s)
sub("hteile.py", [("\n\nclass Hull:", '''

def rost(k, F, a0, a1, b0, b1, n, h=.032, mat="steel"):
    """bars before a dark field, flat enough for the maps alone"""
    k.rect(F, a0, a1, b0, b1, .008, "hole", low=False, wh=.002); p = (b1 - b0) / n
    for i in range(n): b = b0 + p * (i + .5); k.rect(F, a0 + p * .1, a1 - p * .1, b - p * .27, b + p * .27, h, mat, h0=0, low=False, wh=min(.008, p * .12))


class Hull:''')])
sub("wrumpf/modell.py", [("import Hull, hose", "import Hull, hose, rost"),
 ('T.slats(k, B.Frame(F.o + F.n * .055, F.u, F.v, F.n), -.12, .12, -.08, .08, 3, h=.03, mat="steel", low=False)', 'rost(k, B.Frame(F.o + F.n * .064, F.u, F.v, F.n), -.125, .125, -.085, .085, 3)'),
 ('T.slats(k, F, -.22, .22, -.12, .12, 3, h=.035, mat="steel", low=False)', 'rost(k, F, -.22, .22, -.12, .12, 3)'),
 ('.06, 1.30), .050, "yellow", inset=.004, wh=.010, low=False)', '.06, 1.30), .045, "yellow", inset=.004, wh=.010)'), ('1.40, 2.90), .045, "gun", inset=.004, wh=.010, low=False)', '1.36, 2.90), .040, "gun", inset=.004, wh=.010)')])
sub("wleib/modell.py", [('PL + .010, "black"', 'PL + .005, "black"'), ('PL + .026, "yellow"', 'PL + .014, "yellow"'), ('PL + .03, "gun", da=3.5', 'PL + .014, "gun", da=3.5'), ('Q(t, a, PL + .035), .032', 'Q(t, a, PL + .024), .032'), ('Q(t, a, PL + .10)', 'Q(t, a, PL + .085)'),
 ('TE - .03, 0 + d, 180 - d, PL, "red")', 'TE - .03, 0 + d, 180 - d, PL, "gun")'), ('R(t, h, n) for t, h in L]', 'R(t, h + .012, n) for t, h in L]'),
 ('main("aggressor-6-assassin-abdomen-hand", "hand-harvester/wleib", build, edge=.030, ao=.34)', '# as grunt_kit.main, with a longer reach: the round skin stands further from the flat faces of the game\'s mesh\nk = B.Kit("aggressor-6-assassin-abdomen-hand", W + "hand-harvester/wleib/bau/"); k.mid = V((XC, 0, ZC)); build(k); k.run(int(sys.argv[sys.argv.index("--") + 1]), ext=.085, dist=.17, ao=.34, edge=.030)')])
s = open("wbein/modell.py", encoding="utf8").read()
s = s.replace("        for s in (1, -1):      # halves, so that the lower edge can point down the leg\n            f = []\n", "        f = []\n        for s in (1, -1):      # halves, so that the lower edge can point down the leg\n").replace('            k.skin(f, .042,', '        k.skin(f, .042,')
i = s.index("SH = "); j = s.index("\n", i); T = eval(s[i + 5:j]); s = s[:i] + "SH = " + repr([(a, b, round(c * .88, 3), round(d * .88, 3), e, round(f * .88, 3), g) for a, b, c, d, e, f, g in T]) + s[j:]
open("wbein/modell.py", "w", encoding="utf8").write(s)
