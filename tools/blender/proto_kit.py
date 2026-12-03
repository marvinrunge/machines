"""The kit the demo's prototype machines are built with (recipes/grunt_proto.py, recipes/walker_proto.py): solids made
from primitives, procedural worn materials baked into one atlas per machine, the tread tile the tracks scroll, and the
export into the game's model format (classic/wired/models/<colour>/<id>.json, the maps under classic/meshy/textures/).

Blender's axes here: x forward, z up, metres, the machine's left on +y. The export format's y is the machine's right
(the original's axes are left-handed), so the export mirrors y; the game turns the triangles back by their normals.
Nothing here reads the game copy: the Gorilla's rig for the walker comes from classic/ (your own export)."""
import json
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

RACES = ("red", "blue", "green", "yellow")

# ---- the scene ------------------------------------------------------------------------------------------------


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects):
        for item in list(block):
            block.remove(item)


def gpu():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == kind
                scene.cycles.device = "GPU"
                return kind
        except TypeError:
            continue
    scene.cycles.device = "CPU"
    return "CPU"


# ---- solids ---------------------------------------------------------------------------------------------------


def _object(name, bm, material):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(MATERIALS[material])
    return obj


def loft(name, rings, material, cap=True):
    """A solid through closed rings of points (each the same count, in order round the solid), bottom to top."""
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if cap:
        bm.faces.new(list(reversed(rows[0])))
        bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _object(name, bm, material)


def section(z, front, back, half, top_in=0.0, chamfer=0.0):
    """A ring round a body at height z: x from back to front, y within +-half; its front corners chamfered."""
    c = chamfer
    if c <= 0:
        return [(back, -half, z), (front, -half, z), (front, half, z), (back, half, z)]
    return [(back, -half, z), (front - c, -half, z), (front, -half + c, z), (front, half - c, z), (front - c, half, z),
            (back, half, z)]


def body(name, sections, material, chamfer=0.0):
    """A loft through (z, front x, back x, half width) sections."""
    return loft(name, [section(z, f, b, h, chamfer=chamfer) for z, f, b, h in sections], material)


def prism(name, outline, y0, y1, material, plane="xz"):
    """An outline (2D, in the xz plane by default, or yz/xy) extruded between two depths along the third axis."""
    bm = bmesh.new()

    def at(p, d):
        u, v = p
        return {"xz": (u, d, v), "yz": (d, u, v), "xy": (u, v, d)}[plane]

    a = [bm.verts.new(at(p, y0)) for p in outline]
    b = [bm.verts.new(at(p, y1)) for p in outline]
    n = len(outline)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _object(name, bm, material)


def box(name, lo, hi, material):
    return prism(name, [(lo[0], lo[2]), (hi[0], lo[2]), (hi[0], hi[2]), (lo[0], hi[2])], lo[1], hi[1], material)


