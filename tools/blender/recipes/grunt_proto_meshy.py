"""The old Grunts' Meshy hulls (user 2026-12-04: "hier sind die chassis für die beiden alten grunts, du musst noch die
ketten von grunt 3 in kleiner anfügen"), set on the rig grunt_proto.py gives them, with the HD Grunt 3's tracks made
smaller.

    blender -b --factory-startup -P tools/blender/recipes/grunt_proto_meshy.py -- <classic folder> <two.fbx> <quad.fbx> [--preview <folder>]

- "two" (AGGRESSOR_1_GRUNT_PROTO): the two-eyed old Grunt, a wedge with the round emblem in front, a grille behind and
  the finned head on top.
- "quad" (AGGRESSOR_1_GRUNT_PROTO_QUAD): the flat four-eyed one, a block on a ring.

Meshy brings each hull as one FBX with its colour, normal, metallic and roughness maps, standing on Blender's z; FRONT
names where each faces (both -y; the two-eyed one has its bracket on its right, the four-eyed one its hatch in front). The hull is scaled to the old Grunt's width (HULL_WIDTH) and sits between the tracks, HULL_CLEARANCE over
the ground. The tracks are the HD Grunt 3's (classic/meshy/models/<race>/AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2.json:
l_trs/r_trs, its side plates in its own paint, and l_trx/r_trx, the scrolling tread belts) scaled by TRACK_SCALE, so
their belt scrolls 1/TRACK_SCALE as many tiles per metre. The eyes are existing eye boxes (FACEPLATE), on the fplat node
in front of the hull: Meshy's hulls have none.
r_gun stands at the hull's right side, just outside it, so an unarmed hull (HeroRig.Uncradled) loses nothing.

Each build also writes classic/wired/proto-blender/<id>.blend to move the gun, the tracks and the eyes by hand (see
"the layout, by hand in Blender" below). Reads the models grunt_proto.py wrote (run it first) for the eyes, writes classic/wired/models/<race>/<id>.json for
every race over them and the maps to classic/meshy/textures/grunt-proto-meshy and grunt-proto-quad-meshy; then
tools/race-recolour.ps1 -Only grunt-proto-meshy,grunt-proto-quad-meshy paints the other races' albedos.
"""
import json
import math
import os
import shutil
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

IDS = {"two": "AGGRESSOR_1_GRUNT_PROTO", "quad": "AGGRESSOR_1_GRUNT_PROTO_QUAD"}
FOLDERS = {"two": "grunt-proto-meshy", "quad": "grunt-proto-quad-meshy"}
RACES = ("red", "blue", "green", "yellow")
GRUNT3 = "AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2"

# The hull's width across (m), its lowest point over the ground, and the hip node's height (as grunt_proto.py's).
HULL_WIDTH = {"two": 1.6, "quad": 1.7}
HULL_CLEARANCE = 0.22
HIP_Z = 0.9
# Where each Meshy hull faces in Blender after the import (z up): the export's x (forward) and y (right) as Blender's
# axes. Both keep the export's mirror (it is left-handed, as grunt_proto.py's FLIP).
# The four-eyed one faced backwards at first; the user turned its tracks and gun round in its .blend (2026-12-04: "ich
# habe den einen grunt gedreht weil du den chassis falsch herum hattest"), so it faces as the two-eyed one does.
FRONT = {"two": lambda v: Vector((-v.y, -v.x, v.z)), "quad": lambda v: Vector((-v.y, -v.x, v.z))}
# The Grunt 3's tracks at this share of their size (3.4 m long, 1.5 m high there), and the gap to the hull.
TRACK_SCALE = 0.7
TRACK_GAP = 0.02
# The eyes' height as a share of the hull's height, and how far the eye box stands out of the hull's front.
EYE_HEIGHT = {"two": 0.74, "quad": 0.72}
# The existing eye boxes they wear (user 2026-12-04: "nutze die bestehenden augenkästen"), the original's (user: "die
# augenboxen sind nicht zu retten, gib mir die originalen oder overhauled oder beides": not Meshy's faceplate-A ... -G),
# each from the original model that carries it: the Overseer's two eyes side by side, the Knight's four in a row.
FACEPLATE = {"two": ("original", "ADMINISTRATOR_3_OVERSEER_LR_PULSE_RIFLE_X2"),
             "quad": ("original", "AGGRESSOR_3_KNIGHT_LR_HEAVY_BOLTER2_X2")}
EYE_OUT = 0.1


