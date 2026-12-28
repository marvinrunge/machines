import random
rnd = random.Random(4); nx, ny = 5, 4; X0, X1, Y0, Y1 = -9.05, 9.12, -7.78, 7.82; sx, sy = (X1 - X0) / nx, (Y1 - Y0) / ny
for i in range(nx):
    for j in range(ny):
        g = "boden_d" if i == 3 and j in (1, 2) else "boden_c" if (i, j) == (1, 1) or (i, j) == (2, 3) else "boden_b" if (i + 2 * j) % 5 == 1 else "boden_a"; w = 0 if g == "boden_d" else rnd.choice((0, 90, 180, 270))
        P("kit", g, w, (X0 + sx * (i + .5), Y0 + sy * (j + .5), .01), scale=(sx / 3.6, sy / 3.6, 1) if w % 180 == 0 else (sy / 3.6, sx / 3.6, 1))
for g in ("hinten", "seite", "vorn", "schraege"): P("raum", g, 0, (0, .02, 0))
for x in (-8.24, -7.46, -6.76, -5.97, -5.21): P("raum", "rohr", 0, (x, .02, 7.78))
P("kit", "terminal", 0, (-7.73, -.02, 0)); P("kit", "portal", 180, (6.84, .02, 0))
gross = lambda p: np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2 > .95
behalten("scrn1"); behalten("scrn2_bt", lambda p, n: gross(p)); behalten("logo1_b", lambda p, n: n[0] > .9); behalten("chim1"); behalten("")
for s in (1, -1): leuchte((-3.925, s * 6.2, 7.67), (-2.02, 0, -3.03), (0, 1, 0))      # on the back part's rising ceiling
