src = open("C:/Projekte/machines/renders/hd-parts/hand-commander7/log/p1.py", encoding="utf8").read(); exec(src[:src.index("\ns = open(D")])
go("rumpf/modell.py", [
    ('"black", wl=.03, wh=.04)\n    mid', '"black", wh=.04)\n    mid'),
    ('k.loft(r, "black", wl=.02, wh=.030)', 'k.loft(r, "black", wh=.030)'),
    ('"gun", cap0=False, wl=.02, wh=.03)\n    for b0', '"gun", cap0=False, wh=.03)\n    for b0'),
    ('wrap(k, lo, hi, (5, 6, 7), .035, "gun", inset=.02, wh=.018)', 'wrap(k, lo, hi, (5, 6, 7), .035, "gun", inset=.02, wh=.018, low=False)'),
    ('k.rect(O, a, b, -.58, .60, .060, "stripe", wh=.014)', 'k.rect(O, a, b, -.58, .60, .060, "stripe", wh=.014, low=False)'),
    ('k.rect(O, -.58, .58, b0, b1, .060, "red", wh=.014)', 'k.rect(O, -.58, .58, b0, b1, .060, "red", wh=.014, low=False)'),
    ('r0, "gun", n=12, r2=r1, cap0=False, wh=.02)', 'r0, "gun", n=10, r2=r1, cap0=False, wh=.02)'),
    ('"gun", cap1=False, wl=.025, wh=.035)', '"gun", cap1=False, wh=.035)'),
    ('range(n), .045, "red", inset=0, wh=.018)', 'range(n), .045, "red", inset=0, wh=.018, low=False)'),
    ('"gun", n=7, steps=14)', '"gun", n=6, steps=11)'),
])
go("schurze/modell.py", [
    ('def rings(L, n=16)', 'def rings(L, n=14)'), ('hide=range(16)', 'hide=range(14)'),
    ('P(2.28, -2.62, .56, .11)], "black", wh=.022)', 'P(2.28, -2.62, .56, .11)], "black", cap0=False, wh=.022)'),
    ('(-.72, .02)], .050, "stripe", wh=.014)', '(-.72, .02)], .050, "stripe", wh=.014, low=False)'),
    ('k.loft(L, "black", wl=.02, wh=.03)', 'k.loft(L, "black", cap1=False, wh=.03)'),
    ('range(8), .030, "gun", inset=0, wh=.014)', 'range(8), .030, "gun", inset=0, wh=.014, low=False)'),
    ('"gun", wl=.02, wh=.03); k.mid = V((X, Y, -.6))', '"gun", wh=.03); k.mid = V((X, Y, -.6))'),
])
go("autos/modell.py", [('for g in ((4, 5, 6), (3,), (7,)): wrap(k, lo, hi, g, .04, "red", inset=.012, wh=.018)', 'for g in ((4, 5, 6), (3,), (7,)): wrap(k, lo, hi, g, .04, "red", inset=.012, wh=.018, low=len(g) > 1)')])
go("setzen.py", [('if n["name"] == "r_gun" or n["parent"] == g: P +=', 'if n["parent"] == g: P +=')])
