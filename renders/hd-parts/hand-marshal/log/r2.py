D = "C:/Projekte/machines/renders/hd-parts/hand-marshal/"


def go(f, L):
    s = open(D + f, encoding="utf8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf8").write(s)


s = open(D + "mkit.py", encoding="utf8").read()
if "def up(" not in s: open(D + "mkit.py", "a", encoding="utf8").write('''

def up(F, h): return B.Frame(F.o + F.n * h, F.u, F.v, F.n)      # the same frame on top of a plate, so that a vent's dark floor lies above the paint
''')
go("rumpf/modell.py", [
    ("deep(k, Sl, -.30, .30, -.19, .19, 5, h=.105, w=.045,", "deep(k, up(Sl, .058), -.36, .36, -.19, .19, 6, h=.050, w=.045,"),
    ("T.slats(k, Fb, -.10, .62, -.44, .10, 4, h=.12, mat=\"steel\", low=False, frame=\"gun\", w=.06)", "T.slats(k, up(Fb, .050), -.14, .66, -.46, .12, 4, h=.075, mat=\"steel\", low=False, frame=\"gun\", w=.06)"),
    ("deep(k, F, -.26, .26, -.40, .10, 5, h=.085, w=.045, low=False)", "deep(k, up(F, .050), -.26, .26, -.42, .12, 5, h=.045, w=.045, low=False)"),
    ("T.slats(k, Bk, *sorted((s * .98, s * 1.44)), -.30, .30, 5, h=.10, mat=\"gun\", low=False)", "T.slats(k, up(Bk, .045), *sorted((s * .98, s * 1.44)), -.30, .30, 5, h=.060, mat=\"steel\", low=False)"),
    ("grate(k, FA, s * .655, .0, .315, .56)", "grate(k, up(FA, .030), s * .650, .0, .355, .60)"),
    ("        hood(k, s); k.mid = mid", "        k.skin([[V(F0 if s > 0 else m(F0, -1)).lerp(m(F3, s), .10), m(F1, s), m(F3, s)], [m(F1, s), m(F2, s), m(F3, s)]], .045, \"red\", inset=.045, wh=.020); hood(k, s); k.mid = mid"),
    ("-.98, s * 2.78, 1.33)], .135, .172, 26, \"rubber\", steps=11, bands=(.33, .67))", "-.98, s * 2.78, 1.33)], .132, .185, 24, \"gun\", steps=15)"),
    (".092, .120, 18, \"rubber\", n=7, steps=8)", ".090, .130, 18, \"gun\", n=7, steps=9)"),
    ("for j in range(6)], \"black\", wl=.022, wh=.030, cap0=False)", "for j in range(6)], \"black\", wh=.026, cap0=False)"),
    ("\"black\", cap1=False, wl=.025, wh=.035); k.loft([R(-1.52", "\"black\", cap1=False, wh=.030); k.loft([R(-1.52"),
    ("(-1.36, -1.16)], \"black\", wl=.02, wh=.03)", "(-1.36, -1.16)], \"black\", wh=.026)"),
])
s = open(D + "rumpf/modell.py", encoding="utf8").read(); assert s.count("-.27") == 6, s.count("-.27"); s = s.replace("1, -.27)", "1, -.34)").replace("0, -.27)", "0, -.34)").replace(".94, -.27)", ".94, -.34)"); s = s.replace("G(j, 0, -.25), G(j, 0, e), G(j, f, e), G(j, f, -.25)", "G(j, 0, -.32), G(j, 0, e), G(j, f, e), G(j, f, -.32)"); open(D + "rumpf/modell.py", "w", encoding="utf8").write(s)
go("duese/modell.py", [
    ("deep(k, Up, -.42, .42, 1.72, 2.28, 5, h=.095,", "deep(k, up(Up, .050), -.42, .42, 1.72, 2.28, 5, h=.050,"),
    (".15, -.36, -.06, .075, \"steel\"", ".15, -.16, .06, .075, \"steel\""),
])
