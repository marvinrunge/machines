"""New colours for a finished piece without touching its mesh, its UVs or its relief (user 2026-12-17 on the Reaper 3:
"zu überladen mit rot", more of the second colour and black): the piece is drawn from six sides in its bare colour map,
Gemini repaints that sheet, and the repaint is laid back onto the same map, texel by texel, from the views that see it.
    blender -b --factory-startup --python-exit-code 1 -P repaint_views.py -- sheet <piece.glb> <albedo | flat:1024> <out sheet.png>
    blender -b --factory-startup --python-exit-code 1 -P repaint_views.py -- lay <piece.glb> <albedo> <repaint.png> <out albedo.png|jpg> [<normal> <orm>]
The sheet is 3 x 2 square cells: the views along +x, +y, -x / -y, from above, from below (the GLB's frame in Blender).
<piece.glb> may be <built export.json>#<texture folder>, for a piece built straight into the export.
A texel takes the views facing it, weighed by how squarely they do; what no view sees keeps its old colour."""
import os, sys
import bpy
import numpy as np

mode, glb, albedo, *rest = sys.argv[sys.argv.index("--") + 1:]
CELL, MARGIN = 1600, 0.05
VIEWS = [(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


def load(path):
    image = bpy.data.images.load(os.path.abspath(path))
    w, h = image.size
    return np.array(image.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy()  # top row first


def save(path, px):
    h, w = px.shape[:2]
    image = bpy.data.images.new("out", w, h)
    image.pixels[:] = np.dstack([px[::-1], np.ones((h, w), np.float32)]).astype(np.float32).ravel()
    image.filepath_raw = os.path.abspath(path)
    image.file_format = "PNG" if path.endswith(".png") else "JPEG"
    image.save() if path.endswith(".png") else image.save(quality=94)


def sample(px, x, y):
    h, w = px.shape[:2]
    x, y = np.clip(x - 0.5, 0, w - 1.001), np.clip(y - 0.5, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    fx, fy = (x - i)[:, None], (y - j)[:, None]
    return (px[j, i] * (1 - fx) + px[j, i + 1] * fx) * (1 - fy) + (px[j + 1, i] * (1 - fx) + px[j + 1, i + 1] * fx) * fy


def raster(corners, w, h, grow=0.0):
    """Per triangle (corners in pixels): its pixels and their barycentric weights; grow takes in a rim of so many pixels."""
    for t, c in enumerate(corners):
        a = (c[1, 0] - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[2, 0] - c[0, 0]) * (c[1, 1] - c[0, 1])
        if abs(a) < 1e-9:
            continue
        x0, x1 = int(max(0, np.floor(c[:, 0].min() - grow))), int(min(w, np.ceil(c[:, 0].max() + grow) + 1))
        y0, y1 = int(max(0, np.floor(c[:, 1].min() - grow))), int(min(h, np.ceil(c[:, 1].max() + grow) + 1))
        if x1 <= x0 or y1 <= y0:
            continue
        y, x = np.mgrid[y0:y1, x0:x1]
        px, py = x + 0.5, y + 0.5
        b1 = ((px - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[2, 0] - c[0, 0]) * (py - c[0, 1])) / a
        b2 = ((c[1, 0] - c[0, 0]) * (py - c[0, 1]) - (px - c[0, 0]) * (c[1, 1] - c[0, 1])) / a
        b = np.stack([1 - b1 - b2, b1, b2], -1)
        edges = np.array([np.hypot(*(c[(k + 2) % 3] - c[(k + 1) % 3])) for k in range(3)])
        slack = grow * edges / abs(a) + 1e-6
        inside = (b >= -slack).all(-1)
        if inside.any():
            yield t, y[inside], x[inside], b[inside]


bpy.ops.wm.read_factory_settings(use_empty=True)
tris, uvs = [], []
if ".json#" in glb:  # <built export>#<texture folder>: the parts wearing it, each in its node's own frame (z up too)
    import json
    path, folder = glb.split("#")
    for node in json.load(open(path, encoding="utf-8"))["rig"]["nodes"]:
        for part in node.get("parts") or []:
            if f"/{folder}/" in (part.get("maps") or {}).get("albedo", ""):
                tris += list(np.array(part["positions"]).reshape(-1, 3, 3))
                uvs += list(np.array(part["uvs"]).reshape(-1, 3, 2) * [1, -1] + [0, 1])
else:
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb))
for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    o.data.calc_loop_triangles()
    co = np.array([o.matrix_world @ v.co for v in o.data.vertices])
    uv = np.array([d.uv[:] for d in o.data.uv_layers[0].data])
    for t in o.data.loop_triangles:
        tris.append(co[list(t.vertices)])
        uvs.append(uv[list(t.loops)])
tris, uvs = np.array(tris), np.array(uvs)
centre = (tris.reshape(-1, 3).min(0) + tris.reshape(-1, 3).max(0)) / 2
size = (tris.reshape(-1, 3).max(0) - tris.reshape(-1, 3).min(0)).max()
scale = CELL * (1 - 2 * MARGIN) / size
normal = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
print(f"{len(tris)} triangles, size {size:.3f}")


def project(points, view):
    """Points in a cell's pixels (x right, y down) and their nearness to the camera."""
    v = np.array(view, float)
    up = np.array([0, 0, 1.0]) if abs(v[2]) < 0.5 else np.array([1.0, 0, 0]) * v[2]
    right = np.cross(up, v)
    q = points - centre
    return np.stack([CELL / 2 + q @ right * scale, CELL / 2 - q @ up * scale], -1), q @ v


if albedo.startswith("flat:"):  # a piece without a map yet: black, its upright faces in the race's red
    colour = np.full((int(albedo[5:]),) * 2 + (3,), 0.16, np.float32)
else:
    colour = load(albedo)
H, W = colour.shape[:2]
texel = np.stack([uvs[..., 0] * W, (1 - uvs[..., 1]) * H], -1)
sheet = np.ones((2 * CELL, 3 * CELL, 3), np.float32)
depths = []
for k, view in enumerate(VIEWS):
    flat, near = project(tris.reshape(-1, 3), view)
    flat, near = flat.reshape(-1, 3, 2), near.reshape(-1, 3)
    depth = np.full((CELL, CELL), -1e9)
    cell = sheet[(k // 3) * CELL:(k // 3 + 1) * CELL, (k % 3) * CELL:(k % 3 + 1) * CELL]
    for t, y, x, b in raster(flat, CELL, CELL):
        d = b @ near[t]
        new = d > depth[y, x]
        if not new.any():
            continue
        y, x, b = y[new], x[new], b[new]
        depth[y, x] = d[new]
        if mode == "sheet":
            at = b @ texel[t]
            cell[y, x] = sample(colour, at[:, 0], at[:, 1])
            if albedo.startswith("flat:"):
                upright = abs(normal[t][2]) < 0.1
                cell[y, x] = [0.82, 0.09, 0.08] if upright else 0.13 + 0.09 * (normal[t] @ [0.3, 0.5, 0.8] + 1) / 2
    depths.append(depth)

if mode == "sheet":
    save(rest[0], sheet)
    print("sheet", rest[0])
else:
    paint = load(rest[0])
    ph, pw = paint.shape[:2]
    total, weight = np.zeros((H, W, 3)), np.zeros((H, W))
    inner = []
    for depth in depths:
        solid = depth > -1e8
        for _ in range(4):
            solid = solid & np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1)
        inner.append(solid)
    covered = np.zeros((H, W), bool)
    for t, y, x, b in raster(texel, W, H, grow=1.5):
        points = np.clip(b, 0, 1)
        points = (points / points.sum(1, keepdims=True)) @ tris[t]
        covered[y, x] = True
        for k, view in enumerate(VIEWS):
            facing = normal[t] @ np.array(view, float)
            if facing < 0.12:
                continue
            at, near = project(points, view)
            i, j = np.clip(at[:, 0].astype(int), 0, CELL - 1), np.clip(at[:, 1].astype(int), 0, CELL - 1)
            seen = near > depths[k][j, i] - 0.012 * size
            if not seen.any():
                continue
            f = ph / (2 * CELL)  # Gemini's 3:2 is a little narrower: the sheet at its height, cropped at both sides
            c = sample(paint, pw / 2 + (at[seen, 0] + (k % 3) * CELL - 1.5 * CELL) * f, (at[seen, 1] + (k // 3) * CELL) * f)
            # white is the sheet's ground; a rim of the silhouette, where it shines through, counts only if nothing else does
            w = facing ** 40 * (c.min(1) < 0.9) * np.where(inner[k][j[seen], i[seen]], 1, 1e-4)
            np.add.at(total, (y[seen], x[seen]), c * w[:, None])
            np.add.at(weight, (y[seen], x[seen]), w)
    done = weight > 1e-42
    result = colour.copy()
    result[done] = (total[done] / weight[done][:, None]).astype(np.float32)
    # What no view saw, hidden folds: the old paint there turns to black, steel stays.
    hidden = covered & ~done
    old = result[hidden]
    high, low = old.max(1), old.min(1)
    share = np.clip(((high - low) / np.maximum(high, 1e-3) - 0.35) / 0.2, 0, 1)[:, None]
    result[hidden] = old * (1 - share) + np.repeat(0.1 + 0.12 * old.mean(1, keepdims=True), 3, 1) * share
    # Gemini's black and steel come with a purple cast: what is nearly grey becomes a little more so.
    chroma = result.max(-1) - result.min(-1)
    grey = (0.7 * np.clip((0.22 - chroma) / 0.1, 0, 1) * covered)[..., None]
    result = result * (1 - grey) + result.mean(-1, keepdims=True) * grey
    # The gutters between the islands take their rims' colours, or the old red bleeds in at the seams.
    known = covered.copy()
    result[~known] = 0
    for _ in range(40):
        near, count = np.zeros_like(result), np.zeros((H, W), np.float32)
        for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
            k = np.roll(known, step, axis)
            near += np.roll(result, step, axis) * k[..., None]
            count += k
        fresh = ~known & (count > 0)
        result[fresh] = near[fresh] / count[fresh][:, None]
        known |= fresh
    result = result.astype(np.float32)
    print(f"painted {100 * (done & covered).sum() / covered.sum():.1f} % of the piece's texels")
    save(rest[1], result)
    if len(rest) > 2:  # a piece without maps of its own: relief read off the picture, plain matt steel and paint
        height = result.mean(-1)
        for _ in range(2):
            height = (height * 2 + np.roll(height, 1, 0) + np.roll(height, -1, 0) + np.roll(height, 1, 1) + np.roll(height, -1, 1)) / 6
        dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 1.6
        dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 1.6
        n = np.stack([-dx, dy, np.ones_like(dx)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        save(rest[2], (n * 0.5 + 0.5).astype(np.float32))
        save(rest[3], np.broadcast_to(np.array([1, 0.6, 0], np.float32), (H, W, 3)).copy())
