"""The Commander 5's two copied pieces are never built again: their glowing fields are set in the maps. Nozzle: the six louvres in the lower inner corner of the front; hull: the two slatted fields under the chest."""
import numpy as np, os
H = "C:/Projekte/machines/renders/hd-parts/hand-commander/"
for t, was, pick in (("duese5", 3, lambda P: (P[..., 0] > .85) & (P[..., 2] < -.95)), ("rumpf5", 4, lambda P: (P[..., 0] > .9) & (P[..., 2] < -.45))):
    f = H + t + "/bau/karten.npz"; z = dict(np.load(f)); m = (z["id"] == was) & pick(z["p"].astype(np.float32)); z["id"][m] = 6; np.savez(f + ".neu.npz", **z); os.replace(f + ".neu.npz", f); print(t, "to lamp", int(m.sum()), "lamp now", int((z["id"] == 6).sum()))
