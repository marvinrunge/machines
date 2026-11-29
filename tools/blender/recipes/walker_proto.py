"""The demo's tall red walker (Machines demo, 1998): a slim humanoid with a box of missiles on its right shoulder, built
from primitives on the Gorilla's rig, so it walks, turns and punches with the Gorilla's cycles (docs/STORY.md, "Die
Prototypen"). Narrow torso, long limbs, a small head with two round lamps; every part hangs on the Gorilla's node it
stands for (README.md, "New models": one part per original node, the original's rest pose as bind pose), the fingers
on the Gorilla's finger nodes. The missile box is the weapon on r_gun (it recoils as the Gorilla's launcher did), the
eye box (fplat) sits in the head's face, where first person looks out.

    blender -b --factory-startup -P tools/blender/recipes/walker_proto.py -- <classic folder> [--preview <folder>]

The rig and its cycles come from the Gorilla built in Blender (classic/built/models/red, planted feet) if it is there,
else from its classic export. Writes classic/wired/models/<race>/AGGRESSOR_5_NINJA_PROTO.json (rigged) and
AGGRESSOR_5_NINJA_PROTO_FALLEN.json (the same model knelt down and slumped forward, one rigid part: act 1's graveyard
relic), the maps under classic/meshy/textures/walker-proto/; then tools/race-recolour.ps1 -Only walker-proto."""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import proto_kit as K  # noqa: E402

GORILLA = "AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7"
ID, FALLEN = "AGGRESSOR_5_NINJA_PROTO", "AGGRESSOR_5_NINJA_PROTO_FALLEN"
FOLDER = "walker-proto"
GLOW = 2.5
# The Gorilla's nodes, by name: torso (head), the box's mount and the box (the right launcher), the eye box.
TORSO, R_GUN, L_GUN, BOX, FPLAT, BLAST = 10, 33, 34, 37, 35, 36
# The eye box in the head's face, world (Blender axes).
FACE = dict(back=0.55, front=0.95, half=0.62, low=12.95, high=13.55)


def rig_source(classic):
    for folder in ("built", "models"):
        path = os.path.join(classic, folder, "models", "red", GORILLA + ".json") if folder == "built" else \
            os.path.join(classic, "models", "red", GORILLA + ".json")
        if os.path.exists(path):
            return json.load(open(path)), path
    raise FileNotFoundError("the Gorilla's export is missing from classic/")


def joints(rig):
    """Each node's origin in the world, Blender axes (the export's y mirrored)."""
    return [K.FLIP @ K.world_matrix(rig["nodes"], i).to_translation() for i in range(len(rig["nodes"]))]


def segment(name, a, b, r1, r2, look, sides=10, past=0.0):
    """A tapered limb from a to b (and `past` beyond each end), square-ish in section as the demo's."""
    a, b = Vector(a), Vector(b)
    d = b - a
    length = d.length + 2 * past
    obj = K.cylinder(name, r1, length, look, sides, radius2=r2)
    K.place(obj, (0, 0, length / 2 - past))
    obj.data.transform(d.to_track_quat("Z", "X").to_matrix().to_4x4())
    obj.data.transform(Matrix.Translation(a))
    return K.bevelled(obj, 0.04)


def slab(name, a, b, width, depth, look, out=Vector((1, 0, 0)), offset=0.0):
    """A plate along a to b, `width` across and `depth` thick, moved `offset` along `out` (an armour plate on a limb)."""
    a, b = Vector(a), Vector(b)
    d = (b - a)
    z = d.normalized()
    x = (out - z * out.dot(z)).normalized()
    y = z.cross(x)
    obj = K.box(name, (-depth / 2, -width / 2, 0), (depth / 2, width / 2, d.length), look)
    m = Matrix((x, y, z)).transposed().to_4x4()
    obj.data.transform(m)
    obj.data.transform(Matrix.Translation(a + x * offset))
    return K.bevelled(obj, 0.06, 2)


