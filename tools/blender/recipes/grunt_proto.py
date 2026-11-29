"""The old Grunts of the Machines demo (1998), built from primitives for act 1's graveyard (docs/STORY.md, "Die
Prototypen"). Three of them, after the demo's pictures:

- "two": the old Grunt the trio can wear (chassis grunt_proto): tracks with heavy grey plates, a red body narrowing
  upward, a sloped front plate with a round emblem and a small square decal, a head widening upward with three red
  fins, an eye box with two big round lamps, and a bracket on its right for the gun. It is rigged like the
  original's Grunt 1 (hip, r_gun, fplat), its wheels turned to tracks as the Grunt 2 has them (r_trx/r_trs,
  l_trx/l_trs): the treads scroll as the machine drives and turns, the gun on r_gun stands as the Grunt 1's does
  (HeroDonors.AtHome), and first person looks out of the eye box. AGGRESSOR_1_GRUNT_PROTO.
- "quad": the low tracked one with a row of four eyes and two thin fins at its back. AGGRESSOR_1_GRUNT_PROTO_QUAD.
- "wheels": the same on four big tyres, its fins taller. AGGRESSOR_1_GRUNT_PROTO_WHEELS.
The last two are relics: a single rigid part, lying dead in the graveyard.

    blender -b --factory-startup -P tools/blender/recipes/grunt_proto.py -- <classic folder> [two quad wheels] [--preview <folder>]

Writes classic/wired/models/<race>/<id>.json and the maps under classic/meshy/textures/grunt-proto*/ (all git-ignored);
then tools/race-recolour.ps1 -Only grunt-proto,grunt-proto-quad,grunt-proto-wheels paints the other races' albedos.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import proto_kit as K  # noqa: E402

IDS = {"two": "AGGRESSOR_1_GRUNT_PROTO", "quad": "AGGRESSOR_1_GRUNT_PROTO_QUAD", "wheels": "AGGRESSOR_1_GRUNT_PROTO_WHEELS"}
FOLDERS = {"two": "grunt-proto", "quad": "grunt-proto-quad", "wheels": "grunt-proto-wheels"}
TREAD = "grunt-proto-tread"

# The tracks: each side's centre across the machine, the tread's width and thickness, a plate's length, and the
# tread's centre line in side view (x forward, z up), clockwise as drawn with x right: its top runs forward.
TRACK_Y = 1.0
TRACK_WIDTH, TRACK_THICK, PITCH = 0.78, 0.16, 0.34
TRACK_LINE = [(0.98, 0.08), (-0.98, 0.08), (-1.22, 0.40), (-1.0, 0.74), (1.0, 0.74), (1.22, 0.40)]
# The frame inside the loop, red, which shows between the runs.
FRAME = [(0.92, 0.21), (-0.92, 0.21), (-1.06, 0.41), (-0.9, 0.6), (0.9, 0.6), (1.06, 0.41)]

# The gun's mount (Grunt 1's r_gun) and the eye box, world, Blender axes (the right is -y).
MOUNT = Vector((0.05, -0.98, 1.62))
EYE_BOX = dict(back=0.36, front=0.66, half=0.36, low=1.46, high=1.86)
HIP = Vector((0, 0, 0.9))


def tracks(parts, side, line=TRACK_LINE, frame=FRAME, y=TRACK_Y):
    """A track unit on one side (+1 left, -1 right): its tread (scrolling) and its frame with hubs and bolts."""
    c = side * y
    tread, per = K.belt(f"tread_{side}", K.rounded(line, 0.13), TRACK_WIDTH, TRACK_THICK, PITCH, centre_y=c)
    half = TRACK_WIDTH / 2 - 0.035
    frame_obj = K.bevelled(K.prism(f"frame_{side}", K.rounded(frame, 0.06, 3), c - half, c + half, "paint"), 0.02)
    bits = [frame_obj]
    out = c + side * half
    for x in (-0.97, 0.97):
        hub = K.along_y(K.cylinder("hub", 0.19, 0.08, "metal", 20))
        bits.append(K.place(hub, (x, out, 0.41)))
        cap = K.along_y(K.cylinder("cap", 0.08, 0.12, "dark", 12))
        bits.append(K.place(cap, (x, out, 0.41)))
    for x in (-0.5, 0.0, 0.5):
        wheel = K.along_y(K.cylinder("roller", 0.1, 0.05, "dark", 14))
        bits.append(K.place(wheel, (x, out, 0.31)))
    for x in (-0.7, -0.35, 0.0, 0.35, 0.7):
        bolt = K.along_y(K.cylinder("bolt", 0.025, 0.05, "metal", 8))
        bits.append(K.place(bolt, (x, out, 0.53)))
    parts.setdefault(("trx", side), []).append(tread)
    parts.setdefault(("trs", side), []).extend(bits)
    return per


def slope_turn(p0, p1):
    """The turn about y that stands a disc (made along z) square on the slope from p0 to p1 (xz), and the slope's normal."""
    t = (Vector((p1[0], 0, p1[1])) - Vector((p0[0], 0, p0[1]))).normalized()
    n = Vector((-t.z, 0, t.x))
    if n.x < 0:
        n = -n
    return math.degrees(math.atan2(n.x, n.z)), n


