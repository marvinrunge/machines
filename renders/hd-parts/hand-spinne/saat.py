"""Chooses the seed of the paint's clouds that leaves the yellow plates and the shoulders cleanest, then paints: lackiere.py has no word for a seed.  blender -b -P saat.py"""
import sys, numpy as np; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from lack import lack, noise
W = "C:/Projekte/machines/renders/hd-parts/hand-spinne/"
for t, tex, unit in (("rumpf", "l7-spinne-hand", .27), ("bein", "l7-spinne-leg-hand", .19)):
    z = np.load(W + t + "/bau/karten.npz"); I = z["id"].astype(int).ravel(); P = z["p"].reshape(-1, 3).astype(np.float32); Pc = z["piece"].ravel().astype(np.float32); r = np.random.default_rng(0); a = r.choice(np.where(I >= 0)[0], 40000, False); y = np.where(I == 3)[0]
    if t == "rumpf": g = np.load(W + "rumpf/bau/karten2.npz")["gruppe"].ravel(); y = y[g[y] == 1]; q = P[y]; brow = y[(q[:, 0] > .35) & (q[:, 2] > .8) & (q[:, 2] < 1.15)]; o = np.where((I == 0) & (g == 1) & (P[:, 2] > .8) & (P[:, 2] < 1.15))[0]; sets = [(brow, 2.), (y, 1.), (o, 1.)]
    else: sets = [(y, 1.)]
    sets = [(r.choice(s, min(len(s), 6000), False), w) for s, w in sets]; best = []
    for sd in range(0, 40):
        def f(X): warp = np.stack([noise(X, 1.1 / unit, 21 + k + sd, oct=2) for k in range(3)], 1) - .5; return noise(X + warp * 1.1 * unit, .95 / unit, 1 + sd, oct=5), noise(X + warp * .8 * unit, 2.4 / unit, 5 + sd, oct=4)
        A = f(P[a]); pc = np.arange(0, 101, 4); ev = lambda v, i: np.interp(v, np.percentile(A[i], pc), np.linspace(0, 1, 26)); s = 0
        for i_, w in sets: c, p = f(P[i_]); v = .5 * (ev(c, 0) - .5) + .42 * (ev(p, 1) - .5) + .30 * (Pc[i_] - .5) + .1; s += w * (v < -.10).mean()
        best.append((s, sd))
    best.sort(); print("RESULT seed", t, [(round(float(s), 3), d) for s, d in best[:3]], "was", [round(float(s), 3) for s, d in best if d == 0]); lack(tex, W + t + "/bau", unit=unit, seed=best[0][1], zutaten=True)
