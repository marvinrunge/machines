D = "C:/Projekte/machines/renders/hd-parts/hand-overseer/"


def ed(f, *p):
    s = open(D + f, encoding="utf8").read()
    for a, b in p: assert s.count(a) == 1, (f, s.count(a), a[:80]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf8", newline="\n").write(s)


open(D + "gemein.py", "a", encoding="utf8", newline="\n").write('''

def rotor(k, F, a, b, r, h=.115, blades=9, n=20):
    """a round exhaust: steel ring, broad leaning blades and a hub in the picture maps, no higher than the bake can see"""
    P = lambda q, z: [F(a + math.cos(2 * math.pi * i / n) * q, b + math.sin(2 * math.pi * i / n) * q, z) for i in range(n)]
    k.loft([P(r, -.02), P(r, h * .75), P(r * .94, h), P(r * .82, h), P(r * .80, .03)], "steel", cap0=False, cap1=False, wh=.012); k.loft([P(r * .84, 0), P(r * .84, .034)], "hole", cap0=False, wh=.003)
    for i in range(blades):
        t = 2 * math.pi * i / blades; w = 2 * math.pi / blades * .62; q = [(t, .22), (t + .10, .80), (t + .10 + w, .80), (t + w * .9, .22)]; z = [.066, .070, .040, .040]; L = [F(a + math.cos(u) * v * r, b + math.sin(u) * v * r, y) for (u, v), y in zip(q, z)]; k.loft([[p - F.n * .03 for p in L], L], "steel", low=False, wh=.005)
    k.loft([P(r * .27, 0), P(r * .24, .078)], "gun", cap0=False, low=False, wh=.012)
''')
ed("rumpf2/modell.py", ("T.fan(k, F, 0, z(.60), .37, h=.115, blades=10, n=20)", "rotor(k, F, 0, z(.60), .37)"))
ed("rumpf3/modell.py", ("T.fan(k, F1, 0, 0, .30, h=.12, blades=10, n=18)", "rotor(k, F1, 0, 0, .30, n=18)"),
   ("((.71, .26, -.20), (.655, .26, .86), (-.24, .26, 1.14), (-.70, .26, -.18), (.13, .60, -.20), (.12, .80, .68), (-.13, .60, -.20), (-.14, .80, .68))", "((.70, .26, -.02), (.655, .26, .86), (-.24, .26, 1.14), (-.66, .26, -.02), (.13, .62, -.02), (.12, .80, .68), (-.13, .62, -.02), (-.14, .80, .68))"),
   ("Q([[g(a1, b1, .10), g(b1, a1, .03), g(b1, t, .03)], [g(a1, b1, .10), g(b1, t, .03), g(t, b1, .10)]], .035,", "Q([[g(a1, b1, .10), b1, g(t, b1, .10)], [b1, c1, g(t, b1, .10)]], .035,"),
   ("F = B.Frame((0, s * .70, .24), (1, 0, 0), V((0, s * .20, .88)).normalized(), (0, s, 0))", "F = B.Frame((0, s * .71, .33), (1, 0, 0), V((0, s * .18, .70)).normalized(), (0, s, 0))"),
   ("[(-.125, -.40), (.125, -.40), (.17, .0), (.125, .40), (-.125, .40), (-.17, .0)]", "[(-.125, -.34), (.125, -.34), (.17, .0), (.125, .34), (-.125, .34), (-.17, .0)]"), ("[(-.08, -.33), (.08, -.33), (.115, .0), (.08, .33), (-.08, .33), (-.115, .0)]", "[(-.08, -.28), (.08, -.28), (.115, .0), (.08, .28), (-.08, .28), (-.115, .0)]"),
   ("for i in range(7): v = -.29 + i * .085; w = .105 - abs(i - 3) * .012", "for i in range(6): v = -.24 + i * .085; w = .105 - abs(i - 2.5) * .012"))
