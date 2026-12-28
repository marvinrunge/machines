import random
rnd = random.Random(12); nx, ny = 7, 9; X0, X1, Y0, Y1 = -14.46, 14.79, -17.99, 18.31; sx, sy = (X1 - X0) / nx, (Y1 - Y0) / ny; XM, YM = .165, .16; dach = lambda x, y: 6.68 - max(0, abs(y - YM) - 5.98) * .549 - 0 * x
for i in range(nx):
    for j in range(ny):
        x, y = X0 + sx * (i + .5), Y0 + sy * (j + .5); ex, ey = abs(x - XM) - sx / 2 - 8.2, abs(y - YM) - sy / 2 - 5.98
        if ex > 0 and ey > 0 and ex / 6.4 + ey / 12.2 > 1.05: continue
        d = i == 5 and j == 4; g = "boden_d" if d else "boden_c" if (i, j) in ((3, 1), (3, 7), (2, 4), (4, 3)) else "boden_b" if i in (2, 4) and j % 2 else "boden_a"; w = 0 if d else rnd.choice((0, 90, 180, 270))
        P("kit", g, w, (x, y, .01), scale=(sx / 3.6, sy / 3.6, 1) if w % 180 == 0 else (sy / 3.6, sx / 3.6, 1))
for w in (90, -90): P("raum", "schiff", w, (.27, .39 if w > 0 else .39, 0))
for w in (0, 180): P("raum", "fluegel", w, (.25, YM, 0))
P("raum", "west", 0, (-8.07, -.26, 0), schnitt=[((0, 1, 0), -5.82), ((0, -1, 0), -6.14)]); P("raum", "tor", 180, (8.4, .03, 0), schnitt=[((0, 1, 0), -5.82), ((0, -1, 0), -6.14)]); P("kit", "portal", 180, (7.44, .03, 0), scale=(1, .95, 1))
for y in (-7.51, -2.30, 3.53, 8.87): P("raum", "balken", 0, (.27, y, 7.87))
for deg, at in ((90, (-2.665, -15.64, 0)), (90, (2.85, -15.64, 0)), (-90, (-2.575, 16.47, 0)), (-90, (2.945, 16.47, 0))): P("kit", "terminal", deg, at)
for s in (1, -1):      # the grey plates with discs: along the nave between the red ones, on the end slopes
    for u in (2.30, 7.80, -2.30, -7.80): P("kit", "scheibe", 180 if s > 0 else 0, (.27 + s * 5.11, .39 + u, 7.80), scale=(1, 1.0, .98))
    for v in (2.52, -2.52): P("kit", "scheibe", -90 * s, (.27 + v, .39 + s * (10.6 + 1.33 * .797), 8.87 - 1.33 * .604), neig=52.8, scale=(1, 1.02, 1.45))
P("kit", "anzeige", -90, (5.05, 16.36, 3.1), scale=(1, .7, .9)); P("kit", "anzeige", 90, (-4.5, -15.58, 3.1), scale=(1, .7, .9)); P("kit", "kuppel", 0, (6.95, .1, 6.66), scale=(.9, .9, .9)); P("kit", "kuppel", 0, (-6.6, .1, 6.66), scale=(.9, .9, .9))
gross = lambda p: np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2 > .95
behalten("scrn1"); behalten("scrn2_bt", lambda p, n: gross(p)); behalten("logo1_b", lambda p, n: abs(n[1]) > .9); behalten("chim1"); behalten("")
for y in (-9.1, -4.9, .6, 6.2, 10.1): leuchte((.27, y, 8.87), (0, 0, -1), (1, 0, 0))      # in the nave's ceiling, between the beams
