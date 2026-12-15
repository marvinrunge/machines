"""Takes the bunker entrance's two door leaves out as a prop of their own, to be shot open (headless Blender 5.2):

    blender -b --factory-startup --python tools/blender/bunker_door.py

Run once after tools/blender/prop_pack.py has packed bunker_entry (a second run finds no leaves and stops) (user 2026-12-15: "Ja, Tür abtrennen"; Meshy T2.5 builds the
leaves as loose parts of their own). Reads game/assets/story/props/bunker_entry.glb and writes:
  - bunker_door.glb: the two leaves and their badge, every loose part lying wholly inside the doorway's box, in the
    entrance's own frame (origin at the entrance's bottom centre), so the door artefact stands at the entrance's point;
  - bunker_entry.glb again: the rest, with a dark passage set into the doorway where the leaves were (the model is hollow
    behind them), floor, walls and ceiling going back into the body and a back wall, so an open door shows a way in.
  - and mends a hole Meshy left: the front slope over the doorway has only its left half, a triangle of 8.7 m², so one
    looked through to the hollow inside on the right (user 2026-12-15: "was ist das ???"); its mirror across the
    middle fills the right, with the same texture.
Both keep prop_pack's export settings. Blender's axes: x across, -y the front (the GLB's +z), z up."""
import json
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parents[2]
PROPS = REPO / "game" / "assets" / "story" / "props"
# The doorway in the packed entrance (metres, Blender axes), measured from its loose parts: the leaves stand at y -2.57 to
# -2.23, x -2.82 to 2.92, z 0.89 to 4.64; a part wholly inside this box is the door's.
DOOR_BOX = (Vector((-3.0, -2.62, 0.85)), Vector((3.0, -2.18, 4.7)))
# The passage behind the door: as wide and high as the opening, back to this depth.
PASSAGE = (Vector((-2.85, -2.25, 0.9)), Vector((2.95, 3.5, 4.65)))


def load():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(PROPS / "bunker_entry.glb"))
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in [o for o in bpy.data.objects if o.type != "MESH"]:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    whole = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return whole


def inside(ob, box):
    lo, hi = box
    return all(lo[i] <= (ob.matrix_world @ v.co)[i] <= hi[i] for v in ob.data.vertices for i in range(3))


def join(objects, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    return ob


def passage(material):
    """Floor, walls, ceiling and back of the way in, facing inwards."""
    lo, hi = PASSAGE
    x0, y0, z0, x1, y1, z1 = lo.x, lo.y, lo.z, hi.x, hi.y, hi.z
    verts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7)]
    mesh = bpy.data.meshes.new("passage")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    # Facing inwards: towards the passage's middle.
    middle = (lo + hi) / 2
    for poly in mesh.polygons:
        if poly.normal.dot(middle - poly.center) < 0:
            poly.flip()
    mesh.materials.append(material)
    mesh.uv_layers.new()
    ob = bpy.data.objects.new("passage", mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def mend_front_slope(ob):
    """The front slope's missing right half: the left half's triangle mirrored across x = 0, wound the other way."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uv = bm.loops.layers.uv.active
    left = [f for f in bm.faces if f.calc_area() > 5 and f.normal.y < -0.8 and 0.3 < f.normal.z < 0.5
            and f.calc_center_median().x < 0 and f.calc_center_median().z > 5]
    if len(left) != 1:
        raise SystemExit(f"found {len(left)} halves of the front slope")
    face = left[0]
    loops = list(reversed(face.loops))
    verts = [bm.verts.new((l.vert.co.x * -1, l.vert.co.y, l.vert.co.z)) for l in loops]
    new = bm.faces.new(verts)
    new.material_index = face.material_index
    for target, source in zip(new.loops, loops):
        target[uv].uv = source[uv].uv
    new.normal_update()
    facing = tuple(new.normal)
    bm.to_mesh(ob.data)
    bm.free()
    return facing


def dark_steel():
    mat = bpy.data.materials.new("passage_steel")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.035, 0.034, 0.033, 1)
    bsdf.inputs["Metallic"].default_value = 0.4
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat


def export(name, objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(PROPS / f"{name}.glb"), export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_image_format="AUTO", export_cameras=False,
                              export_lights=False, export_animations=False)


def sidecar(name, ob, note):
    points = [ob.matrix_world @ v.co for v in ob.data.vertices]
    lo = Vector([min(p[i] for p in points) for i in range(3)])
    hi = Vector([max(p[i] for p in points) for i in range(3)])
    # The GLB's frame: x across, y up, z out of the front (Blender's -y).
    car = {"name": name, "frame": "GLB frame: metres, y up, the front faces +Z, origin at the entrance's bottom centre",
           "bounds": {"min": [round(lo.x, 3), round(lo.z, 3), round(-hi.y, 3)], "max": [round(hi.x, 3), round(hi.z, 3), round(-lo.y, 3)]},
           "tris": sum(len(p.vertices) - 2 for p in ob.data.polygons), "note": note}
    (PROPS / f"{name}.json").write_text(json.dumps(car, indent=2) + "\n", "utf-8")
    return lo, hi


def main():
    whole = load()
    bpy.ops.object.select_all(action="DESELECT")
    whole.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
    parts = [o for o in bpy.data.objects if o.type == "MESH"]
    leaves = [o for o in parts if inside(o, DOOR_BOX)]
    rest = [o for o in parts if o not in leaves]
    if len(leaves) < 2:
        raise SystemExit(f"found {len(leaves)} door parts; is bunker_entry.glb prop_pack's?")
    door = join(leaves, "bunker_door")
    body = join(rest, "bunker_entry")
    print("mended the front slope, facing", tuple(round(v, 2) for v in mend_front_slope(body)))
    way = passage(dark_steel())
    export("bunker_door", [door])
    lo, hi = sidecar("bunker_door", door, "the entrance's two door leaves (tools/blender/bunker_door.py), in the entrance's frame")
    print(f"door: {len(leaves)} parts, x {lo.x:.2f}..{hi.x:.2f}  front {-hi.y:.2f}..{-lo.y:.2f}  z {lo.z:.2f}..{hi.z:.2f}")
    body = join([body, way], "bunker_entry")
    export("bunker_entry", [body])
    print(f"entrance: {sum(len(p.vertices) - 2 for p in body.data.polygons)} tris with the passage")


main()
