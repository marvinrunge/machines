src = open("C:/Projekte/machines/renders/hd-parts/hand-commander7/log/p1.py", encoding="utf8").read(); exec(src[:src.index("\ns = open(D")])
go("rumpf/modell.py", [('(-.55, s * 1.95, 3.85), (3.05, s * 2.95, 1.75)', '(-.50, s * 1.78, 3.90), (3.15, s * 2.72, 1.75)')])
go("autos/modell.py", [
    ('a, b = R(-.78, .70, .16, .98), R(.80, .76, .12, 1.04); k.loft([R(-.92, .56, .26, .88)', 'a, b = R(-.78, .62, .16, .98), R(.80, .67, .12, 1.04); k.loft([R(-.92, .50, .26, .88)'),
    ('O = R(.78, .82, .06, 1.10)', 'O = R(.78, .73, .06, 1.10)'), ('k.rect(F, -.70, .70, -.42, .42', 'k.rect(F, -.62, .62, -.42, .42'), ('-.465 + .31 * i', '-.411 + .274 * i'), ('T.slats(k, Bk, -.40, .40', 'T.slats(k, Bk, -.35, .35'),
])
