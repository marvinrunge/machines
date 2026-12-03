"""Bakes ambient occlusion into the vertices of the remade HD machines (classic/built/models/<race>/<id>.json, the
Tripo and Blender builds of tools/tripo-hd), whose maps bring none: their occlusion channel is white, so in shade and
under the hull they lit as brightly as in the open and seemed to glow (user 2026-12-01). The geometry stays as it is;
each part that draws with maps gets an `ao` list (one value per vertex, 1 is open) as the upgraded models have
(tools/blender/upgrade_classic.py, whose rays and floor this uses), and the game darkens the part's colour by it
(ClassicAssets.MakeMeshyMaterial). Parts that already have one keep it.

    blender -b --factory-startup -P tools/blender/bake_ao.py -- <classic folder> [model id ...]

The rig's nodes are put together in their rest pose, so the occlusion sees the whole machine; the model's own parts
(in the model's space) are measured among themselves. The races' files share their geometry: it is measured once,
from the first race's file, and written into every race's."""
import json
import math
import os
import sys

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(__file__))
from upgrade_classic import AO_FLOOR, AO_LIFT_SHARE, AO_SHARE, hemisphere, world_transforms

RACES = ("red", "blue", "green", "yellow")
# Fewer samples than the upgrade's 128: these models have many more corners, and the floor and the game's SSAO hide the grain.
SAMPLES = 64


def triangles(parts, space):
    """The parts' corners in a space, as (positions, normals) per part, and their triangles as index triples into all."""
    rotate = space.to_3x3().inverted().transposed()
    corners, normals, faces = [], [], []
    for part in parts:
        p, n, idx = part.get("positions", []), part.get("normals", []), part.get("indices", [])
        base = len(corners)
        count = len(p) // 3
        for k in range(count):
            corners.append(space @ Vector(p[k * 3:k * 3 + 3]))
            normal = Vector(n[k * 3:k * 3 + 3]) if len(n) == len(p) else Vector((0, 0, 1))
            normals.append((rotate @ normal).normalized() if normal.length > 0 else Vector((0, 0, 1)))
        faces += [[base + idx[t], base + idx[t + 1], base + idx[t + 2]] for t in range(0, len(idx) - 2, 3)]
    return corners, normals, faces


def measure(groups):
    """Occlusion for every corner of the groups (each a list of parts and the space they lie in), all of them at once:
    the share of cosine-weighted rays from just above the corner that get away within the distance. A list per group,
    per part, per vertex."""
    flat = [(parts, space, triangles(parts, space)) for parts, space in groups]
    points = [c for _, _, (corners, _, _) in flat for c in corners]
    polygons, offset = [], 0
    for _, _, (corners, _, faces) in flat:
        polygons += [[offset + i for i in f] for f in faces]
        offset += len(corners)
    if not polygons:
        return [[[1.0] * (len(p.get("positions", [])) // 3) for p in parts] for parts, _ in groups]
    tree = BVHTree.FromPolygons(points, polygons)
    low = Vector((min(c[k] for c in points) for k in range(3)))
    high = Vector((max(c[k] for c in points) for k in range(3)))
    size = (high - low).length
    distance, lift = size * AO_SHARE, size * AO_LIFT_SHARE
    directions = hemisphere(SAMPLES)
    cache = {}
    out = []
    for parts, _, (corners, normals, _) in flat:
        values = [0.0] * len(corners)
        for i, (corner, normal) in enumerate(zip(corners, normals)):
            key = (tuple(round(c, 3) for c in corner), tuple(round(c, 2) for c in normal))
            if key not in cache:
                frame = normal.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(len(cache) * 2.39996, 3, "Z")
                origin = corner + normal * lift
                escaped = 0
                for local in directions:
                    direction = frame @ local
                    start, left = origin, distance
                    while True:
                        hit, face, _, travelled = tree.ray_cast(start, direction, left)
                        if hit is None:
                            escaped += 1
                        elif face.dot(direction) > 0 and distance - left + travelled < 4 * lift:
                            start, left = hit + direction * 1e-4, left - travelled - 1e-4
                            continue
                        break
                cache[key] = escaped / len(directions)
            values[i] = cache[key]
        per_part, k = [], 0
        for part in parts:
            count = len(part.get("positions", [])) // 3
            per_part.append(values[k:k + count])
            k += count
        out.append(per_part)
    return out


def ao_of(open_share):
    return round(AO_FLOOR + (1 - AO_FLOOR) * open_share, 3)


def bake(folder, model_id):
    files = [os.path.join(folder, "built", "models", race, model_id + ".json") for race in RACES]
    files = [f for f in files if os.path.exists(f)]
    if not files:
        print(f"{model_id}: no built model")
        return
    model = json.load(open(files[0]))
    nodes = model.get("rig", {}).get("nodes", [])
    world = world_transforms(nodes) if nodes else []
    node_ao = measure([(node.get("parts", []), world[i]) for i, node in enumerate(nodes)]) if nodes else []
    model_ao = measure([(model.get("parts", []), Matrix.Identity(4))])[0]

    def apply(parts, values):
        written = 0
        for part, ao in zip(parts, values):
            if "maps" in part and "ao" not in part and ao:
                part["ao"] = [ao_of(v) for v in ao]
                written += 1
        return written

    for path in files:
        target = json.load(open(path))
        written = apply(target.get("parts", []), model_ao)
        for node, values in zip(target.get("rig", {}).get("nodes", []), node_ao):
            written += apply(node.get("parts", []), values)
        with open(path, "w") as f:
            json.dump(target, f, separators=(",", ":"))
        print(f"{model_id}: {os.path.basename(os.path.dirname(path))} {written} parts")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    folder = args[0]
    ids = args[1:] or sorted({os.path.splitext(f)[0] for race in RACES
                              for f in os.listdir(os.path.join(folder, "built", "models", race)) if f.endswith(".json")})
    for model_id in ids:
        bake(folder, model_id)


main()
