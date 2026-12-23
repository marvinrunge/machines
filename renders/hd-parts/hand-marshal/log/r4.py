D = "C:/Projekte/machines/renders/hd-parts/hand-marshal/"


def go(f, L):
    s = open(D + f, encoding="utf8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf8").write(s)


go("mkit.py", [("FAMILY = \"hand-marshal/\";", "TOP = (-.10, 2.55, 1.47)      # the roof mount's collar on each hood: middle and upper edge; the machine's left one carries the weapon (setzen.py)\nFAMILY = \"hand-marshal/\";")])
go("rumpf/modell.py", [
    ("    for x in (-1.0, -.35, .30): k.rect(U,", "    for x in (-1.0, .40): k.rect(U,"),
    ("    # the vent in the slope, bolts\n", """    # the closed collar a weapon stands on: the pipes run into it from both sides
    x, y, z = TOP; k.tube((x, s * y, 1.28), (x, s * y, z), .43, "gun", n=8, cap0=False, wh=.022); A = B.Frame((x, s * y, z), (1, 0, 0), (0, 1, 0), (0, 0, 1)); ring8 = lambda r: [(r * math.cos((i + .5) * math.pi / 4), r * math.sin((i + .5) * math.pi / 4)) for i in range(8)]
    k.plate(A, ring8(.36), .022, "steel", h0=-.01, wh=.010, low=False); k.plate(A, ring8(.29), .034, "red", h0=-.01, wh=.012, low=False); k.bolts(A, ring8(.325)[::2], r=.018, h=.030); [k.rect(A, -.16, .16, b, b + .05, .044, "gun", wh=.008, low=False) for b in (-.11, -.025, .06)]
    # the vent in the slope, bolts
"""),
    ("[(-1.02, s * 1.02, .66), (-1.30, s * .92, 2.60), (-1.22, s * 2.78, 2.90), (-.98, s * 2.78, 1.33)]", "[(-1.02, s * 1.02, .66), (-1.45, s * .92, 3.00), (-3.15, s * 2.78, 2.85), (-1.38, s * 2.78, .76)]"),
])
go("setzen.py", [
    ("        elif q == \"fplat\":", "        elif q == \"gun\": n[\"transform\"][9:] = [TOP[0] * K, -TOP[1] * K, TOP[2] * K]      # the roof mount: Wired has it inside the head, here it is the collar on the left hood\n        elif q == \"fplat\":"),
    ("K = 1.25\n", "K = 1.25; TOP = (-.10, 2.55, 1.47)      # as in mkit.py\n"),
])
