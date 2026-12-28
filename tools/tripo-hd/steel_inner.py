"""Paints the plain black parts of a built model's node as dark steel (user 2026-12-20 on the Knight 4's black collar
under the head: "was ist das für ein komischer schwarzer innenkasten? ... mit einer schöneren textur versehen").
The original game left these parts untextured and black; in the HD look they read as a hole. This makes a small
tiling texture of dark gunmetal plates (seams, bevels, rivets, scratches and brown grime, a normal map from the same
heights) once, under classic/meshy/textures/<name>/, and lays it on every untextured black part of the named nodes
with box-projected UVs (each triangle takes the plane it faces most, one tile per --tile metres).
    blender -b --factory-startup -P steel_inner.py -- <classic> <id> <node>[,<node>...] [--name dark-steel] [--tile 1.2]
The same for every race: nothing in it is red. Run flat_parts.py afterwards. Run again after fit_piece.py, which
writes the nodes' parts afresh."""
import json, os, sys
import numpy as np
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
opt = {args[i][2:]: args[i + 1] for i in range(len(args) - 1) if args[i].startswith("--")}
plain = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or not args[i - 1].startswith("--"))]
classic, model_id, nodes = plain[0], plain[1], plain[2].split(",")
name, tile = opt.get("name", "dark-steel"), float(opt.get("tile", 1.2))
classic = os.path.abspath(classic)
folder = os.path.join(classic, "meshy", "textures", name)
N = 1024
rng = np.random.default_rng(7)


def save(rgb, file, colour):
    """Writes an N x N RGB array (0..1, row 0 at the top) as a PNG through Blender."""
    img = bpy.data.images.new(os.path.basename(file), N, N, alpha=False)
    if not colour:
        img.colorspace_settings.name = "Non-Color"  # before the pixels, or the map comes out empty
    rgba = np.concatenate([rgb, np.ones((N, N, 1), np.float32)], -1)[::-1]
    img.pixels[:] = rgba.astype(np.float32).ravel()
    img.filepath_raw, img.file_format = file, "PNG"
    img.save()


def noise(octaves, base):
    """Tiling value noise: random grids blown up with wrap-around bilinear steps, summed over octaves."""
    out = np.zeros((N, N), np.float32)
    for k in range(octaves):
        cells = base * 2 ** k
        g = rng.random((cells, cells)).astype(np.float32)
        x = np.arange(N) * cells / N
        i0 = x.astype(int)
        f = (x - i0)[None, :]
        f = f * f * (3 - 2 * f)
        i1 = (i0 + 1) % cells
        rows = g[:, i0] * (1 - f) + g[:, i1] * f
        fy = f.T
        out += (rows[i0, :] * (1 - fy) + rows[i1, :] * fy) / 2 ** k
    return out / out.max()