def cylinder(name, radius, depth, material, segments=24, radius2=None):
    """A cylinder (or cone, radius2 at its top) along z, centred on the origin."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments, radius1=radius,
                          radius2=radius if radius2 is None else radius2, depth=depth)
    return _object(name, bm, material)


def sphere(name, radius, material, segments=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=segments // 2, radius=radius)
    return _object(name, bm, material)


def place(obj, at=(0, 0, 0), turn=None, scale=None):
    """Moves an object: scaled, then turned (a Matrix or (axis, degrees) pairs in order), then put at `at`."""
    m = Matrix.Identity(4)
    if scale is not None:
        m = Matrix.Diagonal((*scale, 1)) @ m
    for axis, degrees in (turn or []):
        m = Matrix.Rotation(math.radians(degrees), 4, axis) @ m
    m = Matrix.Translation(at) @ m
    obj.data.transform(m)
    return obj


def along_x(obj):
    """A cylinder made along z, laid along x."""
    obj.data.transform(Matrix.Rotation(math.radians(90), 4, "Y"))
    return obj


def along_y(obj):
    obj.data.transform(Matrix.Rotation(math.radians(90), 4, "X"))
    return obj


def mirror_y(obj, name=None):
    """A copy of an object on the other side."""
    copy = obj.copy()
    copy.data = obj.data.copy()
    copy.name = name or obj.name + "_m"
    bpy.context.scene.collection.objects.link(copy)
    copy.data.transform(Matrix.Diagonal((1, -1, 1, 1)))
    copy.data.flip_normals()
    return copy


def fin(name, outline, thickness, material, at, lean=0.0, sweep=0.0):
    """A blade: an outline in the xz plane, `thickness` thick, leaned about x (outward for +y) and placed."""
    obj = prism(name, outline, -thickness / 2, thickness / 2, material)
    return place(obj, at, [("Z", sweep), ("X", lean)])


def bevelled(obj, width=0.025, segments=2, angle=35):
    """Rounds every hard edge a little, as the remake rounds where the original shaded flat."""
    mod = obj.modifiers.new("bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle)
    mod.harden_normals = True
    return obj


# ---- belts ----------------------------------------------------------------------------------------------------


def rounded(points, radius, steps=5):
    """A closed outline with its corners rounded."""
    out = []
    n = len(points)
    for i in range(n):
        p0, p1, p2 = Vector(points[i - 1]), Vector(points[i]), Vector(points[(i + 1) % n])
        a, b = (p0 - p1).normalized(), (p2 - p1).normalized()
        r = min(radius, (p0 - p1).length * 0.45, (p2 - p1).length * 0.45)
        s, e = p1 + a * r, p1 + b * r
        for k in range(steps + 1):
            t = k / steps
            out.append(tuple((1 - t) ** 2 * s + 2 * (1 - t) * t * p1 + t ** 2 * e))
    return out


def belt(name, outline, width, thickness, pitch, centre_y=0.0):
    """
    A track's tread: a band round a closed outline (xz, clockwise seen from +y, so the top runs forward), `thickness`
    thick and `width` wide, its texture one plate per `pitch` metres along it (v, a whole number of plates) and across
    it u: 0.12-0.88 the plate's face, the rest its sides. Returns the object and the plates per metre.
    """
    pts = [Vector(p) for p in outline]
    seg = [(pts[(i + 1) % len(pts)] - pts[i]).length for i in range(len(pts))]
    length = sum(seg)
    plates = max(1, round(length / pitch))
    per = plates / length
    s = [0.0]
    for d in seg:
        s.append(s[-1] + d)
    n = len(pts)
    normals = []
    for i in range(n):
        d = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        normals.append(Vector((-d.y, d.x)))     # outward for a clockwise outline (x right, z up in this 2D)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    h, t = width / 2, thickness / 2
    rings = []
    for i in range(n + 1):
        p, q = pts[i % n], normals[i % n]
        o, k = p + q * t, p - q * t
        rings.append([bm.verts.new((o.x, centre_y - h, o.y)), bm.verts.new((o.x, centre_y + h, o.y)),
                      bm.verts.new((k.x, centre_y + h, k.y)), bm.verts.new((k.x, centre_y - h, k.y))])
    # (corner a, corner b, u at a, u at b) for the outer face, the +y side, the inner face, the -y side.
    sides = [(0, 1, 0.12, 0.88), (1, 2, 0.88, 1.0), (2, 3, 0.6, 0.4), (3, 0, 0.0, 0.12)]
    for i in range(n):
        a, b = rings[i], rings[i + 1]
        va, vb = s[i] * per, s[i + 1] * per
        for c0, c1, u0, u1 in sides:
            face = bm.faces.new((a[c0], b[c0], b[c1], a[c1]))
            for loop, (u, v) in zip(face.loops, ((u0, va), (u0, vb), (u1, vb), (u1, va))):
                loop[uv].uv = (u, v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = _object(name, bm, "tread")
    for poly in obj.data.polygons:
        poly.use_smooth = False
    return obj, per


# ---- materials ------------------------------------------------------------------------------------------------

MATERIALS = {}

# Base colours (linear) and how each surface weathers: paint wears through to metal at its edges.
LOOKS = {
    "paint": dict(colour=(0.56, 0.022, 0.014), rough=0.45, metal=0.0, wear=0.8, dirt=0.45),
    "paint_dark": dict(colour=(0.26, 0.014, 0.01), rough=0.55, metal=0.0, wear=0.8, dirt=0.5),
    "dark": dict(colour=(0.018, 0.018, 0.02), rough=0.6, metal=0.2, wear=0.4, dirt=0.3),
    "metal": dict(colour=(0.42, 0.42, 0.43), rough=0.42, metal=0.65, wear=0.0, dirt=0.6),
    "steel": dict(colour=(0.55, 0.55, 0.57), rough=0.32, metal=0.8, wear=0.0, dirt=0.4),
    "glass": dict(colour=(0.85, 0.86, 0.82), rough=0.12, metal=0.0, wear=0.0, dirt=0.0, glow=(1.0, 0.97, 0.88)),
    "decal": dict(colour=(0.75, 0.74, 0.66), rough=0.45, metal=0.0, wear=0.6, dirt=0.4, decal=True),
    "rubber": dict(colour=(0.03, 0.03, 0.032), rough=0.85, metal=0.0, wear=0.0, dirt=0.5),
    "missile": dict(colour=(0.8, 0.8, 0.76), rough=0.4, metal=0.0, wear=0.5, dirt=0.4),
}


def _in(node, name):
    """A node's input by name among those its data type shows (the Mix node has one of each kind)."""
    return next(s for s in node.inputs if s.name == name and s.enabled)


