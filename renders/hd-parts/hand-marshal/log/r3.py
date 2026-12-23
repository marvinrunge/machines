D = "C:/Projekte/machines/renders/hd-parts/hand-marshal/"


def go(f, L):
    s = open(D + f, encoding="utf8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf8").write(s)


fr = "    crown(k, (.93, 0, .92), (.66, 0, 3.36), (0, 1, 0), (1, 0, 0), .60, .24, \"yellow\")\n"
go("rumpf/modell.py", [
    (fr, ""), ("the crown: front and back blades, the blocks", "the crown: the back blades, the blocks"),
    ("    k.group(\"klingen\")      # the side blades wear a colour each, as the Commander 5's antennae\n", "    k.group(\"klingen\")      # the side blades wear a colour each, as the Commander 5's antennae; the front one stands here so that its wear is not mirrored\n" + fr),
    ("(.15, s, 0), (-1, 0, 0), .46, .20", "(-.12, s, 0), (-1, 0, 0), .46, .20"),
    ("        # the socket a weapon hangs on\n", "        # the shoulder between chest and hood, so that nothing is open beside the neck\n        k.hull([(x, s * y, z) for x in (-1.20, .34) for y, z in ((1.22, .0), (1.22, .70), (1.86, .83), (1.86, -.24))], \"black\", wh=.02); k.mid = mid\n        # the socket a weapon hangs on\n"),
    ("24, \"gun\", steps=15)", "24, \"gun\", steps=17)"),
])
go("duese/modell.py", [("(.27, .54, .33), (.10, .14, -.50)]", "(.27, .54, .25), (.10, .14, -.50)]"), ("n_ = V((0, .055, .09))", "n_ = V((0, .040, .055))")])
