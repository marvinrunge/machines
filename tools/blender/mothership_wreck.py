"""The mothership's wreck in the crater of act 1 (Wracköde), made from the mothership of the cutscene "Abwurf"
(game/assets/story/space/mothership.glb): broken in two behind the bow, the pieces tipped, rolled and sunk into the
crater's floor, and written as one prop (game/assets/story/props/mothership_wreck.glb) for the scenario to set down.

    blender --background --factory-startup --python tools/blender/mothership_wreck.py -- <mothership.glb> <wreck.glb>

It is only ever seen from afar (the crater keeps everyone out, data/planets/wrackoede), so it keeps the ship's own
triangles and texture and adds nothing but the break: a ragged cut through the hull, closed by a charred face.

The prop's frame, as every story prop's: metres, y up, origin where the crater's floor is to meet it. The ship's nose
points along -x (Blender's frame; the scenario turns the prop towards the north-east, where the ship was heading).
"""
import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

SCALE = 0.7          # 1200 m would not fit the 970 m crater; from afar nobody measures it
CUT = -50.0          # where the hull broke, metres along the ship before scaling (nose at -600)
RAGGED = 9.0         # how far the broken edge wanders along the ship, metres
GAP = 18.0           # between the two pieces, metres

# Each piece: where its middle lies along the wreck (x, y), its turn about the vertical (degrees), its pitch (nose down
# positive), its roll, and how deep its lowest point lies under the crater's floor (metres).
PIECES = {
    "bow": dict(yaw=-6.0, pitch=13.0, roll=7.0, sink=80.0),
    "stern": dict(yaw=11.0, pitch=-5.0, roll=-21.0, sink=72.0),
}


def arguments():
    args = sys.argv[sys.argv.index("--") + 1:]
    return args[0], args[1]


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    ship = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ship.data.transform(Matrix.Scale(SCALE, 4))
    return ship


def weathered(obj, tint):
    """Darkens and dusts the hull's paint: its picture multiplied by a sooty sand colour (glTF's base colour factor)."""
    for material in obj.data.materials:
        if not material or not material.use_nodes:
            continue
        nodes, links = material.node_tree.nodes, material.node_tree.links
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None or not bsdf.inputs["Base Color"].links:
            continue
        source = bsdf.inputs["Base Color"].links[0].from_socket
        mix = nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        links.new(source, mix.inputs[6])
        mix.inputs[7].default_value = (*tint, 1.0)
        links.new(mix.outputs[2], bsdf.inputs["Base Color"])


def charred_material():
    material = bpy.data.materials.new("wreck_charred")
    material.use_nodes = True
    bsdf = material.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.045, 0.038, 0.034, 1)
    bsdf.inputs["Roughness"].default_value = 0.9
    bsdf.inputs["Metallic"].default_value = 0.3
    return material


def inside(obj):
    """Lines the hull with its own faces turned inward, sooty dark: props are drawn from the front only, so through the
    break (whose cut the ship's mesh, not being closed, will not always let be filled) one looked into the hull and out
    through its far side. Now the inside of the far wall shows, charred."""
    material = bpy.data.materials.new("wreck_inside")
    material.use_nodes = True
    bsdf = material.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.03, 0.026, 0.024, 1)
    bsdf.inputs["Roughness"].default_value = 0.95
    bsdf.inputs["Metallic"].default_value = 0.0
    obj.data.materials.append(material)
    index = len(obj.data.materials) - 1
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    lining = bmesh.ops.duplicate(bm, geom=bm.faces[:])["geom"]
    faces = [f for f in lining if isinstance(f, bmesh.types.BMFace)]
    bmesh.ops.reverse_faces(bm, faces=faces)
    for face in faces:
        face.material_index = index
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()