def _out(node, name):
    return next(s for s in node.outputs if s.name == name and s.enabled)


def _node(tree, kind, **inputs):
    node = tree.nodes.new(kind)
    for key, value in inputs.items():
        node.inputs[key].default_value = value
    return node


def make_materials():
    """Each look as a Principled material whose colour, roughness, metal and glow are also kept as sockets, to bake."""
    MATERIALS.clear()
    SOCKETS.clear()
    for name, look in LOOKS.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        tree = mat.node_tree
        tree.nodes.clear()
        L = tree.links
        out = tree.nodes.new("ShaderNodeOutputMaterial")
        bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
        coord = tree.nodes.new("ShaderNodeTexCoord")
        geo = tree.nodes.new("ShaderNodeNewGeometry")
        # Edges: where the bevelled normal leaves the face's own.
        bev = tree.nodes.new("ShaderNodeBevel")
        bev.samples = 12
        bev.inputs["Radius"].default_value = 0.025
        dot = tree.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        L.new(bev.outputs["Normal"], dot.inputs[0])
        L.new(geo.outputs["Normal"], dot.inputs[1])
        edge = _node(tree, "ShaderNodeMapRange", **{"From Min": 0.995, "From Max": 0.93})
        L.new(dot.outputs["Value"], edge.inputs["Value"])
        # Blotches and scratches.
        blotch = _node(tree, "ShaderNodeTexNoise", Scale=3.0, Detail=8.0, Roughness=0.6)
        L.new(coord.outputs["Object"], blotch.inputs["Vector"])
        speck = _node(tree, "ShaderNodeTexNoise", Scale=38.0, Detail=4.0, Roughness=0.7)
        L.new(coord.outputs["Object"], speck.inputs["Vector"])
        stretch = _node(tree, "ShaderNodeMapping")
        stretch.inputs["Scale"].default_value = (1.0, 22.0, 1.0)
        stretch.inputs["Rotation"].default_value = (0.3, 0.2, 0.9)
        L.new(coord.outputs["Object"], stretch.inputs["Vector"])
        scratch = _node(tree, "ShaderNodeTexNoise", Scale=9.0, Detail=2.0)
        L.new(stretch.outputs["Vector"], scratch.inputs["Vector"])
        scratch_mask = _node(tree, "ShaderNodeMapRange", **{"From Min": 0.74, "From Max": 0.77})
        L.new(scratch.outputs["Fac"], scratch_mask.inputs["Value"])
        # Wear: edges broken up by the blotches, and the scratches.
        wear_edge = tree.nodes.new("ShaderNodeMath")
        wear_edge.operation = "MULTIPLY"
        broken = _node(tree, "ShaderNodeMapRange", **{"From Min": 0.35, "From Max": 0.65})
        L.new(speck.outputs["Fac"], broken.inputs["Value"])
        L.new(edge.outputs["Result"], wear_edge.inputs[0])
        L.new(broken.outputs["Result"], wear_edge.inputs[1])
        wear_any = tree.nodes.new("ShaderNodeMath")
        wear_any.operation = "MAXIMUM"
        L.new(wear_edge.outputs["Value"], wear_any.inputs[0])
        L.new(scratch_mask.outputs["Result"], wear_any.inputs[1])
        wear = tree.nodes.new("ShaderNodeMath")
        wear.operation = "MULTIPLY"
        wear.use_clamp = True
        L.new(wear_any.outputs["Value"], wear.inputs[0])
        wear.inputs[1].default_value = look["wear"]
        # Dirt in the hollows (ambient occlusion) and on the lower parts.
        ao = tree.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = 0.35
        dirt = _node(tree, "ShaderNodeMapRange", **{"From Min": 0.9, "From Max": 0.35})
        L.new(ao.outputs["AO"], dirt.inputs["Value"])
        dirt_amount = tree.nodes.new("ShaderNodeMath")
        dirt_amount.operation = "MULTIPLY"
        dirt_amount.use_clamp = True
        L.new(dirt.outputs["Result"], dirt_amount.inputs[0])
        dirt_amount.inputs[1].default_value = look["dirt"]
        # Colour: the paint, mottled by the blotches; metal through the wear; grime over it.
        base = tree.nodes.new("ShaderNodeMix")
        base.data_type = "RGBA"
        base.blend_type = "MULTIPLY"
        _in(base, "Factor").default_value = 0.35
        c = look["colour"]
        _in(base, "A").default_value = (*c, 1)
        mottle = _node(tree, "ShaderNodeMapRange", **{"From Min": 0.3, "From Max": 0.7, "To Min": 0.75, "To Max": 1.25})
        L.new(blotch.outputs["Fac"], mottle.inputs["Value"])
        L.new(mottle.outputs["Result"], _in(base, "B"))
        colour = _out(base, "Result")
        if look.get("decal"):
            # A field of olive and black stripes on the pale plate, as the demo's square decal.
            wave = _node(tree, "ShaderNodeTexWave", Scale=4.0, Distortion=2.0, Detail=1.0)
            L.new(coord.outputs["Object"], wave.inputs["Vector"])
            ramp = tree.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = 0.45
            ramp.color_ramp.elements[0].color = (0.75, 0.74, 0.66, 1)
            ramp.color_ramp.elements[1].position = 0.5
            ramp.color_ramp.elements[1].color = (0.12, 0.25, 0.06, 1)
            L.new(wave.outputs["Fac"], ramp.inputs["Fac"])
            colour = ramp.outputs["Color"]
        metal_mix = tree.nodes.new("ShaderNodeMix")
        metal_mix.data_type = "RGBA"
        L.new(wear.outputs["Value"], _in(metal_mix, "Factor"))
        L.new(colour, _in(metal_mix, "A"))
        _in(metal_mix, "B").default_value = (0.42, 0.41, 0.4, 1)
        grime = tree.nodes.new("ShaderNodeMix")
        grime.data_type = "RGBA"
        L.new(dirt_amount.outputs["Value"], _in(grime, "Factor"))
        L.new(_out(metal_mix, "Result"), _in(grime, "A"))
        _in(grime, "B").default_value = (0.05, 0.035, 0.025, 1)
        # Roughness: worn metal smoother, grime rougher.
        rough = tree.nodes.new("ShaderNodeMix")
        rough.data_type = "FLOAT"
        L.new(wear.outputs["Value"], _in(rough, "Factor"))
        _in(rough, "A").default_value = look["rough"]
        _in(rough, "B").default_value = 0.4
        rough2 = tree.nodes.new("ShaderNodeMix")
        rough2.data_type = "FLOAT"
        L.new(dirt_amount.outputs["Value"], _in(rough2, "Factor"))
        L.new(_out(rough, "Result"), _in(rough2, "A"))
        _in(rough2, "B").default_value = 0.85
        metal = tree.nodes.new("ShaderNodeMix")
        metal.data_type = "FLOAT"
        L.new(wear.outputs["Value"], _in(metal, "Factor"))
        _in(metal, "A").default_value = look["metal"]
        _in(metal, "B").default_value = 0.6
        # Bumps: fine pitting on top of the bevelled edges.
        bump = _node(tree, "ShaderNodeBump", Strength=0.12, Distance=0.01)
        L.new(speck.outputs["Fac"], bump.inputs["Height"])
        L.new(bev.outputs["Normal"], bump.inputs["Normal"])
        L.new(_out(grime, "Result"), bsdf.inputs["Base Color"])
        L.new(_out(rough2, "Result"), bsdf.inputs["Roughness"])
        L.new(_out(metal, "Result"), bsdf.inputs["Metallic"])
        L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        glow = look.get("glow")
        if glow:
            bsdf.inputs["Emission Color"].default_value = (*glow, 1)
            bsdf.inputs["Emission Strength"].default_value = 1.0
        L.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        emit = tree.nodes.new("ShaderNodeEmission")
        mat["sockets"] = 1
        SOCKETS[name] = dict(tree=tree, out=out, bsdf=bsdf, emit=emit, metal=_out(metal, "Result"),
                             glow=glow or (0, 0, 0))
        MATERIALS[name] = mat
    # The tread is not baked: it wears its own tile (tread_tile).
    tread = bpy.data.materials.new("tread")
    tread.use_nodes = True
    MATERIALS["tread"] = tread


