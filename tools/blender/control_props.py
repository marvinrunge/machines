"""The tomb's fittings in the style of the original's "control" planet (headless Blender 5.2):

    blender -b --factory-startup --python tools/blender/control_props.py [-- name ...]

The tomb is built from control's kit (tools/blender/control_kit.py, CONTROL-KIT.md), but its doors, lamps and dressing were
still the ship's: clean grey hull steel among rusted plates and pipes. These are control's own versions of them, modelled
(frames with depth, a lamp's housing and cage, a drum's hoops, a machine block's tanks), not boxes painted to look so, and
textured with control's textures as Gemini redrew them (tools/blender/control_textures). A deck whose look says "kit ctrl"
takes them in place of the ship's (Props.Get: barrel shows ctrl_barrel). Each has the frame and size of the ship's prop it
stands in for (game/assets/story/props/<name>.json), so DeckLayout's places and scales fit it unchanged:

    ctrl_door_frame       kit_door_frame (7 x 8 x 1.76 m): its posts' inner sides, front plates and lintel where DeckFrame
                          bends them (Jamb 1.30, Face 1.72, KitLintel 5.548, Plate 0.577), so it fits a slot as the ship's does
    ctrl_door_leaf        kit_door_leaf (3.5 x 7 x 0.6 m): a riveted slab in a heavy border, stiffeners, a hazard band
    ctrl_lamp_emergency   lamp_emergency: a caged bulkhead lamp on a bracket; its glass is DeckView's, lit with its group
    ctrl_lamp_wall        new: the housing of a lamp a deck without a ceiling hangs on its walls (DeckLayout.Open)
    ctrl_barrel           barrel (0.83 x 1.4 m): a rusted drum with rolling hoops
    ctrl_generator        generator (4 x 3.6 x 3.66 m): a machine block, control's machinery on its sides, tanks on top
    ctrl_pipe_run         pipe_run (4 x 1.92 x 0.69 m): three pipes on brackets, running through its ends so runs join
    ctrl_pa_speaker       pa_speaker: a horn loudspeaker on a wall bracket
    ctrl_junction_box     junction_box (0.75 x 1.5 x 0.43 m): a rusted switch cabinet, conduits into the wall

Writes game/assets/story/props/<name>.glb and .json in the props' frame (metres, y up, the front +Z, the origin at the bottom
centre; Blender's front is -Y). With names after "--" only those."""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = Path(__file__).resolve().parents[2]
PROPS = REPO / "game" / "assets" / "story" / "props"
TEXTURES = REPO / "tools" / "blender" / "control_textures"
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# Where in control's textures the pieces take their details from (u0, v0, u1, v1; v from the bottom).
HAZARD = (0.0, 0.0, 1.0, 0.035)  # spine_b: the yellow and black stripe along its foot
BRASS = (0.0, 0.035, 1.0, 0.2)  # spine_b: the brass band above it
MACHINERY = (0.0, 0.25, 1.0, 0.86)  # spine_b: the cylinders and pumps of its middle
PIPE = (0.0, 0.875, 1.0, 0.995)  # spine2_b: the pipe along its top, lengthwise in u
GREY = (0.0, 0.2, 1.0, 0.85)  # spine2_b: the plain grey plate

# The materials whose faces stay inside a part of their texture unless given one (Piece.quad).
CROP = {"plate": GREY}


def cropped(uvs, region):
    """Texture coordinates moved into a part of the texture (u0 v0 u1 v1): the face's own, shrunk to fit if it is larger,
    and shifted inside the part by where it lay (so neighbouring faces do not all show the same spot)."""
    u0, v0, u1, v1 = region
    us, vs = [u for u, _ in uvs], [v for _, v in uvs]
    du, dv = max(us) - min(us), max(vs) - min(vs)
    scale = min(1.0, (u1 - u0) / max(du, 1e-6), (v1 - v0) / max(dv, 1e-6))
    off_u = (min(us) % 1.0) * max(0.0, (u1 - u0) - du * scale)
    off_v = (min(vs) % 1.0) * max(0.0, (v1 - v0) - dv * scale)
    return [(u0 + off_u + (u - min(us)) * scale, v0 + off_v + (v - min(vs)) * scale) for u, v in uvs]


def texture(name):
    path = TEXTURES / f"{name}.jpg"
    if not path.exists():
        raise SystemExit(f"no {path}")
    return path


