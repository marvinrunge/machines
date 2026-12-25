"""The deck kit in the style of the original's "control" planet, flat (headless Blender 5.2):

    blender -b --factory-startup --python tools/blender/control_kit.py

User 2026-12-15: the tomb is built "mit den flachen Wänden wie im Original" first, then its textures are redrawn with
Gemini and swapped in, then the walls get depth in Blender with flat edges where they meet. This is the first step: plain
boxes the size of the ship's kit (game/assets/story/props/kit_*.json), each face textured with one of control's own
textures as the original lays them (tools: classic/planets/control/terrain.json): the floors' plates (tiles_b, floor_b),
the walls' machinery (spine_b, spine2_b) over their whole height, the pillars' pipes (stpip_b), rusted steel on the
corner columns (rust_b); every face out of sight black, as control's walls are black above. No ceiling: control is open
above, black. A deck whose look says "kit control" is built from these (Props.Get, DeckLook.Kit).

The textures are control's own redrawn by Gemini from the originals (tools/blender/control_textures, 2048 px; user
2026-12-15: "dann mit Gemini neu malen und ersetzen"), each in the same layout; with --original the originals from the
player's own copy of the game (classic/game_path.txt) instead, for comparison only, as they may not be shipped. Writes
game/assets/story/props/ctrl_*.glb in the props' frame (metres, y up, the front +Z, the origin at the bottom centre;
Blender's front is -Y). tools/blender/control_relief.py, run after this, gives the walls, pillar, columns and crate depth."""
import json
import sys
from pathlib import Path

import bpy

REPO = Path(__file__).resolve().parents[2]
PROPS = REPO / "game" / "assets" / "story" / "props"
GAME = Path((REPO / "classic" / "game_path.txt").read_text().strip())
ORIGINAL = "--original" in sys.argv
TEXTURES = GAME / "models" / "planet" / "control" / "texture4" if ORIGINAL else REPO / "tools" / "blender" / "control_textures"


def texture(name):
    for path in TEXTURES.iterdir():
        if path.stem.lower() == name.lower():
            return path
    raise SystemExit(f"no {name} in {TEXTURES}")