SOCKETS = {}


# ---- baking ---------------------------------------------------------------------------------------------------


def join(name, objects):
    """The objects of one part as one object, their modifiers applied."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        for mod in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=mod.name)
    if len(objects) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    obj.data.name = name
    # Smooth where the bevels are, hard where the original's planes meet.
    with bpy.context.temp_override(object=obj, active_object=obj, selected_objects=[obj], selected_editable_objects=[obj]):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40), keep_sharp_edges=True)
    return obj


def unwrap(objects, margin=0.006):
    """One atlas for all the objects: each unwrapped by angle, all packed together."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=margin, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(margin=margin, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")


def _image(name, size, data=False):
    img = bpy.data.images.new(name, size, size, alpha=False, float_buffer=data)
    if data:
        img.colorspace_settings.name = "Non-Color"
    return img


def _target(objects, img):
    for o in objects:
        for mat in o.data.materials:
            tree = mat.node_tree
            node = tree.nodes.get("bake_target") or tree.nodes.new("ShaderNodeTexImage")
            node.name = "bake_target"
            node.image = img
            tree.nodes.active = node


def _surface(kind):
    """Wires every material's output for a bake: the full shader, or one channel through an emission."""
    for name, s in SOCKETS.items():
        tree, L = s["tree"], s["tree"].links
        for link in list(s["out"].inputs["Surface"].links):
            L.remove(link)
        for link in list(s["emit"].inputs["Color"].links):
            L.remove(link)
        if kind == "shader":
            L.new(s["bsdf"].outputs["BSDF"], s["out"].inputs["Surface"])
        elif kind == "metal":
            L.new(s["metal"], s["emit"].inputs["Color"])
            L.new(s["emit"].outputs["Emission"], s["out"].inputs["Surface"])
        elif kind == "glow":
            s["emit"].inputs["Color"].default_value = (*s["glow"], 1)
            L.new(s["emit"].outputs["Emission"], s["out"].inputs["Surface"])