def piece(ship, name, keep_bow, cut):
    """A copy of the ship cut at x = cut (keeping the bow's side or the stern's), its broken edge ragged and closed."""
    obj = ship.copy()
    obj.data = ship.data.copy()
    obj.name = name
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    # Bow: keep x < cut (the plane's normal points to the stern, the outer side cleared).
    normal = Vector((1, 0, 0)) if keep_bow else Vector((-1, 0, 0))
    result = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector((cut, 0, 0)), plane_no=normal, clear_outer=True)
    cut_edges = [e for e in result["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    # Close the opening: the hull is open at the cut, and props are drawn from the front only.
    filled = bmesh.ops.holes_fill(bm, edges=cut_edges, sides=0)
    charred = len(obj.data.materials)
    obj.data.materials.append(charred_material())
    cap_faces = filled["faces"]
    for face in cap_faces:
        face.material_index = charred
    bmesh.ops.triangulate(bm, faces=cap_faces)
    # Ragged: every point near the cut moves along the ship by noise, the cap's own points the most.
    cap_verts = {v for f in bm.faces if f.material_index == charred for v in f.verts}
    for v in bm.verts:
        near = abs(v.co.x - cut)
        if near < RAGGED * 2 or v in cap_verts:
            weight = 1.0 if v in cap_verts else max(0.0, 1 - near / (RAGGED * 2))
            wobble = noise.noise(v.co * 0.035) * RAGGED + noise.noise(v.co * 0.11 + Vector((7, 3, 1))) * RAGGED * 0.4
            v.co.x += wobble * weight * (1 if keep_bow else -1)
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def settle(obj, yaw, pitch, roll, sink, at_x):
    """Turns the piece about its own middle, sets its middle at (at_x, 0) and sinks its lowest point under the floor."""
    # From the points themselves: the object's bounding box is still the whole ship's until the scene updates.
    points = [v.co for v in obj.data.vertices]
    centre = Vector([(min(p[i] for p in points) + max(p[i] for p in points)) / 2 for i in range(3)])
    obj.data.transform(Matrix.Translation(-centre))
    # Pitch about y (nose, at -x, goes down for positive pitch), roll about x, yaw about z.
    turn = (Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(-pitch), 4, "Y")
            @ Matrix.Rotation(math.radians(roll), 4, "X"))
    obj.data.transform(turn)
    lowest = min(v.co.z for v in obj.data.vertices)
    obj.data.transform(Matrix.Translation(Vector((at_x, 0, -lowest - sink))))


def main():
    source, target = arguments()
    ship = load(source)
    # Burnt in the fall and dusted by the storms since: the red is dull, a little brown.
    weathered(ship, (0.58, 0.47, 0.40))
    cut = CUT * SCALE
    bow = piece(ship, "bow", True, cut)
    stern = piece(ship, "stern", False, cut)
    bpy.data.objects.remove(ship)
    bow_length = max(v.co.x for v in bow.data.vertices) - min(v.co.x for v in bow.data.vertices)
    stern_length = max(v.co.x for v in stern.data.vertices) - min(v.co.x for v in stern.data.vertices)
    # The two pieces lie one behind the other along the wreck, bow ahead (-x), a gap between them; the whole is centred.
    span = bow_length + GAP + stern_length
    settle(bow, at_x=-span / 2 + bow_length / 2, **PIECES["bow"])
    settle(stern, at_x=span / 2 - stern_length / 2, **PIECES["stern"])
    # One mesh, so the story's props take it as one (Props.Load uses the first mesh of a file).
    bpy.ops.object.select_all(action="DESELECT")
    bow.select_set(True)
    stern.select_set(True)
    bpy.context.view_layer.objects.active = bow
    bpy.ops.object.join()
    wreck = bpy.context.view_layer.objects.active
    wreck.name = "mothership_wreck"
    inside(wreck)
    xs = [v.co.x for v in wreck.data.vertices]
    ys = [v.co.y for v in wreck.data.vertices]
    zs = [v.co.z for v in wreck.data.vertices]
    print(f"WRECK {len(wreck.data.polygons)} faces, x {min(xs):.0f}..{max(xs):.0f}, y {min(ys):.0f}..{max(ys):.0f}, "
          f"z {min(zs):.0f}..{max(zs):.0f}")
    bpy.ops.export_scene.gltf(filepath=target, export_format="GLB", use_selection=True, export_apply=True,
                              export_image_format="AUTO")


main()