def material(name, image=None, colour=(0.012, 0.011, 0.010)):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Metallic"].default_value = 0.0
    if image is None:
        bsdf.inputs["Base Color"].default_value = (*colour, 1)
    else:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(texture(image)))
        mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def box(name, lo, hi, faces):
    """A box from lo to hi (Blender axes); faces maps a side (front -y, back +y, left -x, right +x, top, bottom) to
    (material, how many metres one copy of its texture spans across, up) or a material alone (stretched once)."""
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    # Each side's corners, counter-clockwise seen from outside, starting bottom left; with its width and height.
    sides = {
        "front": ((0, 1, 5, 4), x1 - x0, z1 - z0),
        "back": ((2, 3, 7, 6), x1 - x0, z1 - z0),
        "left": ((3, 0, 4, 7), y1 - y0, z1 - z0),
        "right": ((1, 2, 6, 5), y1 - y0, z1 - z0),
        "top": ((4, 5, 6, 7), x1 - x0, y1 - y0),
        "bottom": ((3, 2, 1, 0), x1 - x0, y1 - y0),
    }
    mesh = bpy.data.meshes.new(name)
    mats = []
    polys = []
    for side, (corners, width, height) in sides.items():
        spec = faces.get(side, faces.get("rest"))
        mat, span = (spec, None) if not isinstance(spec, tuple) else (spec[0], spec[1:])
        if mat not in mats:
            mats.append(mat)
        su, sv = (width / span[0], height / span[1]) if span else (1, 1)
        polys.append((corners, mats.index(mat), [(0, 0), (su, 0), (su, sv), (0, sv)]))
    mesh.from_pydata(v, [], [p[0] for p in polys])
    for m in mats:
        mesh.materials.append(m)
    uv = mesh.uv_layers.new()
    for poly, (_, index, uvs) in zip(mesh.polygons, polys):
        poly.material_index = index
        for loop, coord in zip(poly.loop_indices, uvs):
            uv.data[loop].uv = coord
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def export(ob, note):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=str(PROPS / f"{ob.name}.glb"), export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_image_format="AUTO", export_cameras=False, export_lights=False,
                              export_animations=False)
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    car = {"name": ob.name, "kind": "kit", "frame": "GLB frame: metres, y up, the front faces +Z, origin at the bottom centre",
           "bounds": {"min": [round(lo[0], 3), round(lo[2], 3), round(-hi[1], 3)], "max": [round(hi[0], 3), round(hi[2], 3), round(-lo[1], 3)]},
           "height": round(hi[2] - lo[2], 3), "tris": sum(len(p.vertices) - 2 for p in ob.data.polygons),
           "source": "tools/blender/control_kit.py: flat, " + ("the original's control textures (the player's copy)" if ORIGINAL else "control's textures redrawn by Gemini"), "note": note}
    (PROPS / f"{ob.name}.json").write_text(json.dumps(car, indent=2) + "\n", "utf-8")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    black = material("ctrl_black")
    tiles, floor = material("ctrl_tiles", "tiles_b"), material("ctrl_floor_plates", "floor_b")
    spine, spine2 = material("ctrl_spine", "spine_b"), material("ctrl_spine2", "spine2_b")
    rust, pipes = material("ctrl_rust", "rust_b"), material("ctrl_pipes", "stpip_b")
    # Floors: 4 m square, 0.3 m thick, one copy of the plates on each.
    export(box("ctrl_floor", (-2, -2, 0), (2, 2, 0.3), {"top": tiles, "rest": black}), "control's tiles_b")
    export(box("ctrl_floor_grate", (-2, -2, 0), (2, 2, 0.3), {"top": floor, "rest": black}), "control's floor_b")
    # Walls: 4 m wide, 8 (low: 4) m high, 1 m deep, the front at -0.5 m (Blender's +y back); the texture once over the face.
    export(box("ctrl_wall", (-2, -0.5, 0), (2, 0.5, 8), {"front": spine, "rest": black}), "control's spine_b")
    export(box("ctrl_wall_plain", (-2, -0.5, 0), (2, 0.5, 8), {"front": spine2, "rest": black}), "control's spine2_b")
    export(box("ctrl_wall_low", (-2, -0.5, 0), (2, 0.5, 4), {"front": spine2, "rest": black}), "control's spine2_b")
    # Corner columns as the ship's kit has them (-0.4 to 0.14 m), rusted steel; a pillar 1 m square of pipes.
    for name, height in (("ctrl_wall_corner", 8), ("ctrl_wall_low_corner", 4)):
        export(box(name, (-0.4, -0.14, 0), (0.14, 0.4, height), {"front": (rust, 1, 2), "right": (rust, 1, 2), "left": (rust, 1, 2),
                                                                  "back": (rust, 1, 2), "rest": black}), "control's rust_b")
    export(box("ctrl_pillar", (-0.5, -0.5, 0), (0.5, 0.5, 8), {"front": (pipes, 1, 4), "back": (pipes, 1, 4), "left": (pipes, 1, 4),
                                                              "right": (pipes, 1, 4), "rest": black}), "control's stpip_b")
    # In place of the ship's crates (user 2026-12-15: "Nutze nicht die neuen Kisten"): a block of control's machinery the
    # size of crate_large (3 m along, 2.2 deep, 2.1 high), its pipes on the long sides, rusted plate on the ends and on top.
    export(box("ctrl_crate_large", (-1.5, -1.1, 0), (1.5, 1.1, 2.1), {"front": (pipes, 3, 2.1), "back": (pipes, 3, 2.1),
                                                                    "left": (rust, 2.2, 2.1), "right": (rust, 2.2, 2.1),
                                                                    "top": (rust, 1.5, 1.1), "rest": black}), "control's stpip_b and rust_b")
    print("control kit written")


main()
