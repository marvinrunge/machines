import random
rnd = random.Random(8); Y = -.13; n = 12; s = 42.3 / n; T = 3.6; q = s / T; roof = lambda x, y: 7.9 - .7695 * (abs(x) - 6.2) - .6015 * (abs(y) - 7.95)      # the dark roofs between the arms, their height; x, y from the middle
for i in range(n):
    for j in range(n):
        x, y = -21.15 + s * (i + .5), -21.15 + s * (j + .5)
        if abs(x) - s / 2 > 6.2 and abs(y) - s / 2 > 7.95 and roof(abs(x) - s / 2, abs(y) - s / 2) < 0: continue
        d = 0 if x > 0 and abs(y) < 5.4 and i == 9 else None; g = "boden_d" if d is not None else "boden_c" if (i in (5, 6) and j in (2, 9)) or (j in (5, 6) and i in (2, 8)) else "boden_b" if (i + 2 * j) % 5 == 0 else "boden_a"; w = d if d is not None else rnd.choice((0, 90, 180, 270)); P("kit", g, w, (x, y + Y, .01), flip=d is None and rnd.random() < .5, scale=(q, q, 1))
for w in (0, 180): P("raum", "armx", w, (0, Y, 0)); P("raum", "army", w + 90, (0, Y, 0), schnitt=[((0, 1., 0), -21.23) if w else ((0, -1., 0), -20.99)]); P("raum", "kern", w, (0, Y, 0)); P("raum", "zwickel", w, (0, Y, 0)); P("raum", "zwickel", w, (0, Y, 0), flip=True)
P("raum", "west", 0, (-21.15, Y, 0)); P("raum", "nord", 90, (0, Y - 21.07, 0)); P("raum", "nord", -90, (0, Y + 21.07, 0)); P("raum", "tor", 180, (21.18, .175, 0))
for a in (1, -1):
    for b in (1, -1):
        dach = [((-.7695 * a, -.6015 * b, -1.), -(7.9 + .7695 * 6.2 + .6015 * 7.95) - .6015 * b * Y + .06)]
        for x, y in ((6.55, 8.36), (6.55, 11.4), (6.55, 14.45), (6.55, 17.5), (9.17, 8.36), (12.22, 8.36), (15.3, 8.36)): P("kit", "pfeiler", 0, (a * x, b * y + Y, 0), schnitt=dach)
for deg, at in ((-90, (-.075, 18.45, 0)), (90, (-.05, -18.75, 0)), (90, (-17.18, -7.03, 0)), (-90, (-17.27, 6.78, 0))): P("kit", "terminal", deg, at)
gross = lambda p: np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2 > .95; schief = lambda p: p[:, 0].max() < -10 and p[:, 1].min() > 0      # the one terminal that stood .12 m inside its wall
for name, wahl in (("scrn1", lambda p, n: True), ("scrn2_bt", lambda p, n: gross(p)), ("logo1_b", lambda p, n: abs(n[1]) > .9)): behalten(name, lambda p, n: wahl(p, n) and not schief(p)); behalten(name, lambda p, n: wahl(p, n) and schief(p), dz=(0, -.12, 0))
behalten("chim1")
