import random
exec(open(D + "form.py", encoding="utf8").read()); O = (-.1, .6, 0); rnd = random.Random(21); v = np.array
for sx in (1, -1):
    for sy in (1, -1): P("raum", "nord", 0, O, scale=(sx, sy, 1)); P("raum", "grotte", 0, O, scale=(sx, sy, 1))
P("raum", "west", 0, O); P("raum", "ost", 0, O)
# floor: whole tiles where the hall or a cave is
nx, ny = 12, 12; X0, X1, Y0, Y1 = -21.0, 20.8, -20.6, 21.8; sx, sy = (X1 - X0) / nx, (Y1 - Y0) / ny
for i in range(nx):
    for j in range(ny):
        x, y = X0 + sx * (i + .5), Y0 + sy * (j + .5); u, w = abs(x + .1), abs(y - .6); halle = (u < 13.8 + sx / 2 and w < 7.5 + sy / 2) or (w < 14.5 + sy / 2 and u < 14 and w < 11 + sy / 2 + u * .55); hoehle = np.hypot(u - 13.8, w - 14.4) < 7.1 + sx * .45
        if not (halle or hoehle): continue
        d = i == 9 and j in (5, 6); g = "boden_d" if d else "boden_c" if (i, j) in ((4, 4), (4, 7), (7, 3), (7, 8)) else "boden_b" if j in (3, 8) and i % 2 else "boden_a"; q = 0 if d else rnd.choice((0, 90, 180, 270)); P("kit", g, q, (x, y, .12), scale=(sx / 3.6, sy / 3.6, 1) if q % 180 == 0 else (sy / 3.6, sx / 3.6, 1))
# columns, cut off just behind the vault
def ebene(a, b, c): a, b, c = map(v, (a, b, c)); n = np.cross(b - a, c - a); n = n / np.linalg.norm(n); n = n if n[2] < 0 else -n; return n, float(n @ a)
TEILE = [(FN, PN, AN), (FN, QN, PN), (PN, AN, BB), (PN, PQ, BB), (PQ, BB, AE), (PQ, PE, AE), (S(PE), PE, AE), (AN, BB, TB), (AN, TB, TN), (AE, BB, TE), (BB, TB, TE)]; TEILE += [tuple(W(p) for p in t) for t in TEILE[:4]] + [(FW, W(PQ), AW), (W(PQ), AW, W(BB)), (AW, W(BB), TW), (W(BB), W(TB), TW), (W(AN), W(BB), W(TB)), (W(AN), W(TB), TN)]
def drin(p, t):
    a, b, c = (v(q[:2]) for q in t); k = lambda o, e, f: (e[0] - o[0]) * (f[1] - o[1]) - (e[1] - o[1]) * (f[0] - o[0]); s = [k(a, b, p), k(b, c, p), k(c, a, p)]; return min(s) >= -1e-6 or max(s) <= 1e-6
def saeule(x, y, halb=()):
    u, w = x - O[0], abs(y - O[1]); sg = 1 if y > O[1] else -1; c = [ebene(*t) for t in TEILE if drin((u, w), t)]; n, d = min(c, key=lambda e: (e[1] - e[0][0] * u - e[0][1] * w) / e[0][2]); z = (d - n[0] * u - n[1] * w) / n[2]; m = v([n[0], n[1] * sg, n[2]]); print("RESULT column", round(x, 1), round(y, 1), "high", round(float(z), 1)); P("raum", "saeule", 0, (x, y, .12), schnitt=[*halb, (m, float(m @ v([O[0], O[1], .22])) + d)])
for y in (-8.39, 9.52):
    for x in (-10.76, -5.88, 7.03, 11.88): saeule(x, y)
    for s in (1, -1): x = -.05; O_ = O; saeule(x + s * .02, y, halb=[((s, 0, 0), s * x)])
# the rail between them
def rohr(x0, y0, x1, y1): l = np.hypot(x1 - x0, y1 - y0); P("raum", "rohr", np.degrees(np.arctan2(y1 - y0, x1 - x0)), ((x0 + x1) / 2, (y0 + y1) / 2, 1.5), scale=(l / 5, 1, 1))
for y in (-8.39, 9.52):
    c = [-10.76, -5.88, -.05, 7.03, 11.88]
    for a, b in zip(c, c[1:]): rohr(a, y, b, y)
rohr(-10.76, -8.39, -10.76, -3.2); rohr(-10.76, 4.4, -10.76, 9.52); rohr(11.88, -8.39, 11.88, -4.0); rohr(11.88, 9.52, 11.88, 5.2); rohr(11.8, -4.0, 12.5, -4.0); rohr(11.8, 5.2, 12.5, 5.2)
for x, y, w in ((-6.03, 12.19, 30), (11.26, 14.46, 30), (-12.94, 16.68, 30), (-14.66, -12.38, 20), (-13.05, -9.08, -20), (10.61, 17.21, -20), (-15.85, 16.24, 0), (8.71, -12.97, -5)): P("raum", "kiste", w, (x, y, .13))
# furnace and gate
Y = .675; P("kit", "ofen", 0, (-10.03, Y, 0))
for s in (1, -1):
    a, b = v([-10.05, 3.50]), v([-14.24, 5.92]); l = np.linalg.norm(b - a); m = (a + b) / 2; P("kit", "rippwand", np.degrees(np.arctan2(s * 4.19, 2.42)), (m[0], .60 + s * m[1], 0), scale=(1, (l + .22) / 3.6, 1))
P("kit", "portal", 180, (12.3, .46, .1), scale=(1, 1.01, .985)); behalten("", lambda p, n: p[:, 0].min() > 12 and np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2 > 5)
def feldlampe(a, b, c, w=(1, 1, 1)):      # on a flat piece of the vault, level
    a, b, c = (v(q, float) for q in (a, b, c)); m = (a * w[0] + b * w[1] + c * w[2]) / sum(w); n = np.cross(b - a, c - a); n = n if n[2] < 0 else -n; leuchte(m + v(O), n, np.cross(n, (0, 0, 1)), "w")
for sx in (1, -1):
    for sy in (1, -1): feldlampe(*[(p[0] * sx, p[1] * sy, p[2]) for p in (PN, AN, BB)])
feldlampe(S(PE), PE, AE)
