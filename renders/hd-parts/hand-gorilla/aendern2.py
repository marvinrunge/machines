D = "C:/Projekte/machines/renders/hd-parts/hand-gorilla/"
def edit(f, *pairs):
    s = open(D + f, encoding="utf8").read()
    for a, b in pairs:
        if s.count(a) != 1: print("NOT ONCE", f, s.count(a), a[:70])
        s = s.replace(a, b)
    open(D + f, "w", encoding="utf8", newline="\n").write(s)
edit("rumpf/modell.py",
 ("us = [-1, -.84, -.6, -.34, 0, .34, .6, .84, 1]; vs = [0, .045, .085, .12, .155, .19, .225, .265, .305, .35, .41, .48, .55, .62, .69, .76, .82, .88, .94, 1]",
  "us = [-1, -.84, -.6, -.38, -.18, 0, .18, .38, .6, .84, 1]; vs = [0, .045, .085, .12, .155, .19, .225, .265, .305, .35, .41, .48, .55, .605, .64, .675, .715, .76, .82, .88, .94, 1]"),
 ("S.th(np.abs(Y), .62 + 1.12 * W)", "S.th(np.abs(Y), (.35 + .30 * np.abs(Y)) * (1 - W) + 1.74 * W)"),
 ("[0, .5, 1], .20, \"gun\", h0=0", "[0, .5, 1], .17, \"gun\", h0=0"), (".24, \"hole\", h0=.1, cut=.03", ".21, \"hole\", h0=.1, cut=.03"),
 ("for z in (.76, 1.56)", "for z in (.86, 1.56)"), ("r=.045, h=.24", "r=.045, h=.21"),
 ("build, edge=.055, ao=.50)", "build, edge=.055, ao=.50, ext=.20, dist=.40)"))
edit("arm/modell.py", ("    for i in (5, 3): G, w0, w1, h = face(p, q, i); k.bolts(G, [(0, -h * .80)], r=.05, h=.12)\n", ""))
edit("setzen.py", ("    return mine + P\n", "    for p in mine + P: v = xs(p); v[:, 0] += .06; p[\"positions\"] = [round(float(q), 5) for q in v.ravel()]      # clear of the cheek plate\n    return mine + P\n"))
