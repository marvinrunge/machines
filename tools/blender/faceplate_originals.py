"""Puts the original's eye boxes back on the remade machines (user 2026-12-04: "die augenboxen sind nicht zu retten, gib
mir die originalen oder overhauled oder beides").

    python tools/blender/faceplate_originals.py classic

Every model in classic/meshy/models and classic/built/models whose eye box (the rig's faceplate node) is one of the Meshy
boxes faceplate-A ... -G gets its original's eye box again (classic/models/<race>/<id>.json, a *_WIRED build that of
its id without the suffix): the node's parts, its eye flares (sprites) and its flat turning antennas (spinners), and the
rig's eye. The node itself stands where it stood in both. The overhauled look is the same box: the game sharpens the
original's pictures and lights them by their normal and roughness maps (HdTextures), so the classic look shows the
original and the HD look the overhauled one. The top-level parts, sprites and spinners (every node's in the machine's
space, in node order) follow. Each changed file is first copied to classic/meshy/faceplate-backups/<time>/; the Meshy
boxes stay in classic/meshy/textures/faceplate-*. The story's old Grunts take theirs from the same originals
(tools/blender/recipes/grunt_proto_meshy.py, FACEPLATE).
"""
import copy
import json
import os
import shutil
import sys
import time

FOLDERS = ("meshy", "built")
RACES = ("red", "blue", "green", "yellow")


def local(t):
    """A node's transform (3x3 by columns, then the origin) as rows of a 3x4 matrix."""
    return [[t[0], t[3], t[6], t[9]], [t[1], t[4], t[7], t[10]], [t[2], t[5], t[8], t[11]]]


def times(a, b):
    out = [[sum(a[r][k] * b[k][c] for k in range(3)) for c in range(4)] for r in range(3)]
    for r in range(3):
        out[r][3] += a[r][3]
    return out


def world(nodes, i):
    m = local(nodes[i]["transform"])
    p = nodes[i]["parent"]
    return m if p < 0 or p == i else times(world(nodes, p), m)


def point(m, v):
    return [sum(m[r][k] * v[k] for k in range(3)) + m[r][3] for r in range(3)]


def turn(m, v):
    return [sum(m[r][k] * v[k] for k in range(3)) for r in range(3)]


def unit(v):
    n = sum(c * c for c in v) ** 0.5
    return [c / n for c in v] if n > 1e-12 else v


def in_space(part, m):
    q = dict(part)
    pos, nor = part["positions"], part["normals"]
    q["positions"] = [round(c, 6) for i in range(0, len(pos), 3) for c in point(m, pos[i:i + 3])]
    q["normals"] = [round(c, 5) for i in range(0, len(nor), 3) for c in unit(turn(m, nor[i:i + 3]))]
    return q


def sprite_in_space(s, m):
    q = dict(s)
    q["centre"] = [round(c, 6) for c in point(m, s["centre"])]
    return q


def spinner_in_space(s, m):
    q = dict(s)
    q["base"] = [round(c, 6) for c in point(m, s["base"])]
    q["axis"] = [round(c, 6) for c in unit(turn(m, s["axis"]))]
    q["corners"] = [round(c, 6) for i in range(0, len(s["corners"]), 3) for c in turn(m, s["corners"][i:i + 3])]
    return q


def meshy_box(node):
    return any("/faceplate-" in ((p.get("maps") or {}).get("albedo") or "") for p in node["parts"])


def original_of(classic, race, name):
    for candidate in (name, name.replace("_WIRED.json", ".json")):
        path = os.path.join(classic, "models", race, candidate)
        if os.path.exists(path):
            return json.load(open(path))
    return None


def restore(model, original):
    """The original's eye box on `model`; None when done, else why not."""
    rig, orig = model["rig"], original.get("rig") or {}
    i = rig.get("faceplate", -1)
    if orig.get("faceplate", -1) != i:
        return "its eye box is another node than the original's"
    nodes, node, src = rig["nodes"], rig["nodes"][i], orig["nodes"][i]
    if node["name"] != src["name"] or any(abs(a - b) > 1e-3 for a, b in zip(node["transform"], src["transform"])):
        return "its eye box's node stands elsewhere than the original's"
    m = world(nodes, i)
    # The top-level parts are every node's in the machine's space, in node order: the box's lie where it starts.
    first = sum(len(n["parts"]) for n in nodes[:i])
    top = model.get("parts", [])
    old = node["parts"]
    if len(top) < first + len(old) or any(len(top[first + k]["positions"]) != len(p["positions"]) for k, p in enumerate(old)):
        return "its top-level parts do not follow its nodes"
    sprites = sum(len(n.get("sprites", [])) for n in nodes)
    spinners = sum(len(n.get("spinners", [])) for n in nodes)
    if len(model.get("sprites", [])) != sprites or len(model.get("spinners", [])) != spinners:
        return "its top-level sprites or spinners do not follow its nodes"
    node["parts"] = copy.deepcopy(src["parts"])
    node["sprites"] = copy.deepcopy(src.get("sprites", []))
    node["spinners"] = copy.deepcopy(src.get("spinners", []))
    model["parts"] = top[:first] + [in_space(p, m) for p in node["parts"]] + top[first + len(old):]
    model["sprites"] = [sprite_in_space(s, world(nodes, n)) for n in range(len(nodes)) for s in nodes[n].get("sprites", [])]
    model["spinners"] = [spinner_in_space(s, world(nodes, n)) for n in range(len(nodes)) for s in nodes[n].get("spinners", [])]
    if "eye" in orig:
        rig["eye"] = orig["eye"]
    return None


def main():
    classic = os.path.abspath(sys.argv[1])
    backup = os.path.join(classic, "meshy", "faceplate-backups", time.strftime("%Y%m%d-%H%M%S"))
    done, skipped = 0, []
    for folder in FOLDERS:
        for race in RACES:
            base = os.path.join(classic, folder, "models", race)
            for name in sorted(os.listdir(base)) if os.path.isdir(base) else []:
                if not name.endswith(".json"):
                    continue
                path = os.path.join(base, name)
                model = json.load(open(path))
                rig = model.get("rig") or {}
                i = rig.get("faceplate", -1)
                if i is None or i < 0 or not meshy_box(rig["nodes"][i]):
                    continue
                original = original_of(classic, race, name)
                why = "it has no original" if original is None else restore(model, original)
                if why:
                    skipped.append(f"{folder}/{race}/{name}: {why}")
                    continue
                keep = os.path.join(backup, folder, "models", race)
                os.makedirs(keep, exist_ok=True)
                shutil.copyfile(path, os.path.join(keep, name))
                with open(path, "w") as f:
                    json.dump(model, f, separators=(",", ":"))
                done += 1
    print(f"faceplate_originals: {done} models wear the original's eye box again; backup in {backup}")
    for s in skipped:
        print("  left:", s)


if __name__ == "__main__":
    main()
