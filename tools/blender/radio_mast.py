"""The old radio mast on the mesa of act 1 (Wracköde), built from numbers: a lattice tower of four legs tapering to its top,
braced crosswise on every face, banded red and white as masts are (faded), with a platform, two dishes and a few panel
antennas near its top, a beacon on its pole, and the equipment cabinet between its legs whose panel the Locator hacks.

    blender --background --factory-startup --python tools/blender/radio_mast.py -- game/assets/story/props/radio_mast.glb

Writes the prop and its sidecar (radio_mast.json), as every story prop: metres, y up, the front (the cabinet's panel) facing
+Z, the origin at the bottom centre. The scenario sets it as an artefact (tools/planet-maker/wrackoede.py, radio_mast) whose
box is 5 by 5 m and 48 m high; the whole mast keeps within that box, so the game fits it unstretched.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HEIGHT = 42.0        # the lattice's top; the pole and its beacon go on to POLE_TOP
POLE_TOP = 48.0
BASE = 2.2           # half the legs' spread at the foot
TOP = 0.55           # ... and at the lattice's top
SEGMENT = 3.5        # the bracing's panels
BAND = 7.0           # the paint's bands


def target():
    args = sys.argv[sys.argv.index("--") + 1:]
    return Path(args[0])


def material(name, colour, roughness=0.85, metallic=0.2, emission=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*colour, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = 1.0
    return m


def half(z):
    """Half the legs' spread at a height."""
    return BASE + (TOP - BASE) * min(z / HEIGHT, 1)


class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.materials = []

    def slot(self, m):
        if m not in self.materials:
            self.materials.append(m)
        return self.materials.index(m)

    def box(self, centre, size, m, turn=Matrix.Identity(3)):
        """A box of a size (x, y, z) about its centre, turned."""
        result = bmesh.ops.create_cube(self.bm, size=1.0)
        verts = result["verts"]
        transform = Matrix.Translation(Vector(centre)) @ turn.to_4x4() @ Matrix.Diagonal((*size, 1))
        bmesh.ops.transform(self.bm, matrix=transform, verts=verts)
        faces = {f for v in verts for f in v.link_faces}
        for f in faces:
            f.material_index = self.slot(m)

    def beam(self, a, b, thickness, m):
        """A square beam from a to b."""
        a, b = Vector(a), Vector(b)
        along = b - a
        length = along.length
        if length < 1e-4:
            return
        z = along.normalized()
        x = z.cross(Vector((0, 0, 1)))
        if x.length < 1e-3:
            x = Vector((1, 0, 0))
        x.normalize()
        y = z.cross(x)
        turn = Matrix((x, y, z)).transposed()
        self.box((a + b) / 2, (thickness, thickness, length), m, turn)

    def cylinder(self, centre, radius, depth, m, axis=Vector((0, 0, 1)), segments=12, cone_radius=None):
        r2 = radius if cone_radius is None else cone_radius
        result = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segments, radius1=radius, radius2=r2, depth=depth)
        verts = result["verts"]
        up = Vector((0, 0, 1))
        turn = up.rotation_difference(Vector(axis).normalized()).to_matrix().to_4x4()
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(centre)) @ turn, verts=verts)
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = self.slot(m)