MATERIALS = {}


def material(key):
    """The props' materials: one of control's textures, or plain black where the original is black."""
    if key in MATERIALS:
        return MATERIALS[key]
    mat = bpy.data.materials.new(f"ctrl_{key}")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.8
    bsdf.inputs["Metallic"].default_value = 0.0
    image = {"rust": "rust_b", "pipes": "stpip_b", "spine": "spine_b", "plate": "spine2_b", "tiles": "tiles_b"}.get(key)
    if image is None:
        bsdf.inputs["Base Color"].default_value = (0.012, 0.011, 0.010, 1)
    else:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.get(image) or bpy.data.images.load(str(texture(image)))
        node.image.name = image
        mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    MATERIALS[key] = mat
    return mat


class Piece:
    """One prop being built: its parts in the prop's frame (x across, y up, z out of its front), joined into one mesh."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []
        # Each face's normals at its corners (round parts shaded round), found again after merging by this face layer.
        self.shade = self.bm.faces.layers.int.new("shade")
        self.normals = []

    def _mat(self, key):
        if key not in self.mats:
            self.mats.append(key)
        return self.mats.index(key)

    def box(self, lo, hi, mat, span=(1.0, 1.0), sides=None, region=None):
        """A box from lo to hi. Each face takes its texture laid on flat, one copy every span metres (u along the face, v up
        or along z on top); sides maps a face (+x -x +y -y +z -z) to a material of its own, region maps one to a part of the
        texture (u0 v0 u1 v1) stretched once over it. A material None leaves that face out (it lies against another part)."""
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        corners = {
            "+z": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
            "-z": [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)],
            "+x": [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)],
            "-x": [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
            "+y": [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)],
            "-y": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
        }
        for side, quad in corners.items():
            key = (sides or {}).get(side, mat)
            if key is None:
                continue
            reg = (region or {}).get(side)
            if reg:
                u0, v0, u1, v1 = reg
                self.quad(quad, key, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], crop=False)
            else:
                self.quad(quad, key, [self._flat(p, side, span) for p in quad])

    @staticmethod
    def _flat(p, side, span):
        x, y, z = p
        u, v = {"+z": (x, y), "-z": (-x, y), "+x": (-z, y), "-x": (z, y), "+y": (x, -z), "-y": (x, z)}[side]
        return (u / span[0], v / span[1])

    def quad(self, points, key, uvs, normals=None, crop=True):
        """A face; its texture coordinates as given, but on control's grey plate (spine2_b) kept inside its plain middle
        (GREY) unless crop is False: laid on whole, its pipe and hazard stripe would turn up on every small part."""
        if crop and key in CROP:
            uvs = cropped(uvs, CROP[key])
        verts = [self.bm.verts.new(p) for p in points]
        face = self.bm.faces.new(verts)
        face.material_index = self._mat(key)
        for loop, uv in zip(face.loops, uvs):
            loop[self.uv].uv = uv
        face[self.shade] = len(self.normals)
        self.normals.append(normals)

    def cylinder(self, start, end, radius, mat, segments=12, caps=True, span=1.0, region=None, cap_mat=None, radius_end=None, smooth=True):
        """A cylinder (or cone, radius_end) from start to end, its side shaded round unless smooth is False. Its side takes
        the texture once round it and one copy every span metres along it, or with region that part of the texture, along
        its length in u and round it in v."""
        a, b = Vector(start), Vector(end)
        axis = (b - a).normalized()
        helper = Vector((0, 1, 0)) if abs(axis.y) < 0.9 else Vector((1, 0, 0))
        side1 = axis.cross(helper).normalized()
        side2 = axis.cross(side1).normalized()
        r1, r2 = radius, radius if radius_end is None else radius_end
        length = (b - a).length
        ring = []
        for i in range(segments + 1):
            t = 2 * math.pi * i / segments
            d = side1 * math.cos(t) + side2 * math.sin(t)
            ring.append((a + d * r1, b + d * r2, i / segments))
        for i in range(segments):
            (p0, q0, s0), (p1, q1, s1) = ring[i], ring[i + 1]
            if region:
                u0, v0, u1, v1 = region
                uvs = [(u0, v0 + (v1 - v0) * s0), (u0, v0 + (v1 - v0) * s1), (u1, v0 + (v1 - v0) * s1), (u1, v0 + (v1 - v0) * s0)]
            else:
                uvs = [(s0, 0), (s1, 0), (s1, length / span), (s0, length / span)]
            n0, n1 = (p0 - a).normalized(), (p1 - a).normalized()
            # Wound so its normal looks out: p0 p1 q1 q0 runs round the axis the right way for side1 x side2 = axis.
            self.quad([p0, p1, q1, q0], mat, uvs, normals=[n0, n1, n1, n0] if smooth else None, crop=not region)
        if caps:
            for centre, r, flip in ((a, r1, True), (b, r2, False)):
                pts = [centre + (side1 * math.cos(2 * math.pi * i / segments) + side2 * math.sin(2 * math.pi * i / segments)) * r
                       for i in range(segments)]
                uvs = [(0.5 + 0.5 * math.cos(2 * math.pi * i / segments), 0.5 + 0.5 * math.sin(2 * math.pi * i / segments)) for i in range(segments)]
                if flip:
                    pts, uvs = pts[::-1], uvs[::-1]
                self.quad(pts, cap_mat or mat, uvs)

    def ring(self, centre, axis, radius, width, thick, mat, segments=12):
        """A flange or hoop: a short thick tube round an axis (a cylinder with its ends as flat rings)."""
        c, ax = Vector(centre), Vector(axis).normalized()
        a, b = c - ax * width / 2, c + ax * width / 2
        self.cylinder(a, b, radius + thick, mat, segments, caps=False, span=0.5)
        helper = Vector((0, 1, 0)) if abs(ax.y) < 0.9 else Vector((1, 0, 0))
        s1 = ax.cross(helper).normalized()
        s2 = ax.cross(s1).normalized()
        for end, flip in ((a, True), (b, False)):
            for i in range(segments):
                t0, t1 = 2 * math.pi * i / segments, 2 * math.pi * (i + 1) / segments
                d0, d1 = s1 * math.cos(t0) + s2 * math.sin(t0), s1 * math.cos(t1) + s2 * math.sin(t1)
                pts = [end + d0 * radius, end + d1 * radius, end + d1 * (radius + thick), end + d0 * (radius + thick)]
                if flip:
                    pts = pts[::-1]
                self.quad(pts, mat, [(0, 0), (1, 0), (1, 0.1), (0, 0.1)])

    def export(self, note):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        # The prop's frame to Blender's: x stays, its up (y) is Blender's z, its front (+z) Blender's -y.
        bmesh.ops.transform(bm, matrix=Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))), verts=bm.verts)
        mesh = bpy.data.meshes.new(self.name)
        bm.to_mesh(mesh)
        bm.free()
        for key in self.mats:
            mesh.materials.append(material(key))
        # Flat faces shade flat, round parts round: each face's corners take the normals it was made with, or its own.
        turn = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
        shade = [d.value for d in mesh.attributes["shade"].data]
        loops = []
        for poly in mesh.polygons:
            poly.use_smooth = True
            given = self.normals[shade[poly.index]]
            for k in range(poly.loop_total):
                loops.append(tuple(turn @ Vector(given[k])) if given else tuple(poly.normal))
        mesh.normals_split_custom_set(loops)
        mesh.attributes.remove(mesh.attributes["shade"])
        ob = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.gltf(filepath=str(PROPS / f"{self.name}.glb"), export_format="GLB", use_selection=True, export_yup=True,
                                  export_apply=True, export_image_format="AUTO", export_cameras=False, export_lights=False,
                                  export_animations=False)
        pts = [v.co for v in mesh.vertices]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
        car = {"name": self.name, "kind": "prop", "frame": "GLB frame: metres, y up, the front faces +Z, origin at the bottom centre",
               "bounds": {"min": [round(lo[0], 3), round(lo[2], 3), round(-hi[1], 3)], "max": [round(hi[0], 3), round(hi[2], 3), round(-lo[1], 3)]},
               "height": round(hi[2] - lo[2], 3), "tris": tris,
               "source": "tools/blender/control_props.py: modelled, control's textures redrawn by Gemini", "note": note}
        (PROPS / f"{self.name}.json").write_text(json.dumps(car, indent=2) + "\n", "utf-8")
        print(f"{self.name}: {tris} tris, {car['bounds']}")


# ---- the door ------------------------------------------------------------------------------------------------------------

# kit_door_frame's measures as DeckFrame bends them (game/scripts/DeckLayout.cs): the posts' inner sides, the bevel's outer
# edge where the front plates begin, the outer edge; the lintel's underside and top; the front plates' distance from the
# middle (the wall's face once bent; what stands further out stays as proud as here).
JAMB, FACE, OUTER = 1.30, 1.72, 3.5
LINTEL, TOP, PLATE = 5.548, 8.0, 0.577


def door_frame():
    p = Piece("ctrl_door_frame")
    for s in (-1, 1):
        lo, hi = sorted((s * JAMB, s * OUTER))
        # The post: rusted plate, its inner side (the jamb) the same; out of sight at its outer side.
        p.box((lo, 0, -PLATE), (hi, TOP, PLATE), "rust", span=(2.2, 2.2), sides={"+x" if s < 0 else "-x": "black", "+y": None})
        for z in (-1, 1):
            # The bevel from the jamb to the plates, as the ship's frame has it (DeckFrame squeezes it to 8 cm).
            x_in, x_out = s * JAMB, s * FACE
            f0, f1 = z * PLATE, z * (PLATE + 0.12)
            pts = [(x_in, 0, f0), (x_out, 0, f1), (x_out, LINTEL, f1), (x_in, LINTEL, f0)]
            if (s > 0) == (z > 0):
                pts = pts[::-1]
            p.quad(pts, "plate", [(0, 0), (0.2, 0), (0.2, 1), (0, 1)])
            # The front plate: a heavy steel plate the height of the post, a hand proud of the wall.
            zz = sorted((z * PLATE, z * (PLATE + 0.12)))
            p.box((min(s * FACE, s * (OUTER - 0.2)), 0, zz[0]), (max(s * FACE, s * (OUTER - 0.2)), TOP - 0.1, zz[1]), "rust", span=(2.2, 2.2),
                  sides={"-z" if z > 0 else "+z": None})
            # Its inner edge a heavy upright, an I-beam's flange, full height; dark steel with control's plate on it.
            zz2 = sorted((z * (PLATE + 0.12), z * (PLATE + 0.3)))
            a, b = sorted((s * FACE, s * (FACE + 0.32)))
            p.box((a, 0, zz2[0]), (b, TOP - 0.1, zz2[1]), "plate", span=(1.0, 2.0), sides={"-z" if z > 0 else "+z": None})
            # Its outer edge a lighter rib, and three cross straps between, riveted (the rust's rivets).
            a, b = sorted((s * (OUTER - 0.45), s * (OUTER - 0.2)))
            p.box((a, 0, zz2[0]), (b, TOP - 0.1, z * (PLATE + 0.22) if z > 0 else zz2[0] + 0.08), "plate", span=(1.0, 2.0),
                  sides={"-z" if z > 0 else "+z": None})
            for y in (1.2, 3.2, 5.0):
                a, b = sorted((s * (FACE + 0.32), s * (OUTER - 0.45)))
                zs = sorted((z * (PLATE + 0.12), z * (PLATE + 0.19)))
                p.box((a, y, zs[0]), (b, y + 0.28, zs[1]), "plate", span=(1.0, 1.0), sides={"-z" if z > 0 else "+z": None})
    # The lintel over the opening: rusted plate, its underside the jamb's.
    p.box((-JAMB, LINTEL, -PLATE), (JAMB, TOP, PLATE), "rust", span=(2.2, 2.2), sides={"+x": None, "-x": None, "+y": None})
    for z in (-1, 1):
        zz = sorted((z * PLATE, z * (PLATE + 0.12)))
        # The lintel's front plate with control's hazard stripe along its foot and its brass band above.
        p.box((-FACE, LINTEL, zz[0]), (FACE, LINTEL + 0.3, zz[1]), "spine", region={"+z" if z > 0 else "-z": HAZARD},
              sides={"-z" if z > 0 else "+z": None})
        p.box((-FACE, LINTEL + 0.3, zz[0]), (FACE, TOP - 0.1, zz[1]), "spine", region={"+z" if z > 0 else "-z": BRASS},
              sides={"-z" if z > 0 else "+z": None, "-y": None})
        # A pipe across the top, through both posts, with a flange either side of the opening, as control's walls carry them.
        zc = z * (PLATE + 0.27)
        p.cylinder((-OUTER + 0.2, 7.35, zc), (OUTER - 0.2, 7.35, zc), 0.15, "plate", segments=12, region=PIPE)
        for x in (-2.4, -FACE - 0.1, FACE + 0.1, 2.4):
            p.ring((x, 7.35, zc), (1, 0, 0), 0.15, 0.12, 0.04, "rust", segments=12)
        # Brackets holding it to the frame.
        for x in (-2.9, 0.0, 2.9):
            zs = sorted((z * (PLATE + 0.1), zc))
            p.box((x - 0.08, 7.0, zs[0]), (x + 0.08, 7.2, zs[1]), "plate", sides={"+y": "plate"})
    p.export("in place of kit_door_frame: DeckFrame's measures; rust_b, spine2_b plate and pipe, spine_b hazard and brass bands")


def door_leaf():
    p = Piece("ctrl_door_leaf")
    w, h, core = 1.75, 7.0, 0.17
    # The slab: rusted riveted plate, its edges dark.
    p.box((-w, 0, -core), (w, h, core), "rust", span=(1.75, 1.75), sides={"+x": "black", "-x": "black", "+y": "black", "-y": None})
    for z in (-1, 1):
        out = "+z" if z > 0 else "-z"
        back = "-z" if z > 0 else "+z"
        zz = sorted((z * core, z * 0.3))
        zm = sorted((z * core, z * 0.24))
        # A heavy border round it, a hand proud, and its bottom rail.
        for lo, hi in (((-w, 0), (-w + 0.22, h)), ((w - 0.22, 0), (w, h)), ((-w + 0.22, h - 0.22), (w - 0.22, h)), ((-w + 0.22, 0), (w - 0.22, 0.3))):
            p.box((lo[0], lo[1], zz[0]), (hi[0], hi[1], zz[1]), "plate", span=(1.0, 2.0), sides={back: None, "-y": None})
        # The hazard band above the rail, control's stripe and brass.
        p.box((-w + 0.22, 0.3, zm[0]), (w - 0.22, 0.62, zm[1]), "spine", region={out: HAZARD}, sides={back: None})
        # Stiffeners across, as a blast door's ribs.
        for y in (2.0, 3.6, 5.2):
            p.box((-w + 0.22, y, zm[0]), (w - 0.22, y + 0.24, zz[1] if z > 0 else zz[0] + 0.03), "plate", span=(1.0, 1.0), sides={back: None})
        # A vertical stiffener down its middle between the ribs.
        for y0, y1 in ((0.62, 2.0), (2.24, 3.6), (3.84, 5.2), (5.44, h - 0.22)):
            p.box((-0.12, y0, zm[0]), (0.12, y1, zm[1]), "plate", span=(1.0, 1.0), sides={back: None, "-y": None, "+y": None})
    p.export("in place of kit_door_leaf: rust_b slab, spine2_b border and ribs, spine_b hazard band")


# ---- the lamps -----------------------------------------------------------------------------------------------------------


def lamp_emergency():
    """A red bulkhead lamp in a cage on a bracket. Its glass is DeckView's (a sphere 0.11 m round at 0.3 m up and 0.14 m out
    of its origin, lit with its group); the bracket reaches 0.45 m behind the origin, to the wall's face where a deck without
    a ceiling sets its wall lamps out from the wall (DeckLayout.WallLampOut), past the machinery standing proud of it."""
    p = Piece("ctrl_lamp_emergency")
    glass = Vector((0, 0.3, 0.14))
    # The mounting plate on the wall and the arm out to the lamp's base.
    p.box((-0.2, 0.08, -0.45), (0.2, 0.52, -0.41), "rust", span=(0.6, 0.6))
    p.box((-0.07, 0.22, -0.41), (0.07, 0.38, -0.08), "plate", span=(0.5, 0.5), sides={"-z": None})
    # The base: a round back plate the glass stands in front of, and a rim.
    p.cylinder((0, 0.3, -0.08), (0, 0.3, -0.02), 0.2, "rust", segments=14, cap_mat="rust")
    p.ring((0, 0.3, 0.0), (0, 0, 1), 0.13, 0.05, 0.04, "plate", segments=14)
    # The cage: four bars arched over the glass, and a ring round its middle.
    for k in range(4):
        t = math.pi / 4 + k * math.pi / 2
        d = Vector((math.cos(t), math.sin(t), 0))
        pts = [glass + d * 0.155 * math.cos(a) + Vector((0, 0, 1)) * 0.155 * math.sin(a) for a in (0.0, 0.6, 1.1, 1.5708)]
        base = Vector((0, 0.3, 0.0)) + d * 0.155
        chain = [base] + pts
        for a, b in zip(chain, chain[1:]):
            p.cylinder(a, b, 0.012, "plate", segments=4, caps=False)
    p.ring(glass, (0, 0, 1), 0.15, 0.025, 0.015, "plate", segments=14)
    p.export("in place of lamp_emergency: caged bulkhead lamp on a wall bracket; glass by DeckView")


def lamp_wall():
    """The housing of a lamp on the wall of a deck without a ceiling (DeckLayout.Open): a hooded box on two arms, its glow (a
    strip DeckView sets at 0.35 m up and 0 out of the origin, lit with its group) behind a cage of bars. The arms reach 0.45 m
    back, to the wall."""
    p = Piece("ctrl_lamp_wall")
    w = 0.7
    # The hood: a sloping steel cover over the strip, open below and in front.
    p.box((-w, 0.52, -0.2), (w, 0.6, 0.18), "rust", span=(1.4, 1.4), sides={"-y": "black"})
    p.quad([(-w, 0.52, 0.18), (w, 0.52, 0.18), (w, 0.36, 0.26), (-w, 0.36, 0.26)], "rust", [(0, 0.3), (1, 0.3), (1, 0.4), (0, 0.4)])
    p.quad([(-w, 0.36, 0.26), (w, 0.36, 0.26), (w, 0.52, 0.18), (-w, 0.52, 0.18)], "black", [(0, 0), (1, 0), (1, 1), (0, 1)])
    # The back of the housing and its two cheeks.
    p.box((-w, 0.1, -0.2), (w, 0.52, -0.14), "plate", span=(1.4, 1.0), region={"+z": GREY})
    for s in (-1, 1):
        a, b = sorted((s * w, s * (w - 0.05)))
        p.box((a, 0.1, -0.2), (b, 0.52, 0.2), "rust", span=(0.5, 0.5))
    # The strip's sockets at each end.
    for s in (-1, 1):
        p.cylinder((s * (w - 0.05), 0.35, 0), (s * (w - 0.16), 0.35, 0), 0.06, "plate", segments=8)
    # The cage: bars along it in front of the strip, and the frame below.
    for y, z in ((0.2, 0.17), (0.32, 0.21), (0.44, 0.2)):
        p.cylinder((-w + 0.05, y, z), (w - 0.05, y, z), 0.014, "plate", segments=4, caps=False)
    p.box((-w, 0.08, -0.2), (w, 0.12, 0.2), "plate", span=(1.0, 1.0))
    # The two arms back to the wall, with their plates on it.
    for x in (-0.45, 0.45):
        p.box((x - 0.05, 0.28, -0.45), (x + 0.05, 0.4, -0.2), "plate", span=(0.5, 0.5), sides={"+z": None})
        p.box((x - 0.12, 0.2, -0.48), (x + 0.12, 0.48, -0.45), "rust", span=(0.5, 0.5))
    p.export("the housing of a wall lamp where a deck has no ceiling; glow strip by DeckView")


# ---- the dressing --------------------------------------------------------------------------------------------------------


def barrel():
    p = Piece("ctrl_barrel")
    r, h = 0.39, 1.4
    p.cylinder((0, 0.03, 0), (0, h - 0.03, 0), r, "rust", segments=16, span=1.4, cap_mat="rust")
    # The chimes at both ends and two rolling hoops.
    for y in (0.03, h - 0.03):
        p.ring((0, y, 0), (0, 1, 0), r - 0.02, 0.06, 0.026, "plate", segments=16)
    for y in (h * 0.33, h * 0.67):
        p.ring((0, y, 0), (0, 1, 0), r, 0.05, 0.022, "plate", segments=16)
    # The bung and the vent on the lid.
    p.cylinder((0.18, h - 0.03, 0.05), (0.18, h + 0.01, 0.05), 0.05, "plate", segments=8)
    p.cylinder((-0.2, h - 0.03, -0.08), (-0.2, h, -0.08), 0.03, "plate", segments=6)
    p.export("in place of barrel: rust_b drum, spine2_b hoops")


def generator():
    """A machine block of control's kind: on a plinth, a housing whose long sides show control's machinery (spine_b's middle,
    its cylinders and pumps) behind a frame, two tanks along the top, an exhaust stack. The size of the ship's generator
    (4 x 3.6 x 3.66 m); DeckLayout scales it to its cover."""
    p = Piece("ctrl_generator")
    L, D = 2.0, 1.83
    # The plinth, brass band with the hazard stripe.
    p.box((-L, 0, -D), (L, 0.35, D), "spine", region={"+z": HAZARD, "-z": HAZARD, "+x": HAZARD, "-x": HAZARD}, sides={"-y": None, "+y": "rust"})
    # The housing: its long sides control's machinery, its ends and top rusted plate.
    p.box((-L + 0.15, 0.35, -D + 0.3), (L - 0.15, 2.55, D - 0.3), "rust", span=(2.0, 2.0),
          sides={"+z": "spine", "-z": "spine", "-y": None}, region={"+z": MACHINERY, "-z": MACHINERY})
    # A frame round each long side: posts at the corners and a rail along the top, standing proud.
    for z in (-1, 1):
        zz = sorted((z * (D - 0.3), z * (D - 0.12)))
        for x in (-L + 0.15, L - 0.45, -0.15):
            p.box((x, 0.35, zz[0]), (x + 0.3, 2.55, zz[1]), "plate", span=(1.0, 2.0), sides={"-z" if z > 0 else "+z": None})
        p.box((-L + 0.15, 2.3, zz[0]), (L - 0.15, 2.55, zz[1]), "plate", span=(2.0, 1.0), sides={"-z" if z > 0 else "+z": None})
        # A pipe along the side under the rail, through the posts.
        zc = z * (D - 0.05)
        p.cylinder((-L + 0.05, 2.05, zc), (L - 0.05, 2.05, zc), 0.09, "plate", segments=8, region=PIPE)
    # Two tanks along the top, on saddles, flanged.
    for z in (-0.72, 0.72):
        p.cylinder((-L + 0.35, 3.0, z), (L - 0.35, 3.0, z), 0.45, "plate", segments=14, region=PIPE, cap_mat="rust")
        for x in (-1.2, 1.2):
            p.box((x - 0.15, 2.55, z - 0.4), (x + 0.15, 2.75, z + 0.4), "rust", span=(1.0, 1.0), sides={"-y": None})
        for x in (-L + 0.5, 0.0, L - 0.5):
            p.ring((x, 3.0, z), (1, 0, 0), 0.45, 0.1, 0.04, "rust", segments=14)
    # The exhaust stack at one end, up to the generator's full height.
    p.cylinder((L - 0.45, 2.55, 0.0), (L - 0.45, 3.6, 0.0), 0.2, "pipes", segments=10, span=1.0)
    p.ring((L - 0.45, 3.45, 0.0), (0, 1, 0), 0.2, 0.12, 0.05, "rust", segments=10)
    p.export("in place of generator: spine_b machinery and bands, rust_b, spine2_b pipes")


def pipe_run():
    """Three pipes along a wall on brackets, through both ends with the same section so runs set end to end join up."""
    p = Piece("ctrl_pipe_run")
    L = 2.0
    # The back plate the brackets stand on, dark.
    p.box((-L, 0.05, -0.347), (L, 1.86, -0.3), "plate", span=(4.0, 1.9), region={"+z": GREY}, sides={"+x": None, "-x": None})
    for y, r, z in ((0.42, 0.2, -0.06), (1.02, 0.13, -0.12), (1.5, 0.24, -0.04)):
        p.cylinder((-L, y, z), (L, y, z), r, "plate", segments=12, caps=False, region=PIPE)
        # A flange in the middle of each.
        p.ring((0.4 if r > 0.15 else -0.6, y, z), (1, 0, 0), r, 0.1, 0.04, "rust", segments=12)
    # The brackets: uprights at each end with a strap round each pipe's back.
    for x in (-1.4, 1.4):
        p.box((x - 0.07, 0.1, -0.3), (x + 0.07, 1.82, -0.2), "rust", span=(0.5, 1.0), sides={"-z": None})
        for y, r, z in ((0.42, 0.2, -0.06), (1.02, 0.13, -0.12), (1.5, 0.24, -0.04)):
            p.box((x - 0.06, y - 0.05, -0.2), (x + 0.06, y + 0.05, z), "plate", sides={"-z": None})
            p.ring((x, y, z), (1, 0, 0), r, 0.08, 0.025, "plate", segments=12)
    p.export("in place of pipe_run: spine2_b pipe, rust_b brackets")


def pa_speaker():
    """A horn loudspeaker on a wall bracket, its mouth out and down a little, the size of the ship's speaker."""
    p = Piece("ctrl_pa_speaker")
    # The wall plate and the arm.
    p.box((-0.22, 0.1, -0.5), (0.22, 0.7, -0.45), "rust", span=(0.6, 0.6))
    p.box((-0.05, 0.35, -0.45), (0.05, 0.47, -0.1), "plate", span=(0.5, 0.5), sides={"-z": None})
    # The driver's can and the horn flaring out of it, tipped down by 12 degrees.
    tip = math.radians(12)
    axis = Vector((0, -math.sin(tip), math.cos(tip)))
    base = Vector((0, 0.42, -0.12))
    p.cylinder(base, base + axis * 0.22, 0.13, "rust", segments=12, cap_mat="rust")
    p.cylinder(base + axis * 0.22, base + axis * 0.62, 0.09, "rust", segments=14, caps=False, radius_end=0.38)
    p.ring(base + axis * 0.62, axis, 0.37, 0.04, 0.03, "plate", segments=14)
    # The horn's dark throat, seen from in front.
    mouth = base + axis * 0.6
    side1 = Vector((1, 0, 0))
    side2 = axis.cross(side1).normalized()
    pts = [mouth + (side1 * math.cos(2 * math.pi * i / 14) + side2 * math.sin(2 * math.pi * i / 14)) * 0.36 for i in range(14)]
    p.quad(pts[::-1], "black", [(0, 0)] * 14)
    p.export("in place of pa_speaker: rust_b horn on a bracket")


