f = "C:/Projekte/machines/renders/hd-parts/hand-gorilla/bein/modell.py"; s = open(f, encoding="utf8").read()
i = s.index("        p, q, u, w = (V((x.x, s * x.y"); j = s.index("    k.loft([[V((x, y, z)) for x, y in ((1.60, -.62)")
s = s[:i] + '''        p, q, u, w = (V((x.x, s * x.y, x.z)) for x in (a[2], a[3], b[3], b[2])); n = (q - p).cross(w - p).normalized(); n = np.array(n if n.z > 0 else -n); p, q, u, w = (np.array(x) for x in (p, q, u, w))
        def on(e, f): e, f = e[..., None], f[..., None]; o = (p * (1 - e) + w * e) * (1 - f) + (q * (1 - e) + u * e) * f; return o, np.broadcast_to(n, o.shape)      # the slope is twisted: ground and bars are both draped on it; e: towards the tip, f: up to the ridge
        L = np.linspace(0, 1, 13); sheet(k, lambda U, W: on(-.30 + 1.28 * U, .03 + .94 * W), [0, 1], [0, 1], .06, "black", low=False, fine=(L, L), wh=.01)
        for i in range(5):
            e = -.20 + i * .205; sheet(k, lambda U, W: on(e + .110 * U + .17 * W, .10 + .82 * W), [0, 1], [0, 1], .085, "yellow", h0=0, low=False, fine=(L[::3], L), wh=.008)
''' + s[j:]
assert s.count("edge=.050, ao=.45)") == 1; s = s.replace("edge=.050, ao=.45)", "edge=.050, ao=.45, ext=.17, dist=.36)"); open(f, "w", encoding="utf8", newline="\n").write(s)