def _pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def _save(pixels, path, data=False):
    h, w = pixels.shape[:2]
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=False, float_buffer=False)
    if data:
        img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.ascontiguousarray(pixels, dtype=np.float32).ravel())
    img.filepath_raw = path
    img.file_format = "JPEG" if path.endswith(".jpg") else "PNG"
    scene = bpy.context.scene
    scene.render.image_settings.quality = 92
    img.save()
    bpy.data.images.remove(img)


def bake(objects, folder, size=2048, glow=False):
    """Bakes the atlas of the objects into folder: albedo.jpg (occlusion multiplied in), normal.png, orm.png, and emission.png when something glows."""
    os.makedirs(folder, exist_ok=True)
    scene = bpy.context.scene
    gpu()
    scene.cycles.samples = 16
    bake_settings = scene.render.bake
    bake_settings.margin = 6
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]

    def run(kind, img, **kw):
        _target(objects, img)
        bpy.ops.object.bake(type=kind, use_clear=True, **kw)
        return _pixels(img)

    _surface("shader")
    colour = run("DIFFUSE", _image("albedo", size), pass_filter={"COLOR"})
    scene.cycles.samples = 64
    ao = run("AO", _image("ao", size, True))
    scene.cycles.samples = 16
    normal = run("NORMAL", _image("normal", size, True), normal_space="TANGENT")
    rough = run("ROUGHNESS", _image("rough", size, True))
    scene.cycles.samples = 4
    _surface("metal")
    metal = run("EMIT", _image("metal", size, True))
    emission = None
    if glow:
        _surface("glow")
        emission = run("EMIT", _image("glow", size, True))
    _surface("shader")
    occlusion = ao[..., 0:1]
    albedo = colour.copy()
    albedo[..., :3] = colour[..., :3] * (0.45 + 0.55 * occlusion)
    _save(albedo, os.path.join(folder, "albedo.jpg"))
    _save(normal, os.path.join(folder, "normal.png"), data=True)
    orm = np.ones_like(colour)
    orm[..., 0] = occlusion[..., 0]
    orm[..., 1] = np.clip(rough[..., 0], 0.05, 1)
    orm[..., 2] = np.clip(metal[..., 0], 0, 1)
    _save(orm, os.path.join(folder, "orm.png"), data=True)
    if emission is not None:
        _save(emission, os.path.join(folder, "emission.png"))
    return albedo


