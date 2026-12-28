"""messen.py <building> [zusatz]: mean luminance (linear) and colour of the surfaces named in <building>/flaechen.json {"name": [picture, x0, y0, x1, y1]...}, original against new"""
import json, sys, numpy as np
from pnglesen import lesen
I = "C:/Projekte/machines/renders/hd-parts/innen/"; b = sys.argv[1]; F = json.load(open(I + b + "/flaechen.json")); B = {}
lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
for n, (i, x0, y0, x1, y1) in F.items():
    r = []
    for a in ("alt", "neu"):
        k = f"{a}-{i}"
        if k not in B: B[k] = lesen(I + b + f"/spiel/{k}.png")[..., :3]
        q = lin(B[k][y0:y1, x0:x1].reshape(-1, 3)); r.append((float((q @ [.2126, .7152, .0722]).mean()), np.median(B[k][y0:y1, x0:x1].reshape(-1, 3), 0) * 255))
    print(f"{n:14s} {r[0][0]:.4f} -> {r[1][0]:.4f}  x{r[1][0] / max(r[0][0], 1e-5):5.2f}   {r[0][1].astype(int)} -> {r[1][1].astype(int)}")