def two(parts):
    """The two-eyed old Grunt."""
    hull = parts.setdefault("hip", [])
    # The body: narrowing upward, its front sloped back from the chin.
    hull.append(K.bevelled(K.body("body", [(0.28, 0.70, -0.80, 0.58), (0.55, 0.86, -0.86, 0.62), (0.62, 0.86, -0.86, 0.62),
                                           (1.18, 0.50, -0.78, 0.55)], "paint", chamfer=0.12), 0.03))
    # Axle housings into the track frames.
    for side in (1, -1):
        hull.append(K.bevelled(K.box("axle", (-0.55, min(side * 0.5, side * 0.66), 0.3), (0.55, max(side * 0.5, side * 0.66), 0.52), "metal"), 0.02))
    # The collar under the head, darker, and the head itself, wider at the top.
    hull.append(K.bevelled(K.body("collar", [(1.16, 0.52, -0.76, 0.5), (1.3, 0.44, -0.7, 0.44)], "dark"), 0.02))
    hull.append(K.bevelled(K.body("head", [(1.26, 0.40, -0.55, 0.40), (1.55, 0.47, -0.58, 0.52), (2.0, 0.44, -0.62, 0.70),
                                           (2.12, 0.30, -0.56, 0.64)], "paint", chamfer=0.1), 0.03))
    # Dark seams down the head's front corners, as the demo's black lines.
    for side in (1, -1):
        seam = K.box("seam", (0.3, side * 0.47 - 0.025, 1.5), (0.5, side * 0.47 + 0.025, 2.02), "dark")
        hull.append(seam)
    # The fins: two ears at the top corners leaning out, a smaller one in the middle; each with a black stripe.
    ear = [(0.26, 0.0), (-0.46, 0.0), (-0.4, 0.4), (-0.32, 0.92), (-0.14, 0.46)]
    ear_stripe = [(0.12, 0.0), (0.02, 0.0), (-0.29, 0.8), (-0.25, 0.62)]
    for side in (1, -1):
        hull.append(K.bevelled(K.fin("ear", ear, 0.07, "paint", (0.0, side * 0.55, 2.0), lean=-side * 14), 0.012))
        hull.append(K.fin("ear_stripe", ear_stripe, 0.08, "dark", (0.0, side * 0.55, 2.0), lean=-side * 14))
    crest = [(0.08, 0.0), (-0.5, 0.0), (-0.44, 0.34), (-0.32, 0.62)]
    hull.append(K.bevelled(K.fin("crest", crest, 0.07, "paint", (-0.05, 0, 2.06)), 0.012))
    hull.append(K.fin("crest_stripe", [(-0.02, 0.0), (-0.1, 0.0), (-0.35, 0.54), (-0.32, 0.6)], 0.08, "dark", (-0.05, 0, 2.06)))
    # The front plate's round emblem and the little square decal on the left, square on the slope.
    angle, normal = slope_turn((0.86, 0.62), (0.50, 1.18))
    mid = Vector((0.68, 0, 0.9))
    for r, d, look in ((0.22, 0.04, "paint_dark"), (0.17, 0.06, "paint"), (0.11, 0.075, "paint_dark"), (0.05, 0.09, "metal")):
        disc = K.cylinder("emblem", r, d, look, 28)
        hull.append(K.place(disc, mid + normal * 0.0, [("Y", angle)]))
    decal = K.box("decal", (-0.11, -0.11, -0.012), (0.11, 0.11, 0.012), "decal")
    low = Vector((0.78, 0.37, 0.75))
    hull.append(K.place(decal, low, [("Y", angle)]))
    for k in range(4):
        rivet = K.cylinder("rivet", 0.022, 0.03, "metal", 8)
        hull.append(K.place(rivet, Vector((0.83, -0.42 + k * 0.28, 0.66)) + normal * 0.0, [("Y", angle)]))
    # A grille at the back.
    hull.append(K.bevelled(K.box("grille", (-0.9, -0.3, 0.6), (-0.8, 0.3, 0.95), "dark"), 0.015))
    for k in range(5):
        hull.append(K.box("slat", (-0.93, -0.28, 0.63 + k * 0.065), (-0.86, 0.28, 0.655 + k * 0.065), "metal"))
    # The gun's bracket on the right: an arm out of the head and a plate the gun clamps to, all within 0.85 m of the
    # middle, so an unarmed hull (HeroRig.Uncradled) keeps it whole.
    hull.append(K.bevelled(K.box("arm", (-0.18, -0.84, 1.44), (0.2, -0.5, 1.6), "metal"), 0.02))
    hull.append(K.bevelled(K.box("bracket", (-0.24, -0.84, 1.34), (0.28, -0.76, 1.78), "metal"), 0.015))
    hull.append(K.place(K.along_y(K.cylinder("pin", 0.06, 0.1, "steel", 12)), (0.05, -0.8, 1.62)))

    box = parts.setdefault("fplat", [])
    e = EYE_BOX
    box.append(K.bevelled(K.box("eyebox", (e["back"], -e["half"], e["low"]), (e["front"], e["half"], e["high"]), "dark"), 0.05, 3))
    for y in (0.175, -0.175):
        bezel = K.along_x(K.cylinder("bezel", 0.158, 0.06, "metal", 32))
        box.append(K.place(bezel, (e["front"] + 0.005, y, 1.66)))
        lamp = K.along_x(K.cylinder("lamp", 0.135, 0.06, "glass", 32, radius2=0.13))
        box.append(K.place(lamp, (e["front"] + 0.025, y, 1.66)))
    # A visor over the eyes.
    box.append(K.bevelled(K.box("visor", (e["back"], -e["half"] - 0.02, e["high"] - 0.02), (e["front"] + 0.06, e["half"] + 0.02, e["high"] + 0.03), "paint_dark"), 0.015))
    return [tracks(parts, side) for side in (1, -1)][0]


