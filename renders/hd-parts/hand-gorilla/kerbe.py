import numpy as np
D = np.load("C:/Projekte/machines/renders/hd-parts/hand-gorilla/arm/bau/karten.npz"); p, i, q, n = D["p"][..., :3], D["id"], D["piece"], D["wn"][..., :3]
# hits lying on the hand's front, outer plate and not red, with the red plate all round
import sys
R = i == 0; m = np.zeros_like(R)
for s in (1,): 
    a = sum(np.roll(np.roll(R, dy * 26, 0), dx * 26, 1).astype(int) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy); m = (~R) & (a >= 7) & (i >= 0)
ys, xs = np.nonzero(m); seen = np.zeros(len(ys), bool)
for k in range(len(ys)):
    if seen[k]: continue
    d = (abs(ys - ys[k]) < 30) & (abs(xs - xs[k]) < 30) & ~seen; seen |= d
    if d.sum() > 60: Y, X = ys[d], xs[d]; print(d.sum(), "at", int(X.mean()), int(Y.mean()), "ids", np.unique(i[Y, X]), "pieces", np.unique(np.round(q[Y, X] * 1000))[:4], "p", p[Y, X].mean(0).round(2), "n", n[Y, X].mean(0).round(2))