def build(rig):
    K.clear()
    K.make_materials()
    J = joints(rig)
    parts = {}

    def add(node, obj):
        parts.setdefault(node, []).append(obj)

    # Pelvis and the hip balls.
    add(2, K.bevelled(K.body("pelvis", [(4.5, 0.9, -1.4, 1.2), (5.4, 1.1, -1.5, 1.5), (6.3, 0.9, -1.3, 1.25)], "paint_dark", chamfer=0.3), 0.08))
    add(2, K.bevelled(K.box("codpiece", (0.8, -0.6, 4.6), (1.3, 0.6, 5.8), "paint"), 0.08))
    for leg, (thigh, shin, toe) in {1: (6, 7, 8), -1: (3, 4, 5)}.items():
        hip, knee, foot = J[thigh], J[shin], J[toe]
        side = 1 if hip.y > 0 else -1
        add(thigh, K.place(K.sphere("hipball", 0.85, "metal", 16), hip))
        add(thigh, segment("thigh", hip, knee, 0.7, 0.55, "paint", 8))
        add(thigh, slab("thighplate", hip + Vector((0, 0, -0.4)), knee + Vector((0, 0, 0.4)), 1.0, 0.25, "paint", Vector((1, side * 0.4, 0)), 0.55))
        ankle = Vector((knee.x - 0.15, foot.y, 1.0))
        add(shin, K.place(K.sphere("knee", 0.72, "metal", 14), knee))
        add(shin, segment("shin", knee, ankle, 0.58, 0.48, "paint", 8))
        add(shin, slab("shinguard", knee + Vector((0, 0, -0.2)), ankle + Vector((0, 0, 0.3)), 0.95, 0.28, "paint", Vector((1, 0, 0)), 0.5))
        add(shin, K.bevelled(K.box("kneecap", (knee.x + 0.3, knee.y - 0.5, knee.z - 0.6), (knee.x + 0.95, knee.y + 0.5, knee.z + 0.7), "paint_dark"), 0.1))
        # The heel stays with the shin; the foot plate in front of the ankle is the toe, which bends.
        add(shin, K.bevelled(K.box("heel", (ankle.x - 1.2, ankle.y - 0.75, 0.0), (ankle.x + 0.6, ankle.y + 0.75, 1.05), "dark"), 0.12))
        plate = K.body("foot", [(0.0, foot.x + 1.4, ankle.x + 0.55, 0.72), (0.55, foot.x + 1.2, ankle.x + 0.55, 0.68),
                                (0.85, foot.x + 0.2, ankle.x + 0.55, 0.55)], "paint", chamfer=0.25)
        add(toe, K.bevelled(K.place(plate, (0, foot.y, 0)), 0.08))
        for k in range(3):
            add(toe, K.place(K.box("claw", (0, -0.14, 0), (0.45, 0.14, 0.32), "metal"), (foot.x + 1.3, foot.y + (k - 1) * 0.45, 0.0)))

    # The torso: a narrow waist widening to the chest, the shoulders' sockets at its top corners.
    add(TORSO, K.bevelled(K.body("abdomen", [(6.2, 0.7, -1.2, 1.0), (7.6, 0.8, -1.3, 1.1)], "dark"), 0.06))
    for k in range(4):
        add(TORSO, K.bevelled(K.body("rib", [(6.35 + k * 0.33, 0.85, -1.25, 1.12), (6.55 + k * 0.33, 0.85, -1.25, 1.12)], "metal"), 0.03))
    add(TORSO, K.bevelled(K.body("chest", [(7.6, 1.0, -1.5, 1.35), (9.6, 1.65, -1.7, 2.1), (11.4, 1.5, -1.7, 2.6), (12.2, 0.9, -1.4, 1.9)],
                                 "paint", chamfer=0.4), 0.08))
    # A chest plate with the demo's emblem, and a dark band under the neck.
    add(TORSO, K.bevelled(K.prism("chestplate", [(1.45, 8.2), (1.85, 9.6), (1.68, 11.2), (1.3, 11.3), (1.1, 8.3)], -1.2, 1.2, "paint_dark"), 0.05))
    # The emblem on the plate's upper face, which leans back a little.
    angle = math.degrees(math.atan2(0.17, 1.6))
    for r, d, look in ((0.55, 0.1, "paint"), (0.4, 0.14, "paint_dark"), (0.18, 0.18, "metal")):
        add(TORSO, K.place(K.cylinder("emblem", r, d, look, 28), (1.78, 0, 10.3), [("Y", 90 - angle)]))
    add(TORSO, K.bevelled(K.box("neck", (-0.5, -0.55, 12.0), (0.45, 0.55, 12.6), "dark"), 0.05))
    # The head: small, a block widening up, two small fins; the eye box in its face is the faceplate.
    add(TORSO, K.bevelled(K.body("head", [(12.5, 0.6, -0.7, 0.6), (13.6, 0.7, -0.8, 0.85), (14.1, 0.45, -0.7, 0.75)], "paint", chamfer=0.15), 0.05))
    for side in (1, -1):
        add(TORSO, K.bevelled(K.fin("headfin", [(0.15, 0.0), (-0.5, 0.0), (-0.4, 0.25), (-0.3, 0.7)], 0.08, "paint", (-0.1, side * 0.62, 14.0), lean=-side * 15), 0.01))
    f = FACE
    add(FPLAT, K.bevelled(K.box("eyebox", (f["back"], -f["half"], f["low"]), (f["front"], f["half"], f["high"]), "dark"), 0.06, 3))
    for y in (0.3, -0.3):
        add(FPLAT, K.place(K.along_x(K.cylinder("bezel", 0.25, 0.06, "metal", 28)), (f["front"] + 0.005, y, 13.25)))
        add(FPLAT, K.place(K.along_x(K.cylinder("lamp", 0.21, 0.07, "glass", 28, radius2=0.2)), (f["front"] + 0.03, y, 13.25)))

    # The arms: a pad over each shoulder, slim upper arm and forearm, a guard on the forearm, a hand of a palm and fingers.
    for side, (arm1, arm2, hand) in {1: (11, 12, 13), -1: (22, 23, 24)}.items():
        shoulder, elbow, wrist = J[arm1], J[arm2], J[hand]
        add(TORSO, K.place(K.sphere("socket", 0.95, "metal", 16), shoulder + Vector((0, -side * 0.6, 0))))
        add(arm1, K.place(K.sphere("shoulder", 0.85, "metal", 16), shoulder))
        pad = K.body("pad", [(-0.7, 1.1, -1.2, 0.9), (0.4, 1.25, -1.35, 1.1), (1.05, 0.7, -0.9, 0.75)], "paint", chamfer=0.3)
        add(arm1, K.bevelled(K.place(pad, shoulder + Vector((0, side * 0.35, 0.25)), [("X", -side * 12)]), 0.07))
        add(arm1, segment("upperarm", shoulder, elbow, 0.5, 0.42, "paint", 8))
        add(arm2, K.place(K.sphere("elbow", 0.58, "metal", 14), elbow))
        add(arm2, segment("forearm", elbow, wrist, 0.48, 0.4, "paint", 8))
        add(arm2, slab("guard", elbow + (wrist - elbow) * 0.15, elbow + (wrist - elbow) * 0.85, 1.0, 0.3, "paint_dark", Vector((0, side, 0)), 0.42))
        add(hand, K.place(K.sphere("wrist", 0.45, "metal", 12), wrist))
        add(hand, K.bevelled(K.box("palm", (wrist.x - 1.3, wrist.y - 0.45, wrist.z - 2.1), (wrist.x + 1.5, wrist.y + 0.45, wrist.z - 0.2), "paint_dark"), 0.12))
    # Fingers: each of the Gorilla's finger nodes a segment to the next, the last on to the tip.
    fingers = [(14, 15), (16, 17), (18, 19), (20, 21), (25, 26), (27, 28), (29, 30), (31, 32)]
    for first, second in fingers:
        a, b = J[first], J[second]
        tip = b + (b - a).normalized() * 0.9
        # The thumbs' first joint stands off the palm: they reach back into it.
        add(first, segment("finger", a, b, 0.24, 0.21, "metal", 6, past=0.9 if first in (14, 25) else 0.1))
        add(second, segment("fingertip", b, tip, 0.2, 0.12, "dark", 6, past=0.08))

    # The box of missiles on the right shoulder: the weapon on r_gun, its face full of white missile heads.
    mount = J[R_GUN]
    box_lo, box_hi = Vector((mount.x - 1.1, mount.y - 0.95, mount.z + 0.35)), Vector((mount.x + 1.2, mount.y + 0.95, mount.z + 2.3))
    add(BOX, K.bevelled(K.box("pod", box_lo, box_hi, "paint"), 0.08))
    add(BOX, K.bevelled(K.box("podfoot", (mount.x - 0.5, mount.y - 0.5, mount.z - 0.1), (mount.x + 0.5, mount.y + 0.5, mount.z + 0.4), "metal"), 0.05))
    add(BOX, K.bevelled(K.box("podface", (box_hi.x - 0.05, box_lo.y + 0.12, box_lo.z + 0.12), (box_hi.x + 0.08, box_hi.y - 0.12, box_hi.z - 0.12), "dark"), 0.03))
    for row in range(2):
        for col in range(3):
            at = (box_hi.x + 0.06, mount.y + (col - 1) * 0.55, box_lo.z + 0.6 + row * 0.75)
            add(BOX, K.place(K.along_x(K.cylinder("missile", 0.19, 0.16, "missile", 16, radius2=0.1)), at))
    return parts, J


