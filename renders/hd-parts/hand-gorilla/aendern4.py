D = "C:/Projekte/machines/renders/hd-parts/hand-gorilla/"
def edit(f, *pairs):
    s = open(D + f, encoding="utf8").read()
    for a, b in pairs:
        if s.count(a) != 1: print("NOT ONCE", f, s.count(a), a[:70])
        s = s.replace(a, b)
    open(D + f, "w", encoding="utf8", newline="\n").write(s)
edit("arm/modell.py", ("F.n * .03, F.u, F.v, F.n), 0, 0, .98", "F.n * .095, F.u, F.v, F.n), 0, 0, .98"), ("F.n * .03, F.u, F.v, F.n), 0, .12, .86", "F.n * .085, F.u, F.v, F.n), 0, .12, .86"), ("F.n * .02, F.u, F.v, F.n), 0, -.02, .95", "F.n * .075, F.u, F.v, F.n), 0, -.02, .95"))
edit("bein/modell.py", ("[[x - n * .04 for x in m], [x + n * .035 for x in m]]", "[[x - n * .08 for x in m], [x + n * .10 for x in m]]"))
