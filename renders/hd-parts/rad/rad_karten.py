"""The shared wheel (rad.py) in the finish of the other pieces: its maps in the kit's words -> radlack/bau/karten.npz, karten2.npz.   python rad_karten.py"""
import os, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"; out = H + "radlack/bau/"; os.makedirs(out, exist_ok=True); z = np.load(H + "rad/karten.npz"); m = np.load(H + "rad/rad.npz")
I = z["id"].astype(int); s = I.shape[0]; to = {0: 7, 1: 7, 2: 2, 3: 3, 4: 1, 5: 0, 6: 8}; Id = np.full_like(I, -1)      # rubber, lugs, steel, yellow, dark, red, bolt
for a, b in to.items(): Id[I == a] = b
# which way every texel looks and which piece it is on, drawn triangle by triangle into the unwrap
W = np.zeros((s, s, 3), np.float32); W[..., 1] = 1; N = m["n"].reshape(-1, 3, 3); U = m["uv"].reshape(-1, 3, 2) * [1, -1] + [0, 1]
for t, k in zip(U * s - .5, N):
    lo, hi = np.floor(t.min(0)).astype(int) - 1, np.ceil(t.max(0)).astype(int) + 2; lo = np.maximum(lo, 0); hi = np.minimum(hi, s); d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
    if abs(d) < 1e-9 or (hi <= lo).any(): continue
    x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])); b = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; c = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; q = (b > -.02) & (c > -.02) & (b + c < 1.02)
    W[y[q], x[q]] = (1 - b - c)[q, None] * k[0] + b[q, None] * k[1] + c[q, None] * k[2]
# the dished rim, the tread: a tone each, not one for every lug, since the lugs share a quarter of the picture
Pc = np.array([.45, .55, .5, .5, .4, .6, .5, 0])[np.where(I < 0, 7, I)]
np.savez(out + "karten.npz", stripe=np.array([1, 0, 0, 1.]), id=Id.astype(np.int8), piece=Pc.astype(np.float16), n=z["n"], p=z["p"], wn=W.astype(np.float16), ao=z["ao"], ed=z["ed"])
e = np.degrees(np.arccos(np.clip(1 - z["ed"].astype(np.float32), -1, 1))) / 45; np.savez(out + "karten2.npz", kante=np.clip(e, 0, 1.5).astype(np.float16), ao=z["ao"], gruppe=np.zeros((s, s), np.int8), reach=.03)
print("RESULT wheel", {k: int((Id == k).sum()) for k in np.unique(Id)})