def load_hull(path, axes):
    """The Meshy FBX's triangles in the export's axes (x forward, y right, z up): positions, normals, uvs."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    tris = []
    for obj in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        mesh = obj.data
        mesh.calc_loop_triangles()
        mw = obj.matrix_world
        turn = mw.to_3x3()
        uv = mesh.uv_layers.active.data
        normals = mesh.corner_normals
        for lt in mesh.loop_triangles:
            tri = []
            for loop in lt.loops:
                p = mw @ mesh.vertices[mesh.loops[loop].vertex_index].co
                n = (turn @ normals[loop].vector).normalized()
                tri.append((axes(p), axes(n), (uv[loop].uv[0], 1 - uv[loop].uv[1])))
            tris.append(tri)
    return tris


def bounds(points):
    lo = Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)))
    hi = Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)))
    return lo, hi


def maps(fbx, classic, which):
    """Meshy's maps as the game reads them: albedo.jpg, normal.png and orm.png (occlusion white, roughness, metal)."""
    folder = os.path.join(classic, "meshy", "textures", FOLDERS[which])
    os.makedirs(folder, exist_ok=True)
    stem = os.path.splitext(fbx)[0]

    def image(suffix):
        img = bpy.data.images.load(stem + suffix + ".png")
        return img, list(img.pixels)

    colour, px = image("")
    out = bpy.data.images.new("albedo", colour.size[0], colour.size[1])
    out.pixels = px
    settings = bpy.context.scene.render.image_settings
    settings.file_format, settings.color_mode, settings.quality = "JPEG", "RGB", 92
    out.save_render(os.path.join(folder, "albedo.jpg"))
    shutil.copyfile(stem + "_normal.png", os.path.join(folder, "normal.png"))
    rough, r = image("_roughness")
    _, m = image("_metallic")
    orm = [0.0] * len(r)
    for i in range(0, len(r), 4):
        orm[i], orm[i + 1], orm[i + 2], orm[i + 3] = 1.0, r[i], m[i], 1.0
    img = bpy.data.images.new("orm", rough.size[0], rough.size[1], is_data=True)
    img.pixels = orm
    img.filepath_raw = os.path.join(folder, "orm.png")
    img.file_format = "PNG"
    img.save()
    # The game keeps compressed copies beside the pictures; stale ones would show the old maps.
    for name in os.listdir(folder):
        if name.endswith(".dds"):
            os.remove(os.path.join(folder, name))
    return os.path.relpath(folder, classic).replace("\\", "/")