def four_eyes(parts, front, z, half=0.5, depth=0.12, r=0.1):
    """A dark band across the front with a row of four round lamps."""
    hull = parts["hip"]
    hull.append(K.bevelled(K.box("band", (front - 0.1, -half, z - 0.13), (front + depth, half, z + 0.13), "dark"), 0.03))
    for y in (-0.38, -0.13, 0.13, 0.38):
        bezel = K.along_x(K.cylinder("bezel", r + 0.022, 0.05, "metal", 24))
        hull.append(K.place(bezel, (front + depth + 0.005, y * half / 0.5, z)))
        lamp = K.along_x(K.cylinder("lamp", r, 0.05, "glass", 24))
        hull.append(K.place(lamp, (front + depth + 0.02, y * half / 0.5, z)))


def side_gun(hull, y, z, x=0.2):
    """A small grey gun on a bracket, as the demo's four-eyed ones carry."""
    hull.append(K.bevelled(K.box("gun_body", (x - 0.25, y - 0.1, z - 0.1), (x + 0.2, y + 0.1, z + 0.12), "metal"), 0.02))
    hull.append(K.place(K.along_x(K.cylinder("barrel", 0.045, 0.5, "steel", 12)), (x + 0.42, y, z + 0.01)))
    hull.append(K.bevelled(K.box("gun_foot", (x - 0.1, min(y * 0.7, y), z - 0.16), (x + 0.05, max(y * 0.7, y), z - 0.08), "metal"), 0.01))


