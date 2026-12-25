"""The control kit's ceiling, for the decks that are shut above (headless Blender 5.2):

    blender -b --factory-startup --python tools/blender/control_ceiling.py

User 2026-12-16, of the bunker: "ich will das es auch eine decke gibt". The kit itself (control_kit.py) has none, as the
original's "control" is open above; a deck asks for this one with the line "roof" in its look (DeckLook.Roof). One module 4 m
square and 1 m high, the underside at 0: riveted plates (rust_b) set back 0.6 m between beams that run along all four edges
(each module carries half of them), a rib across the middle, and a pair of pipes hung under the plates that run on from
module to module. Every depth is geometry, the textures are the kit's own (tools/blender/control_textures, here 1024 px).
Writes game/assets/story/props/ctrl_ceiling.glb and .json. Blender's axes: z up, the front -y."""
import json
import math
from pathlib import Path

import bpy

REPO = Path(__file__).resolve().parents[2]
PROPS = REPO / "game" / "assets" / "story" / "props"
TEXTURES = REPO / "tools" / "blender" / "control_textures"
PLATE, BEAM, RIB = 0.6, 0.24, 0.1  # where the plates lie; half a beam's and half the rib's width
PIPES = ((-1.05, 0.14), (-0.65, 0.09), (1.2, 0.11))  # x, radius


def material(name, image):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.8
    bsdf.inputs["Metallic"].default_value = 0.0
    picture = bpy.data.images.load(str(TEXTURES / f"{image}.jpg"))
    picture.scale(1024, 1024)
    picture.pack()
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = picture
    mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


verts, faces, uvs, smooth = [], [], [], []


def quad(corners, uv, round_=False):
    first = len(verts)
    verts.extend(corners)
    faces.append(tuple(range(first, first + len(corners))))
    uvs.append(uv)
    smooth.append(round_)


def box(x0, x1, y0, y1, z0, z1, span, sides="-x+x-y+y-z"):
    """A beam without its top; span: metres one copy of the texture covers."""
    s = 1 / span
    if "-z" in sides:
        quad([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], [(x0 * s, y1 * s), (x1 * s, y1 * s), (x1 * s, y0 * s), (x0 * s, y0 * s)])
    if "-x" in sides:
        quad([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], [(y1 * s, z0 * s), (y0 * s, z0 * s), (y0 * s, z1 * s), (y1 * s, z1 * s)])
    if "+x" in sides:
        quad([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], [(y0 * s, z0 * s), (y1 * s, z0 * s), (y1 * s, z1 * s), (y0 * s, z1 * s)])
    if "-y" in sides:
        quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], [(x0 * s, z0 * s), (x1 * s, z0 * s), (x1 * s, z1 * s), (x0 * s, z1 * s)])
    if "+y" in sides:
        quad([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], [(x1 * s, z0 * s), (x0 * s, z0 * s), (x0 * s, z1 * s), (x1 * s, z1 * s)])


def pipe(x, radius, z, n=10):
    for i in range(n):
        a, b = (2 * math.pi * k / n for k in (i, i + 1))
        p, q = ((x + radius * math.cos(t), z + radius * math.sin(t)) for t in (a, b))
        u, v = i / n * 0.5, (i + 1) / n * 0.5
        quad([(p[0], 2, p[1]), (p[0], -2, p[1]), (q[0], -2, q[1]), (q[0], 2, q[1])], [(u, 1), (u, 0), (v, 0), (v, 1)], True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rust = material("ctrl_ceiling_rust", "rust_b")
    # The plates, one copy of the texture (four riveted plates) over the module; and the module's black top.
    quad([(-2, 2, PLATE), (2, 2, PLATE), (2, -2, PLATE), (-2, -2, PLATE)], [(0, 1), (1, 1), (1, 0), (0, 0)])
    quad([(-2, -2, 1), (2, -2, 1), (2, 2, 1), (-2, 2, 1)], [(0, 0), (0.01, 0), (0.01, 0.01), (0, 0.01)])
    # Half a beam along each edge: along y the full depth, along x a little less, so the crossing reads.
    box(-2, -2 + BEAM, -2, 2, 0, PLATE, 2, "+x-z")
    box(2 - BEAM, 2, -2, 2, 0, PLATE, 2, "-x-z")
    box(-2 + BEAM, 2 - BEAM, -2, -2 + BEAM, 0.08, PLATE, 2, "+y-z")
    box(-2 + BEAM, 2 - BEAM, 2 - BEAM, 2, 0.08, PLATE, 2, "-y-z")
    # The rib across the middle of the plates, and the pipes through it.
    box(-2 + BEAM, 2 - BEAM, -RIB, RIB, 0.4, PLATE, 2, "-y+y-z")
    for x, radius in PIPES:
        pipe(x, radius, 0.36)
    mesh = bpy.data.meshes.new("ctrl_ceiling")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(rust)
    layer = mesh.uv_layers.new()
    for poly, uv, round_ in zip(mesh.polygons, uvs, smooth):
        poly.use_smooth = round_
        for loop, coord in zip(poly.loop_indices, uv):
            layer.data[loop].uv = coord
    mesh.update()
    # Every face looks at the room: plates and beams' undersides down (the top alone up).
    up = [p for p in mesh.polygons if not p.use_smooth and abs(p.normal.z) > 0.9 and (p.normal.z > 0) != (p.center.z > 0.9)]
    if up:
        raise SystemExit(f"{len(up)} faces look the wrong way")
    ob = bpy.data.objects.new("ctrl_ceiling", mesh)
    bpy.context.scene.collection.objects.link(ob)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=[v for f in bm.faces if f.smooth for v in f.verts], dist=1e-4)
    bm.to_mesh(mesh)
    bm.free()
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=str(PROPS / "ctrl_ceiling.glb"), export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                              export_image_format="JPEG", export_jpeg_quality=90, export_cameras=False, export_lights=False, export_animations=False)
    tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
    card = {"name": "ctrl_ceiling", "kind": "kit", "frame": "GLB frame: metres, y up, the front faces +Z, origin at the bottom centre",
            "bounds": {"min": [-2.0, 0.0, -2.0], "max": [2.0, 1.0, 2.0]}, "height": 1.0, "tris": tris,
            "source": "tools/blender/control_ceiling.py: plates, beams and pipes as geometry, control's rust_b redrawn by Gemini",
            "note": "only for decks whose look says roof (DeckLook.Roof)"}
    (PROPS / "ctrl_ceiling.json").write_text(json.dumps(card, indent=2) + "\n", "utf-8")
    print("ceiling written", tris, "tris")


main()
