X0, Y = -2.56, -.085
for g in ("seite", "mitte"): P("raum", g, 0, (X0, Y, 0))
P("raum", "tor", 180, (14.57, -.10, 0)); P("kit", "ofen", 0, (X0, -.015, 0))
for s in (1, -1):      # the ribbed walls beside the furnace: slanting back, then along the side to the hall
    a, b = np.array([-2.60, 3.50]), np.array([-5.43, 5.84]); l = np.linalg.norm(b - a); m = (a + b) / 2; w = np.degrees(np.arctan2(-(b - a)[0] * -1, (b - a)[1])); d = (b - a) / l; n = np.array([-d[1], d[0]]); n = n if n[0] > 0 else -n
    P("kit", "rippwand", np.degrees(np.arctan2(n[1] * s, n[0])), (m[0], Y + s * m[1], 0), scale=(1, (l + .22) / 3.6, 1)); P("kit", "rippwand", -90 * s, (-3.94, Y + s * 5.86, 0), scale=(1, 3.2 / 3.6, 1))
    P("kit", "decke_a", 0, (-4.2, Y + s * 4.6, 7.41), scale=(3.4 / 3.6, 2.9 / 3.6, 1)); P("kit", "boden_a", 0, (-4.2, Y + s * 4.6, -.01), scale=(3.4 / 3.6, 2.9 / 3.6, 1)); P("kit", "rippwand", 0, (X0 + .02, Y + s * 6.4, 0), scale=(1, 1.2 / 3.6, 1))
P("kit", "boden_d", 180, (16.05, -.10, .01), scale=(2.96 / 3.6, 6.7 / 3.6, 1))
behalten("logo1_b"); behalten("beeds_b")