if not os.path.exists(os.path.join(folder, "albedo.png")):
    os.makedirs(folder, exist_ok=True)
    y, x = np.mgrid[0:N, 0:N]
    height = np.ones((N, N), np.float32)
    # plates: a 2 x 2 grid, the lower right one split again, seams 6 px wide with a 10 px bevel
    def seam(coord, at, width=6, bevel=10):
        d = np.abs(((coord - at + N // 2) % N) - N // 2).astype(np.float32)
        return np.clip((d - width / 2) / bevel, 0, 1)
    h = np.minimum(seam(x, 0), seam(y, 0))
    h = np.minimum(h, seam(x, N // 2))
    h = np.minimum(h, np.where(x < N // 2, seam(y, N // 2), 1))
    h = np.minimum(h, np.where((x > N // 2) & (y > N // 2), seam(y, 3 * N // 4), 1))
    height *= 0.35 + 0.65 * h
    # vent slats on the upper left plate
    slats = (x > 90) & (x < 420) & (y > 300) & (y < 450)
    height[slats] *= 0.55 + 0.45 * (np.sin((y[slats] - 300) / 150 * np.pi * 7) > 0)
    # rivets along the seams
    for cx in range(40, N, 128):
        for cy in (28, N // 2 + 28, N // 2 - 28, N - 28):
            r = np.hypot(x - cx, y - cy)
            height = np.maximum(height, np.where(r < 9, 1.25 - (r / 9) ** 2 * 0.25, 0))
    big, fine = noise(4, 4), noise(3, 32)
    tone = 0.085 + 0.05 * big + 0.02 * fine
    albedo = np.stack([tone * 0.96, tone, tone * 1.07], -1)  # a cool gunmetal
    grime = np.clip((noise(4, 3) - 0.55) * 2.5, 0, 1)[..., None]
    albedo = albedo * (1 - 0.45 * grime) + np.array([0.09, 0.06, 0.035]) * 0.45 * grime
    # worn edges: bare steel where the plates bevel, broken up by noise
    edge = np.clip((h < 0.98) & (h > 0.3), 0, 1).astype(np.float32) * np.clip((fine - 0.45) * 4, 0, 1)
    scratches = np.clip((noise(2, 64) - 0.8) * 6, 0, 1) * 0.6
    bare = np.clip(edge + scratches, 0, 1)[..., None]
    albedo = albedo * (1 - bare) + np.array([0.36, 0.36, 0.38]) * bare
    albedo *= (0.55 + 0.45 * np.clip(height, 0, 1))[..., None]  # seams and slats darker
    save(np.clip(albedo, 0, 1) ** (1 / 2.2), os.path.join(folder, "albedo.png"), False)  # already gamma-encoded
    hh = height + 0.04 * fine
    dx = (np.roll(hh, -1, 1) - np.roll(hh, 1, 1)) * 2.5
    dy = (np.roll(hh, -1, 0) - np.roll(hh, 1, 0)) * 2.5
    n = np.stack([-dx, dy, np.ones_like(dx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    save(n * 0.5 + 0.5, os.path.join(folder, "normal.png"), False)
    occl = 0.6 + 0.4 * np.clip(height, 0, 1)
    rough = 0.62 + 0.2 * grime[..., 0] - 0.2 * bare[..., 0]
    metal = 0.55 + 0.4 * bare[..., 0]
    save(np.stack([occl, rough, metal], -1).clip(0, 1), os.path.join(folder, "orm.png"), False)
    print("written", folder)

path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
rel = "meshy/textures/" + name + "/"
for node in model["rig"]["nodes"]:
    if node["name"] not in nodes:
        continue
    for part in node["parts"]:
        if part.get("texture") or part.get("maps") or max(part["diffuse"][:3]) > 0.15:
            continue
        P = np.array(part["positions"], np.float32).reshape(-1, 3)
        idx = np.array(part["indices"]).reshape(-1, 3)
        if len(np.unique(idx)) != idx.size:  # unweld, so that every triangle has its own UVs
            P = P[idx.ravel()]
            for key in ("normals",):
                part[key] = np.array(part[key]).reshape(-1, 3)[idx.ravel()].ravel().tolist()
            if "ao" in part:
                part["ao"] = np.array(part["ao"])[idx.ravel()].tolist()
            idx = np.arange(len(P)).reshape(-1, 3)
            part["positions"] = P.ravel().tolist()
            part["indices"] = idx.ravel().tolist()
        T = P[idx]
        fn = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]))
        axis = fn.argmax(1)
        uv = np.zeros((len(P), 2), np.float32)
        for a in range(3):
            pick = idx[axis == a].ravel()
            u, v = [k for k in range(3) if k != a]
            uv[pick] = P[pick][:, [u, v]] / tile
        part["uvs"] = np.round(uv, 5).ravel().tolist()
        part["diffuse"] = [1, 1, 1, 1]
        part["maps"] = {"albedo": rel + "albedo.png", "orm": rel + "orm.png", "normal": rel + "normal.png"}
        print(f"{node['name']}: {len(idx)} triangles as dark steel")
json.dump(model, open(path, "w"), separators=(",", ":"))