def thin_fin(hull, x, y, z, height, lean, sweep=0.0):
    blade = [(0.12, 0.0), (-0.18, 0.0), (-0.14 - height * 0.25, height), (-0.05 - height * 0.2, height * 0.92)]
    hull.append(K.bevelled(K.fin("fin", blade, 0.05, "paint", (x, y, z), lean=lean, sweep=sweep), 0.01))
    hull.append(K.fin("fin_stripe", [(0.03, 0.0), (-0.03, 0.0), (-0.12 - height * 0.25, height * 0.98), (-0.08 - height * 0.25, height * 0.98)],
                      0.06, "dark", (x, y, z), lean=lean, sweep=sweep))


def quad(parts):
    """The low four-eyed one on tracks."""
    hull = parts.setdefault("hip", [])
    hull.append(K.bevelled(K.body("body", [(0.26, 0.92, -0.92, 0.6), (0.5, 1.02, -0.96, 0.62), (0.9, 0.98, -0.92, 0.6),
                                           (1.12, 0.62, -0.82, 0.54)], "paint", chamfer=0.1), 0.03))
    for side in (1, -1):
        hull.append(K.bevelled(K.box("axle", (-0.55, min(side * 0.5, side * 0.66), 0.3), (0.55, max(side * 0.5, side * 0.66), 0.5), "metal"), 0.02))
    four_eyes(parts, 0.9, 0.72)
    # A low deck on top, two thin fins at the back leaning out, horns at the front corners.
    hull.append(K.bevelled(K.body("deck", [(1.1, 0.4, -0.75, 0.42), (1.24, 0.3, -0.7, 0.36)], "paint_dark"), 0.02))
    for side in (1, -1):
        thin_fin(hull, -0.55, side * 0.42, 1.1, 0.95, -side * 18)
        thin_fin(hull, 0.35, side * 0.5, 1.05, 0.35, -side * 25)
    side_gun(hull, -0.72, 1.0)
    for side in (1, -1):
        tracks(parts, side)
    parts["hip"].extend(parts.pop(("trs", 1)) + parts.pop(("trs", -1)) + parts.pop(("trx", 1)) + parts.pop(("trx", -1)))


def tyre(hull, x, y, z, r=0.56, width=0.48):
    side = 1 if y > 0 else -1
    hull.append(K.bevelled(K.place(K.along_y(K.cylinder("tyre", r, width, "rubber", 36)), (x, y, z)), 0.06, 3))
    for k in range(16):
        a = k * 2 * math.pi / 16
        lug = K.box("lug", (-0.07, -width / 2 - 0.01, -0.04), (0.07, width / 2 + 0.01, 0.04), "rubber")
        K.place(lug, (0, 0, 0), [("Y", 30 if k % 2 else -30)])
        hull.append(K.place(lug, (x + math.cos(a) * r, y, z + math.sin(a) * r), [("Y", -math.degrees(a) + 90)]))
    hull.append(K.place(K.along_y(K.cylinder("rim", r * 0.5, width + 0.02, "metal", 24)), (x, y, z)))
    hull.append(K.place(K.along_y(K.cylinder("hubcap", r * 0.22, width + 0.08, "dark", 16)), (x, y, z)))
    for k in range(6):
        a = k * math.pi / 3
        nut = K.along_y(K.cylinder("nut", 0.03, width + 0.1, "steel", 8))
        hull.append(K.place(nut, (x + math.cos(a) * r * 0.33, y, z + math.sin(a) * r * 0.33)))
    return side