def part(tris, maps_, offset):
    p, n, uv = [], [], []
    for tri in tris:
        for pos, nor, t in tri:
            p += [round(c, 5) for c in pos - offset]
            n += [round(c, 4) for c in nor]
            uv += [round(t[0], 5), round(t[1], 5)]
    return {"texture": "", "diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "positions": p,
            "normals": n, "uvs": uv, "indices": list(range(len(p) // 3)), "maps": maps_}


def moved(p, scale, offset):
    """A part of another model scaled about its node's origin and moved by offset."""
    q = dict(p)
    pos = p["positions"]
    q["positions"] = [round(pos[i] * scale + offset[i % 3], 5) for i in range(len(pos))]
    q["indices"] = list(p.get("indices") or range(len(pos) // 3))
    return q


def points_of(parts):
    return [Vector(p["positions"][i:i + 3]) for p in parts for i in range(0, len(p["positions"]), 3)]


def node_by(model, name):
    return next(n for n in model["rig"]["nodes"] if n["name"] == name)


def load_grunt3(classic, race):
    """The HD Grunt 3, whose tracks the old Grunts take, with its side plates in the original Grunt 3's paint: Meshy's
    plates point into its patchwork atlas and came out as smeared zigzags and a stretched emblem (user 2026-12-04: "die
    außentextur bei den proto grunt ketten abdeckung ist noch blöd"). The original's picture (trks1_b: a grille and a
    round emblem) lies on its plate as a flat projection from the side; it is laid on Meshy's plate, whose outline is a
    little smaller, so that the whole picture fits it."""
    grunt3 = json.load(open(os.path.join(classic, "meshy", "models", race, GRUNT3 + ".json")))
    original = json.load(open(os.path.join(classic, "models", race, GRUNT3 + ".json")))
    for side in ("r_trs", "l_trs"):
        source = node_by(original, side)["parts"][0]
        pos, nor, uv = source["positions"], source["normals"], source["uvs"]
        corners = [Vector(pos[i:i + 3]) for i in range(0, len(pos), 3)]
        lo_o, hi_o = bounds(corners)
        # Per face of the plate (outside, inside): its UVs as an affine map of x and z, read off three of its corners.
        projections = {}
        for t in range(0, len(corners) - 2, 3):
            a, b, c = corners[t:t + 3]
            normal = (b - a).cross(c - a)
            if normal.dot(Vector(nor[t * 3:t * 3 + 3]) + Vector(nor[t * 3 + 3:t * 3 + 6]) + Vector(nor[t * 3 + 6:t * 3 + 9])) < 0:
                normal = -normal
            if abs(normal.normalized().y) < 0.9 or (normal.y > 0) in projections:
                continue
            m = Matrix(((a.x, a.z, 1), (b.x, b.z, 1), (c.x, c.z, 1)))
            if abs(m.determinant()) < 1e-9:
                continue
            inverse = m.inverted()
            us = inverse @ Vector([uv[(t + k) * 2] for k in range(3)])
            vs = inverse @ Vector([uv[(t + k) * 2 + 1] for k in range(3)])
            projections[normal.y > 0] = (us, vs)
        node = node_by(grunt3, side)
        lo_m, hi_m = bounds(points_of(node["parts"]))
        painted = []
        for part in node["parts"]:
            ppos, pnor = part["positions"], part["normals"]
            uvs = []
            for i in range(0, len(ppos), 3):
                # The Meshy plate's outline onto the original's, then the original's projection for the side it faces.
                x = lo_o.x + (ppos[i] - lo_m.x) / (hi_m.x - lo_m.x) * (hi_o.x - lo_o.x)
                z = lo_o.z + (ppos[i + 2] - lo_m.z) / (hi_m.z - lo_m.z) * (hi_o.z - lo_o.z)
                us, vs = projections.get(pnor[i + 1] > 0) or next(iter(projections.values()))
                point = Vector((x, z, 1))
                uvs += [round(us.dot(point), 5), round(vs.dot(point), 5)]
            q = {k: v for k, v in part.items() if k != "maps"}
            q.update(texture=source["texture"], diffuse=source.get("diffuse", [1, 1, 1, 1]),
                     ambient=source.get("ambient", [1, 1, 1]), emissive=source.get("emissive", [0, 0, 0]), uvs=uvs)
            painted.append(q)
        node["parts"] = painted
    return grunt3


def repaint_plates(classic, which):
    """The side plates of the models as they stand painted again (load_grunt3), their layout kept."""
    for race in RACES:
        path = os.path.join(classic, "wired", "models", race, IDS[which] + ".json")
        model = json.load(open(path))
        nodes = model["rig"]["nodes"]
        grunt3 = load_grunt3(classic, race)
        scale = model.get("upgrade", {}).get("trackScale", TRACK_SCALE)
        for side in ("r", "l"):
            s = scale.get(side, TRACK_SCALE) if isinstance(scale, dict) else scale
            source = node_by(grunt3, side + "_trs")["parts"]
            node_by(model, side + "_trs")["parts"] = (
                [turned(p, Matrix(s)) for p in source] if isinstance(s, list) else [moved(p, s, (0, 0, 0)) for p in source])
        model["parts"] = flat(nodes)
        with open(path, "w") as f:
            json.dump(model, f, separators=(",", ":"))


def faceplate(classic, race, which):
    """The existing eye box for this Grunt (FACEPLATE: the original model that carries it), as that model has it: its
    parts (one corner per index), eye flares and turning antennas in its node's space, front along +x, and its eye."""
    name, donor_id = FACEPLATE[which]
    donor = json.load(open(os.path.join(classic, "models", race, donor_id + ".json")))
    node = donor["rig"]["nodes"][donor["rig"]["faceplate"]]
    parts = []
    for p in node["parts"]:
        q, idx = dict(p), p.get("indices") or list(range(len(p["positions"]) // 3))
        for key, n in (("positions", 3), ("normals", 3), ("uvs", 2)):
            q[key] = [c for i in idx for c in p[key][i * n:i * n + n]]
        q["indices"] = list(range(len(idx)))
        parts.append(q)
    return parts, node.get("sprites", []), node.get("spinners", []), Vector(donor["rig"]["eye"])


def screen_of(parts):
    """The corners of an eye box's screen: the original's eye picture laid on it."""
    return points_of([p for p in parts if p.get("texture")]) or points_of(parts)


def set_faceplate(classic, which, at=None, m=None):
    """Puts the existing eye box on every race's model: turned and scaled by m (game axes, none at first) and at `at`
    (the machine's space), or else with its screen standing EYE_OUT out of the hull's front at EYE_HEIGHT, where a ray
    from ahead along the middle meets the hull."""
    m = m if m is not None else Matrix.Identity(3)
    for race in RACES:
        path = os.path.join(classic, "wired", "models", race, IDS[which] + ".json")
        model = json.load(open(path))
        nodes = model["rig"]["nodes"]
        index = {n["name"]: i for i, n in enumerate(nodes)}
        hip = node_world(nodes, index["hip"])
        parts, sprites, spinners, eye = faceplate(classic, race, which)
        parts = [turned(q, m) for q in parts]
        sprites = [dict(q, centre=[round(c, 6) for c in m @ Vector(q["centre"])]) for q in sprites]
        spinners = [dict(q, base=[round(c, 6) for c in m @ Vector(q["base"])],
                         axis=[round(c, 6) for c in (m @ Vector(q["axis"])).normalized()],
                         corners=[round(c, 6) for i in range(0, len(q["corners"]), 3) for c in m @ Vector(q["corners"][i:i + 3])])
                    for q in spinners]
        where = at
        if where is None:
            hull = [v + hip for v in points_of(node_by(model, "hip")["parts"])]
            lo, hi = bounds(hull)
            tree = BVHTree.FromPolygons(hull, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(hull) // 3)], all_triangles=True)
            eye_z = lo.z + EYE_HEIGHT[which] * (hi.z - lo.z)
            hit = tree.ray_cast(Vector((hi.x + 1, 0, eye_z)), Vector((-1, 0, 0)))[0]
            front = hit.x if hit is not None else hi.x
            s_lo, s_hi = bounds(screen_of(parts))
            where = Vector((front + EYE_OUT - s_hi.x, -(s_lo.y + s_hi.y) / 2, eye_z - (s_lo.z + s_hi.z) / 2))
        fplat = nodes[index["fplat"]]
        fplat["transform"][9:12] = [round(c, 4) for c in where - hip]
        fplat["parts"], fplat["sprites"], fplat["spinners"] = parts, sprites, spinners
        model["rig"]["eye"] = [round(c, 5) for c in m @ eye]
        model["upgrade"]["faceplate"] = {"name": FACEPLATE[which][0], "from": FACEPLATE[which][1], "matrix": [[round(c, 4) for c in row] for row in m]}
        model["parts"] = flat(nodes)
        model["sprites"], model["spinners"] = flat_marks(nodes)
        with open(path, "w") as f:
            json.dump(model, f, separators=(",", ":"))
    print(f"grunt_proto_meshy: {IDS[which]} wears {FACEPLATE[which][0]} at {tuple(round(c, 2) for c in where)}", flush=True)


def flat(nodes):
    """Every node's parts in the machine's space (all transforms here are translations)."""
    out = []
    for i, node in enumerate(nodes):
        at, j = Vector(), i
        while j >= 0:
            at += Vector(nodes[j]["transform"][9:12])
            j = nodes[j]["parent"]
        out += [moved(p, 1.0, at) for p in node["parts"]]
    return out


def flat_marks(nodes):
    """Every node's eye flares and turning antennas in the machine's space (translations only, as flat)."""
    sprites, spinners = [], []
    for i, node in enumerate(nodes):
        at, j = Vector(), i
        while j >= 0:
            at += Vector(nodes[j]["transform"][9:12])
            j = nodes[j]["parent"]
        sprites += [dict(q, centre=[round(c, 6) for c in Vector(q["centre"]) + at]) for q in node.get("sprites", [])]
        spinners += [dict(q, base=[round(c, 6) for c in Vector(q["base"]) + at]) for q in node.get("spinners", [])]
    return sprites, spinners


def build(which, fbx, classic):
    tris = load_hull(fbx, FRONT[which])
    rel = maps(fbx, classic, which)
    lo, hi = bounds([v[0] for t in tris for v in t])
    scale = HULL_WIDTH[which] / (hi.y - lo.y)
    centre = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    tris = [[((p - centre) * scale + Vector((0, 0, HULL_CLEARANCE)), n, t) for p, n, t in tri] for tri in tris]
    points = [v[0] for t in tris for v in t]
    lo, hi = bounds(points)
    height = hi.z - lo.z
    print(f"grunt_proto_meshy: {which} hull {hi.x - lo.x:.2f} long, {hi.y - lo.y:.2f} wide, {height:.2f} high, {len(tris)} triangles")

    # The hull's surface, to find its front and its side by rays (Meshy's hulls have too few corners to read them off).
    tree = BVHTree.FromPolygons(points, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))], all_triangles=True)

    def surface(start, direction, fallback):
        hit = tree.ray_cast(start, direction)[0]
        return hit if hit is not None else fallback

    # The eyes in front of the hull at their height: where a ray from ahead along the middle meets it.
    eye_z = lo.z + EYE_HEIGHT[which] * height
    front = surface(Vector((hi.x + 1, 0, eye_z)), Vector((-1, 0, 0)), Vector((hi.x, 0, eye_z))).x

    # The gun on the right at the mount's height, just outside the hull where it is widest at any height: an unarmed
    # hull loses every triangle reaching within 0.12 m of the mount across (HeroRig.Uncradled), and the game fits the
    # weapon onto the hull itself (HeroSeat).
    gun_z = lo.z + 0.62 * height
    side = hi.y

    hip = Vector((0, 0, HIP_Z))
    for race in RACES:
        old = json.load(open(os.path.join(classic, "wired", "models", race, IDS[which] + ".json")))
        if old.get("upgrade", {}).get("recipe", "").endswith("grunt_proto_meshy.py"):
            old = json.load(open(os.path.join(classic, "wired", "proto-blender", race, IDS[which] + ".json")))
        else:
            kept = os.path.join(classic, "wired", "proto-blender", race)
            os.makedirs(kept, exist_ok=True)
            json.dump(old, open(os.path.join(kept, IDS[which] + ".json"), "w"), separators=(",", ":"))
        grunt3 = load_grunt3(classic, race)
        albedo = "albedo.jpg" if race == "red" else f"albedo-{race}.jpg"
        hull_maps = {"albedo": f"{rel}/{albedo}", "normal": f"{rel}/normal.png", "orm": f"{rel}/orm.png"}
        fplat = Vector((front, 0, eye_z))  # set_faceplate places the eye box

        nodes = [
            {"name": "agp.cdf", "parent": -1, "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0],
             "parts": [node_by(old, "agp.cdf")["parts"][0]], "sprites": [], "spinners": []},
            {"name": "hip", "parent": 0, "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, *hip], "parts": [part(tris, hull_maps, hip)],
             "sprites": [], "spinners": []},
            {"name": "r_gun", "parent": 1, "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, 0.05, round(side + 0.13, 4), round(gun_z - HIP_Z, 4)],
             "parts": [], "sprites": [], "spinners": []},
            {"name": "fplat", "parent": 1, "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, *[round(c, 4) for c in fplat - hip]],
             "parts": [], "sprites": [], "spinners": []},
        ]
        # The tracks: each side's tread and plate, scaled about their node, the node beside the hull, the tread on the ground.
        for name in ("r", "l"):
            belt, plate = node_by(grunt3, name + "_trx"), node_by(grunt3, name + "_trs")
            g_lo, g_hi = bounds(points_of(belt["parts"] + plate["parts"]))
            sign = 1 if name == "r" else -1
            inner = g_lo.y if sign > 0 else -g_hi.y
            y = sign * (hi.y + TRACK_GAP - inner * TRACK_SCALE)
            at = Vector((-(g_lo.x + g_hi.x) / 2 * TRACK_SCALE, y, -g_lo.z * TRACK_SCALE + 0.03)) - hip
            t = [1, 0, 0, 0, 1, 0, 0, 0, 1, *[round(c, 4) for c in at]]
            for kind, src in (("trx", belt), ("trs", plate)):
                nodes.append({"name": f"{name}_{kind}", "parent": 1, "transform": t,
                              "parts": [moved(p, TRACK_SCALE, (0, 0, 0)) for p in src["parts"]], "sprites": [], "spinners": []})
        index = {n["name"]: i for i, n in enumerate(nodes)}
        per = grunt3["rig"]["tracks"]["repeatsPerMeter"] / TRACK_SCALE
        rig = {"nodes": nodes, "upperBody": -1, "weapons": [], "idle": [], "faceplate": index["fplat"], "eye": [0, 0, 0],
               "tracks": {"repeatsPerMeter": round(per, 4), "left": index["l_trx"], "right": index["r_trx"]}}
        model = {"parts": flat(nodes), "sprites": [], "spinners": [], "rig": rig,
                 "upgrade": {"recipe": "tools/blender/recipes/grunt_proto_meshy.py", "variant": which, "hull": os.path.basename(fbx),
                             "trackScale": TRACK_SCALE}, "id": IDS[which]}
        with open(os.path.join(classic, "wired", "models", race, IDS[which] + ".json"), "w") as f:
            json.dump(model, f, separators=(",", ":"))
    print(f"grunt_proto_meshy: {IDS[which]} written (gun at y {side + 0.13:.2f} z {gun_z:.2f})", flush=True)
    set_faceplate(classic, which)


# ---- the layout, by hand in Blender ---------------------------------------------------------------------------
#
# After a build each old Grunt gets classic/wired/proto-blender/<id>.blend (user 2026-12-04: "kann ich die
# positionierung der waffe und der ketten nochmal selbst anpassen in blender?"): the hull, fixed, and what may be moved:
# the gun's mount (an empty, with a Grunt 1's Bolter on it to see by), each track (its scale is the share of the Grunt 3's
# size) and the eyes. Its text "ins_spiel.py", run in Blender (Scripting, Run Script), writes the places back into every
# race's model (apply_scene); the tracks and the eyes take their turn and scale too, the gun only its place. Blender's axes there: x forward, z up, the left on +y (the export
# mirrors y).

LAYOUT = {"r_gun": "Waffe (r_gun)", "fplat": "Augen (fplat)", "r": "Kette rechts", "l": "Kette links", "hull": "Rumpf (fest)"}
RECIPE_DIR = os.path.dirname(os.path.abspath(__file__))
BOLTER = ("built", "AGGRESSOR_1_GRUNT_R_BOLTER")


def blend_path(classic, which):
    return os.path.join(classic, "wired", "proto-blender", IDS[which] + ".blend")


def node_world(nodes, i):
    """A node's place in the machine (every transform of these models is a translation)."""
    at = Vector()
    while i >= 0:
        at += Vector(nodes[i]["transform"][9:12])
        i = nodes[i]["parent"]
    return at


def mirrored(v):
    return Vector((v[0], -v[1], v[2]))


def mesh_object(name, parts, classic, materials, origin=Vector()):
    """Parts (game axes, about `origin`) as one Blender object, mirrored into Blender's axes, its maps on."""
    verts, faces, uvs, slots, index = [], [], [], [], []
    for p in parts:
        key = (p.get("maps") or {}).get("albedo") or p.get("texture") or ""
        if key not in slots:
            slots.append(key)
        pos, uv = p["positions"], p.get("uvs") or [0.0] * (len(p["positions"]) // 3 * 2)
        for t in range(len(pos) // 9):
            base = len(verts)
            for c in (0, 2, 1):  # mirrored, so wound the other way
                k = t * 3 + c
                verts.append(mirrored(Vector(pos[k * 3:k * 3 + 3]) - origin))
                uvs.append((uv[k * 2], 1 - uv[k * 2 + 1]))
            faces.append((base, base + 1, base + 2))
            index.append(slots.index(key))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new()
    for poly in mesh.polygons:
        poly.material_index = index[poly.index]
        for li in poly.loop_indices:
            layer.data[li].uv = uvs[mesh.loops[li].vertex_index]
    for key in slots:
        if key not in materials:
            mat = bpy.data.materials.new(os.path.basename(os.path.dirname(key)) or "flat")
            mat.use_nodes = True
            image = os.path.join(classic, key) if key else ""
            if key and not os.path.exists(image):  # the original's pictures lie in the game folder (classic/game_path.txt)
                game = open(os.path.join(classic, "game_path.txt")).read().strip()
                folder = game if os.path.isabs(game) else os.path.join(classic, "..", game)
                found = [os.path.join(r, f) for r, _, fs in os.walk(os.path.join(folder, os.path.dirname(key)))
                         for f in fs if f.lower() == os.path.basename(key).lower()]
                image = found[0] if found else ""
            if image:
                tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
                tex.image = bpy.data.images.load(image, check_existing=True)
                mat.node_tree.links.new(tex.outputs[0], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
            materials[key] = mat
        mesh.materials.append(materials[key])
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


APPLY_TEXT = '''# Schreibt die Positionen dieser Datei ins Spiel, fuer alle vier Rassen:
#   "Waffe (r_gun)"  wo die Waffe sitzt (nur ihr Platz; der Bolter daran ist nur zum Anschauen)
#   "Kette rechts", "Kette links"  verschieben, drehen, skalieren (1.0 = Groesse der Grunt-3-Kette)
#   "Augen (fplat)"  der Augenkasten des Originals, verschieben, drehen, skalieren; geloescht = kein Augenkasten
# Danach: Text > Run Script (Alt+P). Speichern nicht vergessen.
import importlib
import sys

import bpy

sys.path.insert(0, r"{recipes}")
import grunt_proto_meshy

importlib.reload(grunt_proto_meshy)
grunt_proto_meshy.apply_scene(bpy.context.scene)
'''


def write_blend(classic, which):
    """The model as it stands, laid out in a .blend to move its gun, tracks and eyes by hand."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    model = json.load(open(os.path.join(classic, "wired", "models", "red", IDS[which] + ".json")))
    nodes = model["rig"]["nodes"]
    at = {n["name"]: node_world(nodes, i) for i, n in enumerate(nodes)}
    materials = {}

    hull = mesh_object(LAYOUT["hull"], node_by(model, "hip")["parts"], classic, materials)
    hull.location = mirrored(at["hip"])
    hull.lock_location = hull.lock_rotation = hull.lock_scale = (True, True, True)
    hull.hide_select = True

    worn = model.get("upgrade", {}).get("faceplate")
    if worn:
        flip = Matrix.Diagonal((1, -1, 1))
        eyes_obj = mesh_object(LAYOUT["fplat"], faceplate(classic, "red", which)[0], classic, materials)
        eyes_obj.matrix_world = Matrix.Translation(mirrored(at["fplat"])) @ (flip @ Matrix(worn["matrix"]) @ flip).to_4x4()

    gun = bpy.data.objects.new(LAYOUT["r_gun"], None)
    gun.empty_display_type, gun.empty_display_size = "ARROWS", 0.35
    scene.collection.objects.link(gun)
    gun.location = mirrored(at["r_gun"])
    donor_path = os.path.join(classic, BOLTER[0], "models", "red", BOLTER[1] + ".json")
    if os.path.exists(donor_path):
        donor = json.load(open(donor_path))["rig"]["nodes"]
        mount = next(i for i, n in enumerate(donor) if n["name"] == "r_gun")
        under = [i for i in range(len(donor)) if i == mount or any(j == mount for j in ancestors(donor, i))]
        parts = [moved(p, 1.0, node_world(donor, i) - node_world(donor, mount)) for i in under for p in donor[i]["parts"]]
        bolter = mesh_object("Bolter (nur Ansicht)", parts, classic, materials)
        bolter.parent = gun
        bolter.hide_select = True

    scale = model.get("upgrade", {}).get("trackScale", TRACK_SCALE)
    grunt3 = load_grunt3(classic, "red")
    for side in ("r", "l"):
        parts = node_by(grunt3, side + "_trs")["parts"] + node_by(grunt3, side + "_trx")["parts"]
        track = mesh_object(LAYOUT[side], parts, classic, materials)
        track.location = mirrored(at[side + "_trx"])
        s = scale.get(side, TRACK_SCALE) if isinstance(scale, dict) else scale
        if isinstance(s, list):  # a turn and scale set by hand (relayout), back into Blender's axes
            flip = Matrix.Diagonal((1, -1, 1))
            track.matrix_world = Matrix.Translation(track.location) @ (flip @ Matrix(s) @ flip).to_4x4()
        else:
            track.scale = (s, s, s)

    sun = bpy.data.objects.new("Sonne", bpy.data.lights.new("Sonne", "SUN"))
    sun.rotation_euler = (0.8, 0.2, 0.6)
    scene.collection.objects.link(sun)
    scene["grunt_proto_which"] = which
    scene["grunt_proto_classic"] = classic
    text = bpy.data.texts.new("ins_spiel.py")
    text.write(APPLY_TEXT.replace("{recipes}", RECIPE_DIR))
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.shading.type = "MATERIAL"
                elif space.type == "TEXT_EDITOR":
                    space.text = text
    path = blend_path(classic, which)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print(f"grunt_proto_meshy: {path} written", flush=True)


def ancestors(nodes, i):
    out = []
    while nodes[i]["parent"] >= 0 and nodes[i]["parent"] != i:
        i = nodes[i]["parent"]
        out.append(i)
    return out


def turned(p, m):
    """A part of another model under a 3x3 matrix (turn and scale, game axes): corners, normals and winding."""
    q = dict(p)
    pos, nor = p["positions"], p["normals"]
    normal_m = m.inverted_safe().transposed()
    corners = [m @ Vector(pos[i:i + 3]) for i in range(0, len(pos), 3)]
    normals = [(normal_m @ Vector(nor[i:i + 3])).normalized() for i in range(0, len(nor), 3)]
    uvs = [p["uvs"][i:i + 2] for i in range(0, len(p["uvs"]), 2)]
    if m.determinant() < 0:  # mirrored: wind the other way
        order = [t + c for t in range(0, len(corners), 3) for c in (0, 2, 1)]
        corners, normals, uvs = [corners[i] for i in order], [normals[i] for i in order], [uvs[i] for i in order]
    q["positions"] = [round(c, 5) for v in corners for c in v]
    q["normals"] = [round(c, 4) for v in normals for c in v]
    q["uvs"] = [c for uv in uvs for c in uv]
    q["indices"] = list(range(len(corners)))
    return q


def belt_share(grunt3, m):
    """How much longer a belt runs under m than the Grunt 3's: its two runs along x, its two bends round z."""
    lo, hi = bounds(points_of(node_by(grunt3, "r_trx")["parts"]))
    length, height = hi.x - lo.x - (hi.z - lo.z), hi.z - lo.z
    sx, sz = m.col[0].length, m.col[2].length
    return (2 * length * sx + math.pi * height * sz) / (2 * length + math.pi * height)


def relayout(classic, which, layout):
    """Moves the gun's mount, the eyes and the tracks of every race's model to `layout` (game axes, the machine's space).
    Each track takes its turn and scale (a 3x3 matrix, game axes) into its geometry; the eyes, given None, are taken off.
    Returns warnings."""
    warnings = []
    for race in RACES:
        path = os.path.join(classic, "wired", "models", race, IDS[which] + ".json")
        model = json.load(open(path))
        nodes = model["rig"]["nodes"]
        index = {n["name"]: i for i, n in enumerate(nodes)}
        hip = node_world(nodes, index["hip"])

        def place(name, where):
            nodes[index[name]]["transform"][9:12] = [round(c, 4) for c in where - node_world(nodes, nodes[index[name]]["parent"])]

        place("r_gun", layout["r_gun"])
        if layout["fplat"] is None:
            # No eye box: the node stays where it was, for first person to look out of, with nothing on it.
            nodes[index["fplat"]].update(parts=[], sprites=[], spinners=[])
            model["upgrade"]["faceplate"] = None
        grunt3 = load_grunt3(classic, race)
        shares, backwards, kept = {}, {}, {}
        for side in ("r", "l"):
            where, m = layout[side]
            shares[side] = belt_share(grunt3, m)
            # A track turned round runs its belt the other way along the machine.
            backwards[side] = m.col[0].x < 0
            kept[side] = [[round(c, 4) for c in row] for row in m]
            for kind in ("trx", "trs"):
                place(f"{side}_{kind}", where)
                nodes[index[f"{side}_{kind}"]]["parts"] = [turned(p, m) for p in node_by(grunt3, f"{side}_{kind}")["parts"]]
        # The belts scroll by one rate for both sides: the mean of their lengths.
        rate = grunt3["rig"]["tracks"]["repeatsPerMeter"] / ((shares["r"] + shares["l"]) / 2)
        model["rig"]["tracks"]["repeatsPerMeter"] = round(-rate if backwards["r"] else rate, 4)
        model["upgrade"]["trackScale"] = kept
        model["parts"] = flat(nodes)
        model["sprites"], model["spinners"] = flat_marks(nodes)
        with open(path, "w") as f:
            json.dump(model, f, separators=(",", ":"))
        if race == "red":
            gun_y = layout["r_gun"].y - hip.y
            cut = [v for p in node_by(model, "hip")["parts"] for v in points_of([p]) if v.y >= gun_y - 0.12]
            if cut:
                warnings.append(f"Die Waffe sitzt so nah am Rumpf, dass unbewaffnet {len(cut)} Ecken des Rumpfs rechts wegfallen "
                                "(HeroRig.Uncradled nimmt alles ab 0,12 m vor dem Halter weg). Etwas weiter nach rechts (Blender: -y) schieben.")
            if abs(shares["r"] - shares["l"]) > 0.03:
                warnings.append("Die Ketten sind verschieden lang; ihr Band laeuft mit dem Mittel.")
            if backwards["r"] != backwards["l"]:
                warnings.append("Nur eine Kette ist umgedreht; ihr Band laeuft beim Fahren falsch herum.")
    if layout["fplat"] is not None:
        set_faceplate(classic, which, *layout["fplat"])
    return warnings


def apply_scene(scene):
    """Run from a layout .blend (its ins_spiel.py): writes its objects' places into the game's models."""
    which, classic = scene["grunt_proto_which"], scene["grunt_proto_classic"]
    objects = bpy.data.objects
    bpy.context.view_layer.update()
    flip = Matrix.Diagonal((1, -1, 1))

    def game(name):
        return mirrored(objects[LAYOUT[name]].matrix_world.translation)

    eyes_obj = objects.get(LAYOUT["fplat"])
    layout = {"r_gun": game("r_gun"),
              "fplat": (mirrored(eyes_obj.matrix_world.translation), flip @ eyes_obj.matrix_world.to_3x3() @ flip) if eyes_obj else None}
    for side in ("r", "l"):
        layout[side] = (game(side), flip @ objects[LAYOUT[side]].matrix_world.to_3x3() @ flip)
    warnings = relayout(classic, which, layout)
    gun_turn = objects[LAYOUT["r_gun"]].matrix_world.to_euler()
    if max(abs(a) for a in gun_turn) > 0.05:
        warnings.append("Die Waffe ist gedreht; das Spiel richtet sie selbst nach vorn aus, nur ihr Platz zaehlt.")
    message = f"{IDS[which]}: Waffe, Ketten" + (" und Augen" if eyes_obj else " (ohne Augenkasten)") + " ins Spiel geschrieben (alle vier Rassen)."
    print(message)
    for w in warnings:
        print("Achtung:", w)
    if not bpy.app.background and bpy.context.window_manager.windows:
        def draw(menu, _context):
            for line in [message] + ["Achtung: " + w for w in warnings]:
                menu.layout.label(text=line)
        bpy.context.window_manager.popup_menu(draw, title="Alte Grunts", icon="INFO" if not warnings else "ERROR")


def keep_sources(fbx, classic, which):
    """Meshy's FBX and its maps, kept beside the textures (classic/meshy/sources/<folder>/) to build again from."""
    folder = os.path.join(classic, "meshy", "sources", FOLDERS[which])
    os.makedirs(folder, exist_ok=True)
    stem = os.path.splitext(fbx)[0]
    for suffix in (".fbx", ".png", "_normal.png", "_metallic.png", "_roughness.png"):
        target = os.path.join(folder, "hull" + suffix)
        if os.path.abspath(stem + suffix) != os.path.abspath(target):
            shutil.copyfile(stem + suffix, target)
    return os.path.join(folder, "hull.fbx")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    classic = os.path.abspath(argv[0])
    # --blend: only the layout .blends, from the models as they stand.
    if argv[1:] == ["--blend"]:
        for which in IDS:
            write_blend(classic, which)
        return
    # --plates: only the tracks' side plates painted again (load_grunt3), the layout kept; then the .blends.
    if argv[1:] == ["--plates"]:
        for which in IDS:
            repaint_plates(classic, which)
            write_blend(classic, which)
        return
    for which, fbx in zip(("two", "quad"), argv[1:3]):
        if fbx != "-":
            build(which, keep_sources(os.path.abspath(fbx), classic, which), classic)
            write_blend(classic, which)


if __name__ == "__main__":
    main()
