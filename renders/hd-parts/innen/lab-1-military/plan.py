import random
rnd = random.Random(9); nx, ny = 4, 4; X0, X1, Y0, Y1 = -7.32, 7.86, -7.02, 7.02; sx, sy = (X1 - X0) / nx, (Y1 - Y0) / ny
for i in range(nx):
    for j in range(ny):
        g = "boden_d" if i == 3 and j in (1, 2) else "boden_c" if (i, j) in ((1, 1), (2, 2)) else "boden_b" if j in (0, 3) and i % 2 else "boden_a"; w = 0 if g == "boden_d" else rnd.choice((0, 90, 180, 270))
        P("kit", g, w, (X0 + sx * (i + .5), Y0 + sy * (j + .5), .01), scale=(sx / 3.6, sy / 3.6, 1) if w % 180 == 0 else (sy / 3.6, sx / 3.6, 1))
for g in ("seite", "decke", "hinten", "tor"): P("raum", g)
for x in (-5.61, -3.76, -1.71, .155, 2.295, 4.38, 6.285):
    for s in (1, -1): P("raum", "rippe", 0 if s > 0 else 180, (x, s * 7.02, 0), schnitt=[((0, -s * .23, -.97), -10.9), ((-.42, -s * .21, -.88), -(.93 + 1.086 + 8.8)), ((.42, -s * .21, -.88), -(.93 + 1.086 + 8.8))])
P("kit", "terminal", 0, (-7.15, .165, 0)); P("kit", "portal", 180, (7.74, 0, 0))
for y in (-2.62, 2.62): P("kit", "scheibe", 0, (-7.28, y, 1.05))
P("kit", "anzeige", 0, (-7.27, -3.75, 5.2)); P("kit", "anzeige", 180, (7.76, -4.45, 5.2))
for x, s in ((1.22, 1), (-2.74, 1), (-.78, -1), (3.34, -1)): P("kit", "scheibe", -90 * s, (x, s * 6.99, 2.2))
gross = lambda p: np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2 > .95
behalten("scrn1"); behalten("scrn2_bt", lambda p, n: gross(p)); behalten("logo1_b", lambda p, n: n[0] > .9); behalten("chim1"); behalten("")
for x in (-4.8, 0, 4.8):
    for s in (1, -1): leuchte((x, s * 2.6, 6.85), (0, 0, -1), (0, 1, 0))      # between the ceiling's ridges
