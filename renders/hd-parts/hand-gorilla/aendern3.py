D = "C:/Projekte/machines/renders/hd-parts/hand-gorilla/"
def edit(f, *pairs):
    s = open(D + f, encoding="utf8").read()
    for a, b in pairs:
        if s.count(a) != 1: print("NOT ONCE", f, s.count(a), a[:70])
        s = s.replace(a, b)
    open(D + f, "w", encoding="utf8", newline="\n").write(s)
edit("arm/modell.py",
 ("wrap(k, p, q, [5, 0], .08, \"red\", inset=.035, wh=.025); wrap(k, p, q, [2, 3], .08,", "wrap(k, p, q, [5, 0], .14, \"red\", inset=.035, wh=.025); wrap(k, p, q, [2, 3], .14,"),
 ("wrap(k, p, q, [5, 0], .10, \"red\", inset=.045, wh=.03); wrap(k, p, q, [2, 3], .10,", "wrap(k, p, q, [5, 0], .14, \"red\", inset=.045, wh=.03); wrap(k, p, q, [2, 3], .14,"),
 ("[(0, -h * .86), (0, h * .86)], r=.055, h=.14)", "[(0, -h * .86), (0, h * .86)], r=.055, h=.18)"))
edit("rumpf/modell.py", ("s * (.74 + 2.98 * U)", "s * (.74 + 2.66 * U)"), ("(3.5, 3.42), (3.5, 3.70)", "(3.22, 3.36), (3.22, 3.62)"))
edit("bein/modell.py", ("m = [at_(max(-.3, e), .04), at_(e + .115, .04)", "m = [at_(max(-.3, e), .12), at_(e + .115, .12)"))
