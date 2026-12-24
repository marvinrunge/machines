import random
rnd = random.Random(5); Y = -.12; X0, X1 = -16.04, 13.76; Y0, Y1 = -16.58, 16.34; nx, ny = 8, 9; sx, sy = (X1 + .85 - X0) / nx, (Y1 - Y0 + .1) / ny; T = 3.6
for i in range(nx):
    for j in range(ny):
        at = (X0 + sx * (i + .5), Y0 - .05 + sy * (j + .5)); tor_ = i == nx - 1 and 3 <= j <= 5; g = "boden_d" if tor_ else "boden_c" if (i, j) in ((1, 1), (1, 7), (4, 4), (5, 1), (5, 7)) else "boden_b" if (i + 2 * j) % 5 == 0 else "boden_a"; w = 0 if tor_ else rnd.choice((0, 90, 180, 270))
        P("kit", g, w, (*at, .01), flip=not tor_ and rnd.random() < .5, scale=(sx / T, sy / T, 1) if w % 180 == 0 else (sy / T, sx / T, 1)); P("kit", "decke_b" if (i, j) in ((1, 4), (4, 1), (4, 7), (6, 4)) else "decke_a", 0 if j % 2 else 180, (*at, 9.79), scale=(sx / T, sy / T, 1))
for j in (2, 4, 5, 7):
    for i in range(4): P("kit", "traeger", 0, (X0 + 3.72 + 7.44 * i, Y0 - .05 + sy * j, 9.79), scale=(7.44 / 7.4, 1, 1))
P("raum", "hinten", 0, (X0, Y, 0)); P("raum", "seite", -90, (-1.04, Y1, 0)); P("raum", "seite", 90, (-1.04, Y0, 0)); R_ = [((0, 1, 0), Y0 - .06), ((0, -1, 0), -Y1 - .06)]; P("raum", "tor", 180, (X1, -.35, 0), schnitt=R_)
for x in (-5.46, 3.22):
    for w in (0, 180): P("raum", "bogen", w, (x, Y, 0), schnitt=R_)
for w, x, y in ((0, X0, Y0), (90, X1, Y0), (180, X1, Y1), (270, X0, Y1)):
    s, t = (1 if x < 0 else -1), (1 if y < 0 else -1); P("raum", "ecke", w, (x, y, 0)); P("kit", "kuppel", 0, (x + s * 1.08, y + t * 1.08, 7.57)); P("kit", "bogen", 0 if s > 0 else 180, (x + s * .06, y + t * 2.0, 0)); P("kit", "bogen", 90 * t, (x + s * 1.9, y + t * .06, 0))
for y in (-3.3, 0, 3.3): P("kit", "kuppel", 180, (X1 - .09, -.35 + y, 9.0), neig=-90, scale=(.62, .62, .62))
for s in (1, -1): P("kit", "licht", 180, (X1, -.35 + s * 9.65, 3.28), scale=(1, .95, 1)); P("kit", "luefter", -90 * s, (-1.1, Y1 - 1.62 if s > 0 else Y0 + 1.62, 6.02), neig=14)
for y in (-13.9, 13.65): P("kit", "kasten", 0, (X0 + .07, y, 2.2))
behalten("logo1_b"); behalten("")