def tread_tile(folder, size=256):
    """
    The tread's tile, made from a height field: one heavy plate (v 0..1 one plate; u 0.12-0.88 its face, the rest its
    sides), blocky with a groove across its middle and a notch at each side, of grey stone-like cast metal.
    """
    os.makedirs(folder, exist_ok=True)
    w, h = size * 2, size
    u = (np.arange(w) + 0.5) / w
    v = (np.arange(h) + 0.5) / h
    U, V = np.meshgrid(u, v)
    rng = np.random.default_rng(7)

    def smooth_noise(scale, seed):
        r = np.random.default_rng(seed)
        g = r.random((scale + 1, scale * 2 + 1))
        gy, gx = (V * scale) % scale, (U * scale * 2)
        i0, j0 = np.floor(gy).astype(int), np.floor(gx).astype(int)
        fy, fx = gy - i0, gx - j0
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        i1, j1 = (i0 + 1) % scale, np.minimum(j0 + 1, scale * 2)
        a = g[i0, j0] * (1 - fx) + g[i0, j1] * fx
        b = g[i1, j0] * (1 - fx) + g[i1, j1] * fx
        return a * (1 - fy) + b * fy

    grain = sum(smooth_noise(s, s) / (1 + k) for k, s in enumerate((4, 9, 21, 47)))
    grain = (grain - grain.min()) / (grain.max() - grain.min())
    speck = rng.random((h, w))
    # Across the face (u 0.12..0.88), the plate's own width; v, along the belt.
    face = np.clip((U - 0.12) / 0.76, 0, 1)
    side = (U < 0.12) | (U > 0.88)

    def ramp(x, a, b):
        return np.clip((x - a) / (b - a), 0, 1)

    # A plate fills v 0.08..0.92, its edges bevelled; between plates a deep gap.
    plate = ramp(V, 0.04, 0.14) * ramp(1 - V, 0.04, 0.14)
    plate *= np.where(side, 1.0, ramp(face, 0.0, 0.05) * ramp(1 - face, 0.0, 0.05))
    # A groove across the middle, and notches at the plate's ends of the face.
    groove = 1 - 0.55 * np.exp(-((V - 0.5) / 0.045) ** 2) * ramp(face, 0.18, 0.24) * ramp(1 - face, 0.18, 0.24)
    notch = 1 - 0.5 * (np.exp(-((V - 0.5) / 0.12) ** 2) * (np.exp(-(face / 0.07) ** 2) + np.exp(-((1 - face) / 0.07) ** 2)))
    # A raised block on the face of each plate, its edges sloped.
    block = ramp(V, 0.16, 0.26) * ramp(1 - V, 0.16, 0.26) * np.where(side, 0.0, ramp(face, 0.04, 0.12) * ramp(1 - face, 0.04, 0.12))
    height = plate * (0.55 + 0.45 * block) * groove * notch + 0.05 * grain * plate + 0.02 * speck * plate
    # Normal from the height's slopes (the tile is 0.8 m across and some 0.32 m along).
    dy, dx = np.gradient(height)
    strength = 9.0
    n = np.dstack((-dx * strength * (w / 512), -dy * strength * (h / 256), np.ones_like(height)))
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    normal = np.dstack((n * 0.5 + 0.5, np.ones_like(height)))
    # Colour: grey cast metal mottled like stone, darker in the gaps and grooves, a little rust-brown grime low.
    base = 0.42 + 0.16 * grain + 0.07 * (speck - 0.5)
    occl = 0.12 + 0.88 * np.clip(height / 0.75, 0, 1) ** 0.5
    grey = base * occl
    albedo = np.dstack((grey * 1.04, grey, grey * 0.95, np.ones_like(grey)))
    rough = 0.6 + 0.3 * (1 - plate) + 0.08 * grain
    orm = np.dstack((occl, np.clip(rough, 0, 1), 0.55 * plate, np.ones_like(grey)))
    # Image rows run from the bottom; v here runs with the rows, as the belt's uvs are written (no flip).
    _save(np.clip(albedo, 0, 1), os.path.join(folder, "albedo.png"))
    _save(np.clip(normal, 0, 1), os.path.join(folder, "normal.png"), data=True)
    _save(np.clip(orm, 0, 1), os.path.join(folder, "orm.png"), data=True)


# ---- export ---------------------------------------------------------------------------------------------------

FLIP = Matrix.Diagonal((1, -1, 1, 1))


