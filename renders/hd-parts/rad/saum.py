"""How many texels at the rims hold a mixed paint number (see rein.py): share of the painted area, per piece. Reads only."""
import glob, sys, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"
for f in sorted(glob.glob(H + "hand-*/*/bau/karten.npz") + glob.glob(H + "grunt[123]/bau/karten.npz") + glob.glob(H + "*bolter/bau/karten.npz")):
    try: z = np.load(f); I = z["id"]; k = z["piece"].astype(float) * 101
    except Exception as e: print("skip", f[len(H):], type(e).__name__); continue
    bad = (I >= 0) & (abs(k - np.rint(k)) >= .07); print(f[len(H):-15].ljust(34), I.shape[0], "clean" if "rein" in z else "%.2f %%" % (100 * bad.sum() / max(1, (I >= 0).sum())))
