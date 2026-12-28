"""arme.py: out of arm/bau/upper.npz and lower.npz the four real arms, their far joints moved to the pivots of the rig (in the arm's own size, y towards the outside). Texture and unwrap stay the same."""
import numpy as np
D = "C:/Projekte/machines/renders/hd-parts/hand-behemoth/arm/bau/"; S = 1.315
UP = {"4r": (3.469, .147, -.056), "4l": (3.501, -.075, -.146), "5l": (4.598 / S, .004 / S, -.149 / S), "5r": (4.574 / S, .472 / S, -.232 / S)}
LO = {"4r": (2.977, .027, -.024), "4l": (2.953, .079, .072), "5l": (3.94 / S, .042 / S, .175 / S), "5r": (3.845 / S, .047 / S, -.031 / S)}
for name, W, EX, x0, x1 in (("upper", UP, 3.487, .60, 3.05), ("lower", LO, 2.965, .50, 2.62)):
    z = np.load(D + name + ".npz")
    for k, t in W.items():
        p = z["p"].copy(); f = np.clip((p[:, 0] - x0) / (x1 - x0), 0, 1)[:, None]; p += f * (np.array(t) - [EX, 0, 0]); np.savez(D + name + k + ".npz", p=p, n=z["n"], uv=z["uv"])