def _triangles(obj, flip_v=True):
    """An object's triangles in the export's axes (y mirrored): positions, corner normals and uvs, world space."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    mesh = ev.to_mesh()
    mesh.calc_loop_triangles()
    mw = FLIP @ obj.matrix_world
    turn = mw.to_3x3()
    uv = mesh.uv_layers.active.data if mesh.uv_layers.active else None
    normals = mesh.corner_normals
    out = []
    for lt in mesh.loop_triangles:
        tri = []
        for l in lt.loops:
            p = mw @ mesh.vertices[mesh.loops[l].vertex_index].co
            n = (turn @ normals[l].vector).normalized()
            t = (uv[l].uv[0], 1 - uv[l].uv[1] if flip_v else uv[l].uv[1]) if uv else (0, 0)
            tri.append((p, n, t))
        out.append(tri)
    ev.to_mesh_clear()
    return out


def part(tris, maps, local=Matrix.Identity(4), glow=1.0):
    """Triangles as a part of the export format, in a node's space (`local` takes them there from the world)."""
    turn = local.to_3x3()
    p, n, uv = [], [], []
    for tri in tris:
        for pos, nor, t in tri:
            p += [round(c, 5) for c in local @ pos]
            n += [round(c, 4) for c in (turn @ nor).normalized()]
            uv += [round(t[0], 5), round(t[1], 5)]
    entry = {"texture": "", "diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "positions": p,
             "normals": n, "uvs": uv, "indices": list(range(len(p) // 3)), "maps": maps}
    if glow != 1.0:
        entry["emissionEnergy"] = glow
    return entry


def shadow(length, width, at=(0, 0)):
    """The flat half-clear black plate the original laid under its machines (the classic look draws it)."""
    x0, x1, y0, y1 = at[0] - length / 2, at[0] + length / 2, at[1] - width / 2, at[1] + width / 2
    corners = [(x0, y0, 0.05), (x1, y0, 0.05), (x1, y1, 0.05), (x0, y0, 0.05), (x1, y1, 0.05), (x0, y1, 0.05)]
    return {"texture": "", "diffuse": [0, 0, 0, 0.498039], "ambient": [0, 0, 0], "emissive": [0, 0, 0],
            "positions": [c for p in corners for c in p], "normals": [0, 0, 1] * 6, "uvs": [0, 0] * 6, "indices": list(range(6))}


def maps_of(folder, classic, race, glow=False, kind="jpg"):
    """A texture folder's maps, relative to classic/, the albedo in the race's colour (tools/race-recolour.ps1)."""
    rel = os.path.relpath(folder, classic).replace("\\", "/")
    albedo = "albedo.jpg" if race == "red" else f"albedo-{race}.jpg"
    maps = {"albedo": f"{rel}/{albedo}", "normal": f"{rel}/normal.png", "orm": f"{rel}/orm.png"}
    if glow:
        maps["emission"] = f"{rel}/emission.png"
    return maps


def tread_maps(folder, classic):
    rel = os.path.relpath(folder, classic).replace("\\", "/")
    return {"albedo": f"{rel}/albedo.png", "normal": f"{rel}/normal.png", "orm": f"{rel}/orm.png"}


def write(classic, model_id, races_model):
    """Writes classic/wired/models/<race>/<id>.json for each race: `races_model(race)` gives the model."""
    for race in RACES:
        model = races_model(race)
        model["id"] = model_id
        folder = os.path.join(classic, "wired", "models", race)
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, model_id + ".json"), "w") as f:
            json.dump(model, f, separators=(",", ":"))


def flat_parts(nodes):
    """Every node's parts in the machine's space, as the export's top-level parts (rest pose)."""
    world = []
    for i, node in enumerate(nodes):
        m = world_matrix(nodes, i)
        turn = m.to_3x3()
        for p in node["parts"]:
            q = dict(p)
            pos, nor = p["positions"], p["normals"]
            q["positions"] = [round(c, 5) for k in range(0, len(pos), 3) for c in m @ Vector(pos[k:k + 3])]
            q["normals"] = [round(c, 4) for k in range(0, len(nor), 3) for c in (turn @ Vector(nor[k:k + 3])).normalized()]
            world.append(q)
    return world


def matrix(t):
    """An export transform (x, y, z axes, then the origin) as a Matrix."""
    m = Matrix.Identity(4)
    for c in range(3):
        for r in range(3):
            m[r][c] = t[c * 3 + r]
        m[c][3] = t[9 + c]
    return m


def world_matrix(nodes, i):
    n = nodes[i]
    m = matrix(n["transform"])
    return m if n["parent"] < 0 or n["parent"] == i else world_matrix(nodes, n["parent"]) @ m


def translation(x, y, z):
    return [1, 0, 0, 0, 1, 0, 0, 0, 1, x, y, z]


# ---- pictures -------------------------------------------------------------------------------------------------


# A reference sheet's four views (yaw, pitch): the front, the back, the right side and the left (Blender's x is forward and
# the left is +y), drawn to scale on white, for remaking a model elsewhere (an image-to-3D tool, an image model).
SHEET_VIEWS = ((0, 0), (180, 0), (90, 0), (270, 0))

# Whether a recipe's pictures are the reference sheet (its --sheet) rather than the previews.
SHEET = False


def sheet(objects, path, size=1024):
    """Renders the objects from the front, the back, the right and the left, flat (orthographic) on white, one picture per
    view (<path>_0.png ... _3.png, in SHEET_VIEWS' order), all at one scale."""
    return preview(objects, path, views=SHEET_VIEWS, size=(size, size), ortho=True)


def preview(objects, path, views=((35, 18), (90, 8)), size=(900, 700), reference=None, ortho=False):
    """Renders the objects with their baked maps from front three-quarter and the side (Cycles), one picture per view;
    ortho draws them flat on white, every view at one scale."""
    scene = bpy.context.scene
    gpu()
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.film_transparent = False
    world = bpy.data.worlds.new("w") if not scene.world else scene.world
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1) if ortho else (0.45, 0.5, 0.6, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9 if ortho else 0.6
    if "sun" not in bpy.data.objects:
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy = 4
        sun.rotation_euler = (math.radians(50), 0, math.radians(30))
        scene.collection.objects.link(sun)
    pts = [o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centre, radius = (lo + hi) / 2, (hi - lo).length / 2
    cam = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    if cam.name not in scene.collection.objects:
        scene.collection.objects.link(cam)
    cam.data.lens = 50
    cam.data.type = "ORTHO" if ortho else "PERSP"
    cam.data.ortho_scale = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z) * 1.12
    if ortho:
        # White behind the machine, the light still from the sun and the sky.
        scene.view_settings.view_transform = "Standard"
    scene.camera = cam
    shots = []
    for k, (yaw, pitch) in enumerate(views):
        d = radius * 3.0
        a, e = math.radians(yaw), math.radians(pitch)
        cam.location = centre + Vector((math.cos(a) * math.cos(e), -math.sin(a) * math.cos(e), math.sin(e))) * d
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
        shot = path.replace(".png", f"_{k}.png")
        scene.render.filepath = shot
        bpy.ops.render.render(write_still=True)
        shots.append(shot)
    return shots


def show_baked(objects, folder, tread_folder=None, glow=False):
    """Gives the objects a material that shows the baked maps, for the preview."""
    def load(name, data=False):
        img = bpy.data.images.load(os.path.join(folder, name))
        if data:
            img.colorspace_settings.name = "Non-Color"
        return img
    mat = bpy.data.materials.new("baked")
    mat.use_nodes = True
    t = mat.node_tree
    bsdf = t.nodes["Principled BSDF"]
    a = t.nodes.new("ShaderNodeTexImage"); a.image = load("albedo.jpg")
    o = t.nodes.new("ShaderNodeTexImage"); o.image = load("orm.png", True)
    n = t.nodes.new("ShaderNodeTexImage"); n.image = load("normal.png", True)
    nm = t.nodes.new("ShaderNodeNormalMap")
    sep = t.nodes.new("ShaderNodeSeparateColor")
    t.links.new(a.outputs["Color"], bsdf.inputs["Base Color"])
    t.links.new(o.outputs["Color"], sep.inputs["Color"])
    t.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    t.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    t.links.new(n.outputs["Color"], nm.inputs["Color"])
    t.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if glow:
        e = t.nodes.new("ShaderNodeTexImage"); e.image = load("emission.png")
        t.links.new(e.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 3.0
    for obj in objects:
        if obj.data.materials and obj.data.materials[0].name.startswith("tread"):
            continue
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    if tread_folder:
        tm = bpy.data.materials.new("tread_shown")
        tm.use_nodes = True
        tt = tm.node_tree
        tb = tt.nodes["Principled BSDF"]
        ta = tt.nodes.new("ShaderNodeTexImage"); ta.image = bpy.data.images.load(os.path.join(tread_folder, "albedo.png"))
        tn = tt.nodes.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(os.path.join(tread_folder, "normal.png"))
        tn.image.colorspace_settings.name = "Non-Color"
        tnm = tt.nodes.new("ShaderNodeNormalMap")
        tt.links.new(ta.outputs["Color"], tb.inputs["Base Color"])
        tt.links.new(tn.outputs["Color"], tnm.inputs["Color"])
        tt.links.new(tnm.outputs["Normal"], tb.inputs["Normal"])
        tb.inputs["Roughness"].default_value = 0.7
        for obj in objects:
            if obj.data.materials and obj.data.materials[0].name.startswith("tread"):
                obj.data.materials.clear()
                obj.data.materials.append(tm)
