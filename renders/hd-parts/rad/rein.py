"""After every "bau": texels at the rim of an unwrapped piece are only partly covered, so the kit's maps hold a fraction of the paint's number there and read steel as red, gun as lamp (red
flecks, glowing lines). Such texels take everything from their nearest whole neighbour. Plain Python:  rein.py <folder/piece>...  (folder holding bau/karten.npz, below renders/hd-parts; run before "lack")"""
import sys, numpy as np
D = "C:/Projekte/machines/renders/hd-parts/"
for t in sys.argv[1:]:
    f = D + t + "/bau/karten.npz"; z = dict(np.load(f))
    if "rein" in z: print(t, "already clean"); continue
    I = z["id"].astype(int); k = z["piece"].astype(np.float64) * 101; r = np.rint(k).astype(int); ok = (I >= 0) & (np.abs(k - r) < .07); key = np.where(ok, I * 200 + r, -1)
    sq = ok & (np.roll(key, -1, 0) == key) & (np.roll(key, -1, 1) == key) & (np.roll(np.roll(key, -1, 0), -1, 1) == key); ok &= sq | np.roll(sq, 1, 0) | np.roll(sq, 1, 1) | np.roll(np.roll(sq, 1, 0), 1, 1)      # whole paint lies at least two texels wide
    s = I.shape[0]; src = np.arange(s * s).reshape(s, s); have = ok.copy(); todo = (I >= 0) & ~ok; n0 = int(todo.sum())
    for _ in range(12):
        for a in (0, 1):
            for d in (1, -1): h = np.roll(have, d, a); g = todo & ~have & h; src[g] = np.roll(src, d, a)[g]; have = have | g
    was = {i: int((I == i).sum()) for i in (0, 6)}
    for c in ("id", "piece", "n", "p", "wn", "ao", "ed"): q = z[c]; z[c] = q.reshape(s * s, *q.shape[2:])[src.ravel()].reshape(q.shape)
    I = z["id"]; np.savez(f, rein=np.array(1), **z); print("RESULT clean", t, "mended", n0, "left", int((todo & ~have).sum()), "red", was[0], "->", int((I == 0).sum()), "lamp", was[6], "->", int((I == 6).sum()))
