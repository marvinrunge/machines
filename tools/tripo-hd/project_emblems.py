"""Lays a piece's kept emblem plates of the original (ksymb_b, gnt2l1_b ...) onto the surface of its new mesh, where
the new mesh would hide them: each plate vertex is moved along the plate's outward normal to the new surface's
outermost point there, plus a small gap (user 2026-12-20 on the Knight 4's hover pods: "kannst du das wappen noch
drauf projezieren?"). Run after fit_piece.py, which puts the plates back where the original had them.
    python project_emblems.py <built.json> <node>[,<node>...] [--gap 0.015] [--only <texture name part>]      (Blender's Python: numpy)"""
import json, re, sys
import numpy as np

args = sys.argv[1:]
gap = float(args[args.index("--gap") + 1]) if "--gap" in args else 0.015
path, names = args[0], args[1].split(",")
model = json.load(open(path))
only = args[args.index("--only") + 1] if "--only" in args else ""
EMBLEM = re.compile(r"(logo\d(_b)?|gnt2l\d_b|bal4l\d_b|ksymb_b)\.bmp$")


def hits(origins, direction, tri):
    """Distance along `direction` from each origin to the first triangle it meets (inf where none)."""
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    e1, e2 = b - a, c - a
    p = np.cross(direction, e2)
    det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-9
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    out = np.full(len(origins), np.inf)
    for k, o in enumerate(origins):
        s = o - a
        u = (s * p).sum(1) * inv
        q = np.cross(s, e1)
        v = (direction * q).sum(1) * inv
        t = (e2 * q).sum(1) * inv
        good = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
        if good.any():
            out[k] = t[good].min()
    return out


for node in model["rig"]["nodes"]:
    if node["name"] not in names:
        continue
    meshes = [p for p in node["parts"] if not EMBLEM.search(p["texture"] or "")]
    tri = np.concatenate([np.array(p["positions"]).reshape(-1, 3)[np.array(p["indices"]).reshape(-1, 3)] for p in meshes])
    centre = tri.reshape(-1, 3).mean(0)
    for plate in node["parts"]:
        if not EMBLEM.search(plate["texture"] or "") or only not in plate["texture"]:
            continue
        P = np.array(plate["positions"]).reshape(-1, 3)
        T = P[np.array(plate["indices"]).reshape(-1, 3)]
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).sum(0)
        n /= np.linalg.norm(n)
        if np.dot(n, P.mean(0) - centre) < 0:
            n = -n
        far = 10.0
        d = hits(P + n * far, -n, tri)  # from outside inwards: the first surface met is the outermost
        moved = np.isfinite(d)
        P[moved] = P[moved] + n * (far - d[moved] + gap)[:, None]
        plate["positions"] = [round(float(x), 5) for x in P.ravel()]
        print(f"{node['name']} {plate['texture'].split('/')[-1]}: {int(moved.sum())} of {len(P)} vertices onto the surface, "
              f"out by {np.round((far - d[moved]).mean(), 3) if moved.any() else 0} m")
json.dump(model, open(path, "w"), separators=(",", ":"))
