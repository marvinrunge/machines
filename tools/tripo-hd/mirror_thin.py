"""Pieces of a built export mirrored down their middle (mirror_built.py) and thinned out again: the cut leaves slivers
along the middle, a leg of the Reaper 3 went from 900 to 1,152 triangles. Here the half that stays is thinned before it is
mirrored, its UVs and (from the nearest old corner) its normals with it, the middle kept in the plane.
    blender -b --factory-startup --python-exit-code 1 -P mirror_thin.py -- <built.json in> <built.json out> [<node>=]<texture folder>:<+|->:<share of the half's triangles kept> ..."""
import json, sys
import bmesh, bpy
import numpy as np

source, target, *jobs = sys.argv[sys.argv.index("--") + 1:]
jobs = {j.split(":")[0]: (1 if j.split(":")[1] == "+" else -1, float(j.split(":")[2])) for j in jobs}
data = json.load(open(source, encoding="utf-8"))
made = {}


def thinned(part, side, share):
    c = np.c_[np.array(part["positions"]).reshape(-1, 3), np.array(part["normals"]).reshape(-1, 3), np.array(part["uvs"]).reshape(-1, 2)]
    middle = (c[:, 1].min() + c[:, 1].max()) / 2
    half = []
    for poly in c.reshape(-1, 3, 8):
        poly = poly.copy()
        poly[np.abs(poly[:, 1] - middle) < 0.006, 1] = middle
        cut = []
        for a, b in zip(poly, np.roll(poly, -1, 0)):
            da, db = (a[1] - middle) * side, (b[1] - middle) * side
            if da >= 0:
                cut.append(a)
            if da * db < 0:
                new = a + (b - a) * da / (da - db)
                new[1] = middle
                cut.append(new)
        half += [(cut[0], cut[k], cut[k + 1]) for k in range(1, len(cut) - 1)]
    half = np.array(half)
    area = np.linalg.norm(np.cross(half[:, 1, :3] - half[:, 0, :3], half[:, 2, :3] - half[:, 0, :3]), axis=1)
    half = half[(area > 1e-7) & ~(half[..., 1] == middle).all(1)]
    old = half.reshape(-1, 8)
    verts, index = np.unique(np.round(old[:, :3], 4), axis=0, return_inverse=True)
    mesh = bpy.data.meshes.new("half")
    mesh.from_pydata(verts.tolist(), [], index.reshape(-1, 3).tolist())
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", old[:, 6:].ravel())
    obj = bpy.data.objects.new("half", mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    if share < 1:
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.dissolve_limit(bm, angle_limit=np.radians(2), verts=bm.verts, edges=bm.edges, delimit={"UV"})
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        flat = len(mesh.polygons)
        wanted = share * len(half)
        if flat > wanted:
            m = obj.modifiers.new("thin", "DECIMATE")
            m.ratio = wanted / flat
            m.use_collapse_triangulate = True
            m.delimit = {"UV"}
            bpy.ops.object.modifier_apply(modifier="thin")
        print(f"   half {len(half)} -> flat {flat} -> {len(obj.data.polygons)}")
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    rim = {v.index for v in bm.verts if v.is_boundary}
    bm.free()
    co = np.array([v.co for v in mesh.vertices])
    for i in rim:
        if abs(co[i, 1] - middle) < 0.04:
            co[i, 1] = middle
    uv = np.array([d.uv for d in mesh.uv_layers[0].data])
    tris = np.array([p.vertices[:] for p in mesh.polygons])
    loops = np.array([list(p.loop_indices) for p in mesh.polygons])
    P, U = co[tris], uv[loops]
    face = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    face /= np.maximum(np.linalg.norm(face, axis=1, keepdims=True), 1e-9)
    N = np.zeros_like(P)
    for t in range(len(P)):
        for k in range(3):
            # the old corner nearest in place and in the map, and looking roughly the same way
            d = ((old[:, :3] - P[t, k]) ** 2).sum(1) + 4 * ((old[:, 6:] - U[t, k]) ** 2).sum(1) + 0.05 * (1 - old[:, 3:6] @ face[t])
            N[t, k] = old[d.argmin(), 3:6]
    half = np.concatenate([P, N, U], -1)
    other = half[:, ::-1].copy()
    other[..., 1], other[..., 4] = 2 * middle - other[..., 1], -other[..., 4]
    both = np.concatenate([half, other]).reshape(-1, 8)
    return {**part, "positions": np.round(both[:, :3], 5).ravel().tolist(), "normals": np.round(both[:, 3:6], 4).ravel().tolist(),
            "uvs": np.round(both[:, 6:], 6).ravel().tolist(), "indices": list(range(len(both)))}


for node in data["rig"]["nodes"]:
    for i, part in enumerate(node.get("parts") or []):
        folder = ((part.get("maps") or {}).get("albedo", "").split("/")[-2:-1] or [""])[0]
        job = jobs.get(f"{node['name']}={folder}", jobs.get(folder))  # <node>=<texture folder> goes before the folder alone
        if job:
            key = hash(tuple(part["positions"]))
            if key not in made:
                made[key] = thinned(part, *job)
            print(f"{node['name']} {folder}: {len(part['positions']) // 9} -> {len(made[key]['positions']) // 9}")
            node["parts"][i] = made[key]
json.dump(data, open(target, "w", encoding="utf-8"), separators=(",", ":"))
print("the machine", sum(len(p["positions"]) // 9 for n in data["rig"]["nodes"] for p in n.get("parts") or []), "triangles")
