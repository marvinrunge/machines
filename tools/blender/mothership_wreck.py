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
RAGGED = 2.5         # how far the broken edge wanders along the ship, metres (the break's wall stands upright)
CELL = 1.5           # the grid the break's wall is drawn on, metres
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


def cross_section(segments):
    """The inside of the hull's cut as rectangles (y0, z0, y1, z1): the cut's edges drawn into a grid, thickened so small
    gaps in the outline close (the ship's mesh is not closed), the grid filled from outside; what the fill did not
    reach is the section. Rectangles are runs of cells along each row."""
    import numpy as np
    points = np.array([p for segment in segments for p in segment])
    low = points.min(axis=0) - 4 * CELL
    high = points.max(axis=0) + 4 * CELL
    size = np.ceil((high - low) / CELL).astype(int) + 1
    wall = np.zeros((size[1], size[0]), dtype=bool)
    for (a, b) in segments:
        a, b = np.array(a), np.array(b)
        steps = max(2, int(np.linalg.norm(b - a) / (CELL * 0.3)) + 1)
        for t in np.linspace(0, 1, steps):
            y, z = ((a + (b - a) * t) - low) / CELL
            wall[int(z), int(y)] = True
    for _ in range(2):
        grown = wall.copy()
        grown[1:, :] |= wall[:-1, :]
        grown[:-1, :] |= wall[1:, :]
        grown[:, 1:] |= wall[:, :-1]
        grown[:, :-1] |= wall[:, 1:]
        wall = grown
    outside = np.zeros_like(wall)
    stack = [(0, 0)]
    outside[0, 0] = True
    while stack:
        r, c = stack.pop()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < wall.shape[0] and 0 <= nc < wall.shape[1] and not outside[nr, nc] and not wall[nr, nc]:
                outside[nr, nc] = True
                stack.append((nr, nc))
    inside = ~outside
    # The thickened outline reaches past the hull: shrink back by the thickening, so the wall stays within the hull.
    for _ in range(2):
        shrunk = inside.copy()
        shrunk[1:, :] &= inside[:-1, :]
        shrunk[:-1, :] &= inside[1:, :]
        shrunk[:, 1:] &= inside[:, :-1]
        shrunk[:, :-1] &= inside[:, 1:]
        inside = shrunk
    rects = []
    for r in range(inside.shape[0]):
        c = 0
        while c < inside.shape[1]:
            if inside[r, c]:
                start = c
                while c < inside.shape[1] and inside[r, c]:
                    c += 1
                rects.append((low[0] + start * CELL, low[1] + r * CELL, low[0] + c * CELL, low[1] + (r + 1) * CELL))
            else:
                c += 1
    return rects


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
    # Ragged a little: the hull's points near the cut move along the ship by noise, so the edge is torn, not sawn.
    for v in bm.verts:
        near = abs(v.co.x - cut)
        if near < RAGGED * 2:
            weight = max(0.0, 1 - near / (RAGGED * 2))
            wobble = noise.noise(v.co * 0.035) * RAGGED + noise.noise(v.co * 0.11 + Vector((7, 3, 1))) * RAGGED * 0.4
            v.co.x += wobble * weight * (1 if keep_bow else -1)
    # Closed by an upright wall in the cut's plane, charred, the shape of the hull's cross-section there.
    charred = len(obj.data.materials)
    obj.data.materials.append(charred_material())
    segments = [((e.verts[0].co.y, e.verts[0].co.z), (e.verts[1].co.y, e.verts[1].co.z)) for e in cut_edges]
    outward = 1 if keep_bow else -1
    for (y0, z0, y1, z1) in cross_section(segments):
        corners = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        if outward < 0:
            corners.reverse()
        verts = [bm.verts.new((cut, y, z)) for y, z in corners]
        face = bm.faces.new(verts)
        face.material_index = charred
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


def spots(obj, target):
    """Where the wreck burns and smokes, written beside the prop (<name>.spots.json) for the map's maker to set effects
    on: the break (the middle of its walls, high up, where the smoke column rises) and fires on the hull's upward faces,
    most near the break, a few further off, none closer than 45 m to another. Points are the prop's frame in Godot's axes
    (x, y up, z), metres, as the scenario turns and sets the prop."""
    import json
    import random
    random.seed(7)
    hull, charred = 0, next(i for i, m in enumerate(obj.data.materials) if m and m.name.startswith("wreck_charred"))
    walls = [f for f in obj.data.polygons if f.material_index == charred and f.normal.length > 0]
    middle = sum((f.center for f in walls), Vector()) / max(len(walls), 1)
    top = max((f.center.z for f in walls), default=middle.z)
    source = Vector((middle.x, middle.y, middle.z + 0.6 * (top - middle.z)))
    faces = [f for f in obj.data.polygons if f.material_index == hull and f.normal.z > 0.6 and f.center.z > 8 and f.area > 4]
    random.shuffle(faces)
    chosen = []
    for near, count in ((True, 7), (False, 5)):
        for f in faces:
            if len([c for c in chosen if c[1] == near]) >= count:
                break
            close = abs(f.center.x - source.x) < 140
            if close != near or any((f.center - c[0]).length < 45 for c in chosen):
                continue
            chosen.append((f.center.copy(), near))
    godot = lambda v: [round(v.x, 2), round(v.z, 2), round(-v.y, 2)]
    data = {"smoke": godot(source), "fires": [godot(c) + [34 if near else 22] for c, near in chosen]}
    path = target.rsplit(".", 1)[0] + ".spots.json"
    with open(path, "w", encoding="utf-8") as out:
        json.dump(data, out, indent=1)
    print(f"SPOTS smoke at {data['smoke']}, {len(data['fires'])} fires -> {path}")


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
    spots(wreck, target)


main()
