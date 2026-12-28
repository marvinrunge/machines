f = "C:/Projekte/machines/renders/hd-parts/innen/kit/alles/modell.py"; s = open(f, encoding="utf8").read()
neu = '''def tor_und_schilder(k):
    """the frame round every shut gate (its black plane at x = 0, 3.3 to each side, 4.5 high), the grey plate with a disc, the lit gauge of the military labs"""
    k.group("portal", mirror=True); a, h, w = 3.30, 4.49, .46; Q = lambda y, z, x: V((x, y, z)); ring = lambda x, o: [Q(a + o, -.03, x), Q(a + o, h + o, x), Q(-.1, h + o, x)]
    for i in range(2): k.loft([[ring(-.6, w)[j], ring(.09, w)[j], ring(.16, w - .09)[j], ring(.16, .05)[j], ring(-.12, .0)[j]] for j in (i, i + 1)], "red", cap0=False, cap1=False, hide=(4,), wh=.03)
    N = Frame((.16, 0, 0), (0, 1, 0), UP, (1, 0, 0)); k.rect(N, a + .10, a + .32, .25, 1.45, .025, "stripe", low=False, h0=-.02, wh=.012)
    for z in (1.75, 2.9, 4.1): bolt(k, N, a + .21, z, .05, 0)
    for y in (.0, 1.1, 2.2): bolt(k, N, y, h + .21, .05, 0)
    k.group("scheibe"); F = WALL; k.rect(F, -.8, .8, -.8, .8, .08, "gun", cut=.10, wh=.03); X = Frame((.08, 0, 0), (0, 1, 0), UP, (1, 0, 0)); C = lambda r, z: [X(r * 1.12 * math.cos(math.tau * i / 24), r * .9 * math.sin(math.tau * i / 24), z) for i in range(24)]; k.loft([C(.40, -.02), C(.38, .06), C(.27, .06), C(.24, .0)], "steel", cap0=False, cap1=False, low=False, wh=.012); k.loft([C(.25, -.05), C(.25, .012)], "black", cap0=False, low=False, wh=.004)
    for y in (-.62, .62):
        for z in (-.62, .62): bolt(k, F, y, z, .045, .08)
    k.group("anzeige"); k.rect(F, -.42, .42, -.95, .95, .07, "gun", cut=.12, wh=.02); X = Frame((.07, 0, 0), (0, 1, 0), UP, (1, 0, 0))
    for z, hh in ((.60, .22), (-.62, .19)): rahmen(k, X, -.26, .26, z - hh, z + hh, .07, .05, "steel", low=False, wh=.02); k.rect(X, -.26, .26, z - hh, z + hh, .03, "screen", cut=.09, low=False, wh=.03, h0=-.01)
    k.tube(X(0, -.36, .03), X(0, .32, .03), .035, "steel", low=False, wh=.005)
    for z in (-.14, .08): k.tube(X(-.27, z, .03), X(.27, z, .03), .035, "steel", low=False, wh=.005)


def build(k):'''
assert s.count("def build(k):") == 1; s = s.replace("def build(k):", neu).replace("traeger(k)\n\n\nmain", "traeger(k); tor_und_schilder(k)\n\n\nmain"); assert s.count("tor_und_schilder(k)") == 2; open(f, "w", encoding="utf8").write(s)