def pose_fallen(rig, J):
    """The relic's pose: knelt down, slumped forward, the arms hanging to the ground (node: (axis, degrees) in the world)."""
    return {
        3: [("Y", -18)], 6: [("Y", -14)],          # thighs upright: on its knees
        4: [("Y", 104)], 7: [("Y", 100)],          # shins back along the ground
        5: [("Y", -30)], 8: [("Y", -30)],          # toes dug in behind
        10: [("Y", 30), ("X", 7)],                 # torso slumped forward, a little to its side
        11: [("Y", -72), ("X", -6)], 22: [("Y", -60), ("X", 10)],   # arms reaching forward to the ground
        12: [("Y", 12)], 23: [("Y", 25)],
        13: [("Y", 40)], 24: [("Y", 30)],          # hands flat
    }


def posed_world(rig, pose):
    """Each node's world matrix (export axes) in a pose: rotations about the node's origin, applied after the rest."""
    nodes = rig["nodes"]
    out = {}

    def world(i):
        if i in out:
            return out[i]
        n = nodes[i]
        rest = K.matrix(n["transform"])
        turn = Matrix.Identity(4)
        for axis, deg in pose.get(i, []):
            turn = Matrix.Rotation(math.radians(deg), 4, axis) @ turn
        # The turn is about world axes at the node: conjugate it into the node's frame.
        parent = Matrix.Identity(4) if n["parent"] < 0 or n["parent"] == i else world(n["parent"])
        base = parent @ rest
        r = base.to_3x3().normalized().to_4x4()
        out[i] = base @ (r.inverted() @ turn @ r)
        return out[i]

    for i in range(len(nodes)):
        world(i)
    return out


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
    source, path = rig_source(classic)
    rig = source["rig"]
    parts, J = build(rig)
    joined = {node: K.join(f"n{node}", objs) for node, objs in parts.items()}
    objs = list(joined.values())
    K.unwrap(objs)
    folder = os.path.join(classic, "meshy", "textures", FOLDER)
    K.bake(objs, folder, glow=True)
    tris = {node: K._triangles(o) for node, o in joined.items()}
    rest_world = [K.world_matrix(rig["nodes"], i) for i in range(len(rig["nodes"]))]

    # The eye box's node stands in the head's face now, its back centre; the eye is its front centre.
    f = FACE
    face_world = K.FLIP @ Vector((f["back"], 0, (f["low"] + f["high"]) / 2))
    torso_world = rest_world[TORSO]
    fplat_rest = torso_world.inverted() @ Matrix.Translation(face_world)
    eye = [round(f["front"] + 0.07 - f["back"], 4), 0, 0]

    def rigged(race):
        nodes = []
        maps = K.maps_of(folder, classic, race, glow=True)
        for i, n in enumerate(rig["nodes"]):
            if i == 38:      # the left launcher goes: the walker carries one box
                continue
            node = {"name": n["name"], "parent": n["parent"], "transform": n["transform"], "sprites": [], "spinners": []}
            if i == FPLAT:
                node["transform"] = [round(v, 6) for c in range(3) for v in fplat_rest.col[c][:3]] + [round(v, 6) for v in fplat_rest.col[3][:3]]
            if i == BOX:
                node["name"] = "missile_box"
            world = torso_world @ fplat_rest if i == FPLAT else rest_world[i]
            node["parts"] = [K.part(tris[i], maps, world.inverted(), GLOW)] if i in tris else []
            if i == 0:
                node["parts"] = [K.shadow(6.0, 9.0)]
            nodes.append(node)
        out = {k: v for k, v in rig.items() if k != "nodes"}
        out.update(nodes=nodes, faceplate=FPLAT, eye=eye, weapons=[{"node": BOX, "mounting": "right"}], upperBody=-1)
        return {"parts": K.flat_parts(nodes), "sprites": [], "spinners": [], "rig": out,
                "upgrade": {"recipe": "tools/blender/recipes/walker_proto.py", "rig": os.path.relpath(path, classic).replace("\\", "/")}}

    K.write(classic, ID, rigged)

    # The relic: every part in the knelt pose, as one rigid part standing on the ground.
    posed = posed_world(rig, pose_fallen(rig, J))
    posed[FPLAT] = posed[TORSO] @ fplat_rest
    moved = []
    for node, ts in tris.items():
        m = posed[node] @ (torso_world @ fplat_rest if node == FPLAT else rest_world[node]).inverted()
        turn = m.to_3x3()
        moved += [[(m @ p, (turn @ n).normalized(), t) for p, n, t in tri] for tri in ts]
    # The ground is where the knees rest; what lies lower (toes, fingers) is in the sand.
    low = min(p.z for node in (4, 7) for tri in tris[node] for p in [(posed[node] @ rest_world[node].inverted()) @ tri[0][0]])
    lift = Matrix.Translation((0, 0, -low))

    def fallen(race):
        maps = K.maps_of(folder, classic, race, glow=True)
        nodes = [
            {"name": "agf.cdf", "parent": -1, "transform": K.translation(0, 0, 0), "parts": [], "sprites": [], "spinners": []},
            {"name": "hip", "parent": 0, "transform": K.translation(0, 0, 0),
             "parts": [K.part([[(lift @ p, n, t) for p, n, t in tri] for tri in moved], maps, Matrix.Identity(4), 1.0)], "sprites": [], "spinners": []},
        ]
        return {"parts": K.flat_parts(nodes), "sprites": [], "spinners": [],
                "rig": {"nodes": nodes, "upperBody": -1, "weapons": [], "idle": [], "faceplate": -1, "eye": [0, 0, 0]},
                "upgrade": {"recipe": "tools/blender/recipes/walker_proto.py", "pose": "fallen"}}

    K.write(classic, FALLEN, fallen)
    print(f"walker_proto: {ID} and {FALLEN} written from {path}", flush=True)
    if preview:
        K.show_baked(objs, folder, glow=True)
        if K.SHEET:
            print("walker_proto sheet", K.sheet(objs, os.path.join(preview, "walker.png")), flush=True)
            return
        shots = K.preview(objs, os.path.join(preview, "walker.png"), views=((30, 10), (90, 5)))
        # The pose, for a look: move the objects as the relic has them.
        for node, o in joined.items():
            m = posed[node] @ (torso_world @ fplat_rest if node == FPLAT else rest_world[node]).inverted()
            o.matrix_world = lift @ K.FLIP @ m @ K.FLIP
        shots += K.preview(objs, os.path.join(preview, "walker_fallen.png"), views=((30, 15), (95, 3)))
        print("walker_proto previews", shots, flush=True)


if __name__ == "__main__":
    main()
