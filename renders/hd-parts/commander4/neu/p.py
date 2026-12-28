f="C:/Projekte/machines/renders/hd-parts/commander4/neu/werferA_farbe.py"; t=open(f,encoding="utf-8").read()
k="c[..., :3] = np.clip(a, 0, 1)"; assert t.count(k)==1
t=t.replace(k,'''# rear louvres: two gunmetal blades in each, as drawn, lit towards their lower edge
rng = np.random.default_rng(3); n = 0; G = rng.random((40, 200))
for f in o.data.polygons:
    X = np.array([o.data.vertices[i].co[:] for i in f.vertices])
    if X[:, 1].min() < .4 or abs(X[:, 0]).max() > .56: continue
    q = np.array([uv[l].uv[:] for l in f.loop_indices]) * (w, h); x0, y0 = np.floor(q.min(0)).astype(int) - 3; x1, y1 = np.ceil(q.max(0)).astype(int) + 3; Q = np.c_[q, np.ones(3)]
    if abs(np.linalg.det(Q)) < 1e-3: continue
    gx, gy = np.meshgrid(np.arange(max(x0, 0), min(x1, w)), np.arange(max(y0, 0), min(y1, h))); P2 = np.stack([gx + .5, gy + .5, np.ones_like(gx)], -1) @ np.linalg.inv(Q)
    d = 2.5 * np.array([np.linalg.norm(q[(i + 1) % 3] - q[(i + 2) % 3]) for i in range(3)]) / abs(np.linalg.det(Q)); m = (P2 > -d).all(-1); p = P2[m] @ X
    dark = a[gy[m], gx[m]].mean(-1) < .22; col = a[gy[m], gx[m]].copy()
    for top, bot in ((.78, .345), (.235, -.205), (-.31, -.75)):
        s = (top - p[:, 2]) / (top - bot) * 2; k = (s > 0) & (s < 2) & (abs(p[:, 0]) < .44) & dark; b = s % 1
        tone = np.interp(b, (0, .12, .8, .93, .97, 1), (.045, .10, .21, .27, .42, .05)); tone *= .85 + .3 * G[(b * 39).astype(int) % 40, ((p[:, 0] + .5) * 199).astype(int) % 200] * (b > .6)
        side = np.clip((.44 - abs(p[:, 0])) / .06, .35, 1); col[k] = (tone * side)[k, None] * (1, .99, 1.03); n += int(k.sum())
    a[gy[m], gx[m]] = col
print("RESULT louvre texels", n)
'''+k); open(f,"w",encoding="utf-8").write(t)
