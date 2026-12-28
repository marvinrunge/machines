"""Shrinks the baked maps on disk; everything that reads them reads them as before."""
import glob, os, numpy as np
for f in glob.glob("C:/Projekte/machines/renders/hd-parts/hand-spinne/*/bau/karten*.npz"): z = dict(np.load(f)); a = os.path.getsize(f); np.savez_compressed(f + ".neu.npz", **z); os.replace(f + ".neu.npz", f); print(f[-24:], a >> 20, "->", os.path.getsize(f) >> 20, "MB")