def wheels(parts):
    """The four-eyed one on four big tyres."""
    hull = parts.setdefault("hip", [])
    hull.append(K.bevelled(K.body("body", [(0.5, 0.92, -0.95, 0.58), (0.78, 1.04, -0.98, 0.6), (1.2, 0.98, -0.92, 0.58),
                                           (1.42, 0.66, -0.82, 0.5)], "paint", chamfer=0.1), 0.03))
    four_eyes(parts, 0.92, 1.0, half=0.46, r=0.095)
    angle, normal = slope_turn((0.98, 1.2), (0.66, 1.42))
    for r, d, look in ((0.1, 0.04, "paint_dark"), (0.065, 0.06, "decal")):
        hull.append(K.place(K.cylinder("emblem", r, d, look, 24), (0.83, 0.0, 1.31), [("Y", angle)]))
    hull.append(K.bevelled(K.body("deck", [(1.4, 0.4, -0.72, 0.4), (1.52, 0.3, -0.66, 0.34)], "paint_dark"), 0.02))
    for x in (0.86, -0.86):
        hull.append(K.bevelled(K.box("axle", (x - 0.12, -0.75, 0.48), (x + 0.12, 0.75, 0.62), "metal"), 0.02))
        for side in (1, -1):
            # The tyres stand bare beside the body, as the demo's.
            tyre(hull, x, side * 0.98, 0.56)
    for side in (1, -1):
        thin_fin(hull, -0.6, side * 0.4, 1.4, 1.15, -side * 20, sweep=side * 8)
        thin_fin(hull, 0.3, side * 0.45, 1.38, 0.42, -side * 26)
    side_gun(hull, -0.7, 1.25)


def build(which):
    K.clear()
    K.make_materials()
    parts = {}
    per = {"two": two, "quad": quad, "wheels": wheels}[which](parts)
    return parts, per


