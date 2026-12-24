"""klein.py: packs the baked maps of my own rooms (karten*.npz) smaller, read as before"""
import glob, os, numpy as np
for f in glob.glob("C:/Projekte/machines/renders/hd-parts/innen/*/*/bau/karten*.npz"):
    a = os.path.getsize(f); z = np.load(f); d = {k: z[k] for k in z.files}; z.close()
    if sum(v.nbytes for v in d.values()) > a * 1.2: continue
    np.savez_compressed(f[:-4] + "_neu.npz", **d); os.replace(f[:-4] + "_neu.npz", f); print(f[56:], a // 10**6, "->", os.path.getsize(f) // 10**6, flush=True)
