D = "C:/Projekte/machines/renders/hd-parts/hand-marshal/"


def go(f, L):
    s = open(D + f, encoding="utf8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf8").write(s)


go("mkit.py", [("(-.10, 2.55, 1.47)", "(-.10, 2.55, 1.53)")]); go("setzen.py", [("(-.10, 2.55, 1.47)", "(-.10, 2.55, 1.53)")])
go("rumpf/modell.py", [
    ("[(-1.02, s * 1.02, .66), (-1.45, s * .92, 3.00), (-3.15, s * 2.78, 2.85), (-1.38, s * 2.78, .76)]", "[(-1.02, s * 1.02, .66), (-1.30, s * .95, 3.30), (-3.20, s * 1.30, 3.00), (-1.38, s * 1.92, .70)]"),
    ("[(-1.34, s * 2.20, .72), (-2.05, s * 2.30, .80), (-2.05, s * .95, .55), (-1.38, s * .56, .56)]", "[(-1.34, s * 2.90, .62), (-2.35, s * 2.60, .20), (-2.45, s * .90, .20), (-1.38, s * .56, .36)]"),
    ("its hoses to the hoods\"\"\"", "its hoses to the hoods. They keep out of the lane behind the collars (y over 1.85, z over 1.35): a weapon up there reaches far back and recoils up to 1.5 m\"\"\""),
])