def export(which, parts, per, classic, preview=None):
    folder = os.path.join(classic, "meshy", "textures", FOLDERS[which])
    tread_folder = os.path.join(classic, "meshy", "textures", TREAD)
    if not os.path.exists(os.path.join(tread_folder, "albedo.png")) or which == "two":
        K.tread_tile(tread_folder)
    joined = {}
    for key, objs in parts.items():
        if isinstance(key, tuple) and key[0] == "trx":
            joined[key] = objs[0] if len(objs) == 1 else K.join(str(key), objs)
            continue
        treads = [o for o in objs if o.data.materials[0].name == "tread"]
        rest = [o for o in objs if o not in treads]
        name = key if isinstance(key, str) else f"{key[0]}_{key[1]}"
        joined[key] = K.join(name, rest)
        if treads:
            joined[(key, "tread")] = treads[0] if len(treads) == 1 else K.join(name + "_tread", treads)
    baked = [o for k, o in joined.items() if not (isinstance(k, tuple) and (k[0] == "trx" or k[-1] == "tread"))]
    K.unwrap(baked)
    K.bake(baked, folder, glow=True)

    def node_parts(objs, origin, race):
        out = []
        local = Matrix.Translation(-(K.FLIP @ origin))
        for o in objs:
            is_tread = o.data.materials[0].name == "tread"
            maps = K.tread_maps(tread_folder, classic) if is_tread else K.maps_of(folder, classic, race, glow=True)
            out.append(K.part(K._triangles(o, flip_v=not is_tread), maps, local, glow=GLOW))
        return out

    def model(race):
        if which == "two":
            right, left = Vector((0, -TRACK_Y, 0.4)), Vector((0, TRACK_Y, 0.4))
            fplat = Vector((EYE_BOX["back"], 0, (EYE_BOX["low"] + EYE_BOX["high"]) / 2))

            def rel(p, to):
                q = K.FLIP @ (p - to)
                return K.translation(*[round(c, 5) for c in q])
            nodes = [
                {"name": "agp.cdf", "parent": -1, "transform": K.translation(0, 0, 0), "parts": [K.shadow(2.9, 2.9)], "sprites": [], "spinners": []},
                {"name": "hip", "parent": 0, "transform": rel(HIP, Vector()), "parts": node_parts([joined["hip"]], HIP, race), "sprites": [], "spinners": []},
                {"name": "r_gun", "parent": 1, "transform": rel(MOUNT, HIP), "parts": [], "sprites": [], "spinners": []},
                {"name": "fplat", "parent": 1, "transform": rel(fplat, HIP), "parts": node_parts([joined["fplat"]], fplat, race), "sprites": [], "spinners": []},
                {"name": "r_trx", "parent": 1, "transform": rel(right, HIP), "parts": node_parts([joined[("trx", -1)]], right, race), "sprites": [], "spinners": []},
                {"name": "r_trs", "parent": 1, "transform": rel(right, HIP), "parts": node_parts([joined[("trs", -1)]], right, race), "sprites": [], "spinners": []},
                {"name": "l_trx", "parent": 1, "transform": rel(left, HIP), "parts": node_parts([joined[("trx", 1)]], left, race), "sprites": [], "spinners": []},
                {"name": "l_trs", "parent": 1, "transform": rel(left, HIP), "parts": node_parts([joined[("trs", 1)]], left, race), "sprites": [], "spinners": []},
            ]
            eye_x = EYE_BOX["front"] + 0.06 - EYE_BOX["back"]
            rig = {"nodes": nodes, "upperBody": -1, "weapons": [], "idle": [], "faceplate": 3, "eye": [round(eye_x, 4), 0, 0],
                   "tracks": {"repeatsPerMeter": round(-per, 4), "left": 6, "right": 4}}
        else:
            hip = Vector((0, 0, 0.9))
            objs = [o for k, o in joined.items()]
            nodes = [
                {"name": "agp.cdf", "parent": -1, "transform": K.translation(0, 0, 0), "parts": [K.shadow(3.0, 3.0)], "sprites": [], "spinners": []},
                {"name": "hip", "parent": 0, "transform": K.translation(0, 0, 0.9), "parts": node_parts(objs, hip, race), "sprites": [], "spinners": []},
            ]
            rig = {"nodes": nodes, "upperBody": -1, "weapons": [], "idle": [], "faceplate": -1, "eye": [0, 0, 0]}
        return {"parts": K.flat_parts(nodes), "sprites": [], "spinners": [], "rig": rig,
                "upgrade": {"recipe": "tools/blender/recipes/grunt_proto.py", "variant": which}}

    K.write(classic, IDS[which], model)
    if preview:
        objs = list(joined.values())
        K.show_baked(objs, folder, tread_folder, glow=True)
        if K.SHEET:
            return K.sheet(objs, os.path.join(preview, f"{which}.png"))
        return K.preview(objs, os.path.join(preview, f"{which}.png"), views=((35, 14), (90, 6), (150, 20)))


# How bright the lamps glow in the game (the part's emissionEnergy).
GLOW = 2.5


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    preview = None
    if "--preview" in argv:
        i = argv.index("--preview")
        preview = argv[i + 1]
        del argv[i:i + 2]
    # --sheet <folder>: the reference sheet's four views (K.sheet) in place of the previews.
    if "--sheet" in argv:
        i = argv.index("--sheet")
        preview, K.SHEET = argv[i + 1], True
        del argv[i:i + 2]
    classic = os.path.abspath(argv[0]) if argv else os.path.join(os.path.dirname(__file__), "..", "..", "..", "classic")
    which = argv[1:] or ["two", "quad", "wheels"]
    for w in which:
        parts, per = build(w)
        shots = export(w, parts, per, classic, preview)
        print(f"grunt_proto: {IDS[w]} written", shots or "", flush=True)


if __name__ == "__main__":
    main()
