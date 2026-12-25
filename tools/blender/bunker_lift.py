"""Puts a small lift cabin behind the bunker entrance's doorway (headless Blender 5.2):

    blender -b --factory-startup --python tools/blender/bunker_lift.py

User 2026-12-16: behind the door "soll da nicht einfach nur eine schwarze Fläche sein ... sondern ein kleiner Raum, der
aussieht wie ein Aufzug ... einfach 3 Wände, eine Decke, Boden mit flachen Texturen", from the textures the bunker's
inside is built with. Reads game/assets/story/props/bunker_entry.glb as bunker_door.py left it (or this script did),
takes the dark passage (or the cabin of a run before) out, and with it the model's own dark plate that stood across the
doorway in front of it, and sets the cabin in: five flat faces textured with
tools/blender/control_textures (tiles_b on the floor, spine2_b on the walls, rust_b on the
ceiling) and a lamp panel in the ceiling that glows. Blender's axes: x across, -y the front (the GLB's +z), z up."""
from pathlib import Path

import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parents[2]
PROPS = REPO / "game" / "assets" / "story" / "props"
TEXTURES = REPO / "tools" / "blender" / "control_textures"
# From the doorway back into the body; the sim's free ground in there is one cell (x -2..2, back to 4 m), so the back wall
# stands behind it. The floor lies at the doorway's sill.
LO, HI = Vector((-2.95, -1.75, 0.76)), Vector((2.95, 5.2, 4.5))
OURS = ("passage_steel", "lift_")


def material(name, image=None, glow=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Metallic"].default_value = 0.0
    if glow:
        bsdf.inputs["Base Color"].default_value = (*glow, 1)
        bsdf.inputs["Emission Color"].default_value = (*glow, 1)
        bsdf.inputs["Emission Strength"].default_value = 1.0
        return mat
    picture = bpy.data.images.load(str(TEXTURES / f"{image}.jpg"))
    picture.scale(1024, 1024)
    picture.pack()
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = picture
    mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def cabin():
    x0, y0, z0, x1, y1, z1 = *LO, *HI
    w, d, h = x1 - x0, y1 - y0, z1 - z0
    tiles, side, back, roof = (material(f"lift_{n}", t) for n, t in (("floor", "tiles_b"), ("side", "spine2_b"), ("back", "spine2_b"), ("roof", "rust_b")))
    lamp = material("lift_lamp", glow=(1.0, 0.82, 0.6))
    # Each face's corners from its bottom left as seen from inside, its material and how often the texture runs across and up.
    faces = [
        ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], tiles, w / 3, d / 3.5),
        ([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], roof, w / 3, d / 3.5),
        ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], side, 2, 1),
        ([(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)], side, 2, 1),
        ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], back, 2, 1),
        ([(-1.1, 1.0, z1 - 0.03), (-1.1, 2.4, z1 - 0.03), (1.1, 2.4, z1 - 0.03), (1.1, 1.0, z1 - 0.03)], lamp, 1, 1),
    ]
    mesh = bpy.data.meshes.new("lift")
    mesh.from_pydata([v for f in faces for v in f[0]], [], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(faces))])
    uv = mesh.uv_layers.new()
    middle = (LO + HI) / 2
    for i, (poly, (_, mat, across, up)) in enumerate(zip(mesh.polygons, faces)):
        mesh.materials.append(mat)
        poly.material_index = i
        for loop, (u, v) in zip(poly.loop_indices, ((0, 0), (across, 0), (across, up), (0, up))):
            uv.data[loop].uv = (u, v)
    mesh.update()
    for poly in mesh.polygons:
        if poly.normal.dot(middle - poly.center) < 0:
            poly.flip()
    ob = bpy.data.objects.new("lift", mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def plate(face):
    """The model's own backing of the doorway: large triangles (and a sliver between them) standing across it, 6.6 m wide, that hid all behind them."""
    xs = [v.co.x for v in face.verts]
    return (min(xs) < -3 and max(xs) > 3 and max(v.co.z for v in face.verts) - min(v.co.z for v in face.verts) > 3
            and all(abs(v.co.x) < 3.5 and -1.5 < v.co.y < -0.5 and 0.3 < v.co.z < 5.1 for v in face.verts))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(PROPS / "bunker_entry.glb"))
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    body = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ours = {i for i, slot in enumerate(body.material_slots) if slot.material and slot.material.name.startswith(OURS)}
    if not ours:
        raise SystemExit("no passage and no cabin in bunker_entry.glb: run bunker_door.py first")
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(body.data)
    gone = [f for f in bm.faces if f.material_index in ours or plate(f)]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(body.data)
    bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.ops.object.material_slot_remove_unused()
    # Their UV layers go together by name.
    lift = cabin()
    lift.data.uv_layers[0].name = body.data.uv_layers[0].name
    lift.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    body.name = "bunker_entry"
    # The whole sits within the body: nothing of the cabin may stand out of the sloping walls.
    bpy.ops.export_scene.gltf(filepath=str(PROPS / "bunker_entry.glb"), export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_image_format="JPEG", export_jpeg_quality=90, export_cameras=False, export_lights=False,
                              export_animations=False)
    print(f"entrance: {len(gone)} faces out, {sum(len(p.vertices) - 2 for p in body.data.polygons)} tris with the cabin")


main()