def junction_box():
    """A rusted switch cabinet on the wall, the size of the ship's junction box (0.75 x 1.5 x 0.43 m): a riveted body, a
    grey door with a hazard band and a handle, louvres, and two conduits out of its top back into the wall."""
    p = Piece("ctrl_junction_box")
    w, h, back, front = 0.37, 1.5, -0.217, 0.12
    p.box((-w, 0, back), (w, h, front), "rust", span=(0.8, 0.8), sides={"-z": None})
    # The door, a little proud and inside a lip, with control's hazard stripe across its top.
    p.box((-w + 0.05, 0.08, front), (w - 0.05, h - 0.2, front + 0.03), "plate", span=(0.8, 1.2), sides={"-z": None})
    p.box((-w + 0.05, h - 0.2, front), (w - 0.05, h - 0.08, front + 0.03), "spine", region={"+z": HAZARD}, sides={"-z": None})
    # Louvres low on the door, and the handle.
    for y in (0.22, 0.32, 0.42):
        p.box((-w + 0.12, y, front + 0.03), (w - 0.12, y + 0.04, front + 0.06), "plate", sides={"-z": None})
    p.cylinder((w - 0.12, 0.7, front + 0.03), (w - 0.12, 0.7, front + 0.09), 0.025, "plate", segments=6)
    p.box((w - 0.14, 0.62, front + 0.09), (w - 0.1, 0.9, front + 0.12), "plate")
    # The conduits out of its top, bent back into the wall.
    for x in (-0.18, 0.16):
        p.cylinder((x, h, -0.05), (x, h + 0.35, -0.05), 0.05, "pipes", segments=8, caps=False, span=0.5)
        p.cylinder((x, h + 0.35, -0.05), (x, h + 0.35, back - 0.25), 0.05, "pipes", segments=8, span=0.5)
        p.ring((x, h + 0.04, -0.05), (0, 1, 0), 0.05, 0.06, 0.02, "plate", segments=8)
    p.export("in place of junction_box: rust_b cabinet, spine2_b door, spine_b hazard band, stpip_b conduits")


BUILDERS = {
    "ctrl_junction_box": junction_box,
    "ctrl_door_frame": door_frame,
    "ctrl_door_leaf": door_leaf,
    "ctrl_lamp_emergency": lamp_emergency,
    "ctrl_lamp_wall": lamp_wall,
    "ctrl_barrel": barrel,
    "ctrl_generator": generator,
    "ctrl_pipe_run": pipe_run,
    "ctrl_pa_speaker": pa_speaker,
}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, build in BUILDERS.items():
        if not ONLY or name in ONLY:
            build()
    print("control props written")


main()
