import re
D = "C:/Projekte/machines/renders/hd-parts/hand-marshal/"
f = D + "rumpf/modell.py"; s = open(f, encoding="utf8").read()
s, n = re.subn(r"(G\(\d, (?:0|1|\.94), )-\.27\)", r"\1-.34)", s); print("side plates", n)
a = "G(j, 0, -.25), G(j, 0, e), G(j, f, e), G(j, f, -.25)"; assert s.count(a) == 1; s = s.replace(a, a.replace("-.25", "-.32")); open(f, "w", encoding="utf8").write(s)
f = D + "duese/modell.py"; s = open(f, encoding="utf8").read()
for a, b in [("deep(k, Up, -.42, .42, 1.72, 2.28, 5, h=.095,", "deep(k, up(Up, .050), -.42, .42, 1.72, 2.28, 5, h=.050,"), (".15, -.36, -.06, .075, \"steel\"", ".15, -.16, .06, .075, \"steel\"")]:
    assert s.count(a) == 1, a; s = s.replace(a, b)
open(f, "w", encoding="utf8").write(s)
