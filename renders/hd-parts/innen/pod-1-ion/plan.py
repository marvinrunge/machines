v = np.array; O = v([-.95, .25]); R0, H0 = 14.3, 4.8
EC = [v(c) for c in ((12.95, -3.45), (12.9, -10.3), (4.15, -14.4), (-5.55, -14.4), (-14.5, -11.0), (-15.25, -1.55), (-15.25, 8.1), (-8.0, 14.5), (1.45, 14.6), (11.0, 13.8), (12.95, 4.45))]      # the bays' corners; the first bay runs from corner 0 to 1, the gate lies between the last and corner 0
for i in range(11):
    a, b = EC[i] - O, EC[(i + 1) % 11] - O; m, h = (a + b) / 2 / R0, (b - a) / 2 / H0; A = np.eye(3); A[:2, 0] = m; A[:2, 1] = h
    for g in ("kuppel", "boden") + (("bucht",) if i < 10 else ()): P("raum", g, at=(*O, 0), matrix=A)
    r = a / R0; q = v([-r[1], r[0]]); q = q / np.linalg.norm(q); A = np.eye(3); A[:2, 0] = r; A[:2, 1] = q; P("raum", "rippe", at=(*O, 0), matrix=A)
# the bars over the pit
RI = [(O + (c - O) * (7.75 / R0)) for c in EC]
for y in np.linspace(-6.0, 6.0, 8) + O[1]:
    x = []
    for a, b in zip(RI, RI[1:] + RI[:1]):
        if (a[1] - y) * (b[1] - y) < 0: x.append(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]))
    P("raum", "stab", 0, ((x[0] + x[1]) / 2, y, .0), scale=((max(x) - min(x)) / 2 + .15, 1, 1))
P("raum", "turm", 0, (-1.2, .56, 0)); P("raum", "tor", 180, (12.93, .47, 0)); P("kit", "portal", 180, (11.13, .295, 0), scale=(1, .955, 1.01))
# one arm for every screen: its middle and direction from the screens themselves
S = {}
for q in alt:
    if (q.get("texture") or "").split("/")[-1].split(".")[0] != "scrn1": continue
    i = np.array(q["indices"]).reshape(-1, 3); p = np.array(q["positions"], float).reshape(-1, 3)
    for t in i: w = p[t]; c = (w.min(0) + w.max(0)) / 2; S.setdefault(tuple(c.round(1)), []).append(w)
for c, w in S.items():
    c = np.concatenate(w); m = (c.min(0) + c.max(0)) / 2; n = np.cross(w[0][1] - w[0][0], w[0][2] - w[0][0]); n[2] = 0; n = n / np.linalg.norm(n); n = n if n[:2] @ (m[:2] - v([-1.2, .56])) > 0 else -n; P("raum", "schirm", float(np.degrees(np.arctan2(n[1], n[0]))), tuple(m))
print("RESULT screens", len(S)); behalten("scrn1"); behalten("chim1", lambda p, n: n[0] < -.9)
for i in (0, 2, 4, 6, 8, 10):      # low in the dome, over every second bay
    a, b = EC[i] - O, EC[(i + 1) % 11] - O; m, h = (a + b) / 2 / R0, (b - a) / 2; t = .15; f = R0 * (.995 - .23 * t); l = v([*h, 0]); w = v([*(m * -.23 * R0), 8.7]); n = np.cross(l, w); n = n if n[:2] @ m < 0 else -n; leuchte((*(O + m * f), 10.32 + 8.7 * t), n, l, "w")
