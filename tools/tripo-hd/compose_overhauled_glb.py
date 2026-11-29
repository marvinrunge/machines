"""The GLB reader of compose_overhauled.py, for scripts that import it."""
import json, struct
import numpy as np


def glb(path):
    """Meshes of a GLB as {mesh name: (positions, normals, uvs, indices, material index)}, images, materials."""
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    binary = data[20 + n + 8:]
    sizes = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
    kinds = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}

    def accessor(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        kind = kinds[a["componentType"]]
        count = a["count"] * sizes[a["type"]]
        return np.frombuffer(binary, kind, count, start).reshape(a["count"], -1).copy()

    meshes = {}
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            at = p["attributes"]
            meshes[node.get("name", str(node["mesh"]))] = (
                accessor(at["POSITION"]), accessor(at["NORMAL"]), accessor(at["TEXCOORD_0"]),
                accessor(p["indices"]).reshape(-1), p.get("material"))

    def image(i):
        im = doc["images"][i]
        view = doc["bufferViews"][im["bufferView"]]
        start = view.get("byteOffset", 0)
        return binary[start:start + view["byteLength"]]

    return meshes, doc, image