def main():
    out = target()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Faded paint, rust showing through; the cabinet's green-grey, its dead screen; the beacon's red glass, dark.
    red = material("mast_red", (0.34, 0.12, 0.08))
    white = material("mast_white", (0.50, 0.46, 0.38))
    steel = material("mast_steel", (0.20, 0.18, 0.16), 0.75, 0.5)
    cabinet = material("mast_cabinet", (0.24, 0.27, 0.22), 0.8, 0.3)
    screen = material("mast_screen", (0.02, 0.05, 0.05), 0.3, 0.1, emission=(0.0, 0.05, 0.05))
    beacon = material("mast_beacon", (0.35, 0.03, 0.02), 0.4, 0.0, emission=(0.12, 0.0, 0.0))
    b = Builder()

    def paint(z):
        return red if int(z / BAND) % 2 == 0 else white

    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    levels = [i * SEGMENT for i in range(int(HEIGHT / SEGMENT) + 1)]
    # The legs, a beam per panel so each takes its band's paint.
    for sx, sy in corners:
        for z0, z1 in zip(levels, levels[1:]):
            b.beam((sx * half(z0), sy * half(z0), z0), (sx * half(z1), sy * half(z1), z1), 0.26, paint((z0 + z1) / 2))
        # A foot plate under each leg.
        b.box((sx * BASE, sy * BASE, 0.15), (0.7, 0.7, 0.3), steel)
    # Rings and crosswise bracing on every face.
    for i, (ax, ay) in enumerate(corners):
        bx, by = corners[(i + 1) % 4]
        for z0, z1 in zip(levels, levels[1:]):
            p0a, p0b = (ax * half(z0), ay * half(z0), z0), (bx * half(z0), by * half(z0), z0)
            p1a, p1b = (ax * half(z1), ay * half(z1), z1), (bx * half(z1), by * half(z1), z1)
            m = paint((z0 + z1) / 2)
            b.beam(p0a, p1b, 0.1, m)
            b.beam(p0b, p1a, 0.1, m)
            b.beam(p1a, p1b, 0.14, m)
    # The platform near the top, with its rail.
    z = 34.0
    h = half(z) + 0.5
    b.box((0, 0, z), (2 * h, 2 * h, 0.12), steel)
    for i, (ax, ay) in enumerate(corners):
        bx, by = corners[(i + 1) % 4]
        b.beam((ax * h, ay * h, z + 1.0), (bx * h, by * h, z + 1.0), 0.06, steel)
        b.beam((ax * h, ay * h, z), (ax * h, ay * h, z + 1.0), 0.06, steel)
    # Two dishes on short arms, looking out east and south-west; a few panel antennas above them.
    for (dx, dy), dz, r in (((1, 0), 30.0, 0.85), ((-0.7, 0.7), 37.0, 0.7)):
        way = Vector((dx, dy, 0)).normalized()
        root = way * half(dz)
        face = root + way * 0.7
        b.beam(root + Vector((0, 0, dz)), face + Vector((0, 0, dz)), 0.1, steel)
        b.cylinder(face + way * 0.15 + Vector((0, 0, dz)), r, 0.35, white, axis=way, segments=16, cone_radius=0.12)
    for i, (sx, sy) in enumerate(corners):
        z = 39.0
        b.box((sx * (half(z) + 0.25), sy * (half(z) + 0.25), z), (0.16, 0.16, 1.8), white if i % 2 else red)
    # The pole and the beacon.
    b.beam((0, 0, HEIGHT - 3), (0, 0, POLE_TOP - 0.5), 0.14, steel)
    b.cylinder((0, 0, POLE_TOP - 0.3), 0.2, 0.6, beacon, segments=10)
    # The cabinet between the legs, its door and panel to the front (-Y), a cable run up a leg.
    b.box((0, 0, 1.0), (1.7, 1.1, 2.0), cabinet)
    b.box((0, -0.56, 1.25), (0.9, 0.04, 0.6), screen)
    b.box((0, -0.57, 0.55), (1.2, 0.03, 0.08), steel)
    b.box((0, 0, 2.05), (1.9, 1.3, 0.1), steel)
    b.beam((0.85, 0.3, 1.8), (half(8) - 0.2, half(8) - 0.2, 8), 0.08, steel)

    mesh = bpy.data.meshes.new("radio_mast")
    b.bm.normal_update()
    b.bm.to_mesh(mesh)
    b.bm.free()
    for m in b.materials:
        mesh.materials.append(m)
    obj = bpy.data.objects.new("radio_mast", mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_apply=True)
    tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
    # The GLB's frame: x, y up, z = -Blender's y (the front, Blender's -y, is +z).
    sidecar = {
        "name": "radio_mast",
        "kind": "set",
        "size_m": [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs), 3)],
        "frame": "GLB frame: metres, y up, the front faces +Z, origin at the bottom centre",
        "bounds": {"min": [round(min(xs), 3), 0, round(-max(ys), 3)], "max": [round(max(xs), 3), round(max(zs), 3), round(-min(ys), 3)]},
        "height": round(max(zs), 3),
        "tris": tris,
        "source": "Blender, tools/blender/radio_mast.py (built from numbers, flat faded paint, no textures)",
        "glb_bytes": out.stat().st_size,
    }
    out.with_suffix(".json").write_text(json.dumps(sidecar, indent=2) + "\n", "utf-8")
    print(f"MAST {tris} tris, x {min(xs):.2f}..{max(xs):.2f}, y {min(ys):.2f}..{max(ys):.2f}, z {min(zs):.2f}..{max(zs):.2f} -> {out}")


main()
