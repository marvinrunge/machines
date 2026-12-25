"""The control kit's walls, pillar, corner columns and crate with real depth (headless Blender 5.2), run after control_kit.py:

    blender -b --factory-startup --python tools/blender/control_relief.py [-- --only ctrl_wall,ctrl_pillar] [-- --preview DIR]

tools/blender/CONTROL-KIT.md has the plan ("Where depth can go"). control_kit.py writes every piece as a flat box; this
overwrites the pieces whose faces carry machinery (ctrl_wall, ctrl_wall_plain, ctrl_wall_low, ctrl_wall_corner,
ctrl_wall_low_corner, ctrl_pillar, ctrl_crate_large) with the same box, its textured faces replaced by a relief: a grid
of about 1 to 2 cm cells, each sunk into the piece by a depth map drawn from the texture's own layout (the cylinders,
pipes, rails and plinths placed by hand from the picture, the dark machinery between them sunk by its brightness),
decimated to a few thousand triangles, and a normal map made from the texture's fine brightness (rivets, scratches) for
the detail the decimation drops.

Everything goes INTO the piece, nothing out of it: the box's faces stay its outermost plane, so the bounds and frame are
the flat kit's. DeckView sets a wall module with its front (the box's max z) on the deck's face and the deck's paths
stop there; relief standing out of it would move the module back or into the machines' way. The cylinders' crowns
reach the face, the dark back behind them lies up to 0.42 m deep. Every edge of a textured face is at the face plane
(a 0.2 m strip at the walls' sides and foot, a few centimetres elsewhere), so modules, corner columns, door frames and
pillars meet as the flat kit did; a pipe that runs to a wall's side ends in that strip with its crown at the face, as
if it went into the next plate. The floors stay flat (control_kit.py's).
"""
import json
import math
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

REPO = Path(__file__).resolve().parents[2]
PROPS = REPO / "game" / "assets" / "story" / "props"
TEXTURES = REPO / "tools" / "blender" / "control_textures"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = set(ARGS[ARGS.index("--only") + 1].split(",")) if "--only" in ARGS else None
PREVIEW = Path(ARGS[ARGS.index("--preview") + 1]) if "--preview" in ARGS else None
WORK = Path(tempfile.mkdtemp(prefix="control_relief_"))

# ---------------------------------------------------------------------------------------------------------------- maps


def px(y):
    """A row of the 2048 px textures as measured on them (from the top, in 1932ths: they were measured at that size) to v up."""
    return 1.0 - y / 1932.0


def ux(x):
    return x / 1932.0


class Tex:
    """A texture's brightness as an array (v up, as Blender's pixels), sampled bilinearly, and its normal map."""

    def __init__(self, name):
        image = bpy.data.images.load(str(TEXTURES / f"{name}.jpg"))
        w, h = image.size
        rgba = np.array(image.pixels[:], dtype=np.float32).reshape(h, w, 4)
        self.name = name
        self.full = rgba[..., 0] * 0.2126 + rgba[..., 1] * 0.7152 + rgba[..., 2] * 0.0722
        small = self.full.reshape(h // 4, 4, w // 4, 4).mean(axis=(1, 3))
        self.lum = blur(small, 3)
        self.normal_path = None

    def sample(self, u, v):
        h, w = self.lum.shape
        x = np.mod(u, 1.0) * w - 0.5
        y = np.clip(v, 0, 1) * h - 0.5
        x0 = np.floor(x).astype(int)
        y0 = np.clip(np.floor(y).astype(int), 0, h - 1)
        fx, fy = x - x0, np.clip(y - y0, 0, 1)
        x0, x1 = x0 % w, (x0 + 1) % w
        y1 = np.clip(y0 + 1, 0, h - 1)
        top = self.lum[y0, x0] * (1 - fx) + self.lum[y0, x1] * fx
        bottom = self.lum[y1, x0] * (1 - fx) + self.lum[y1, x1] * fx
        return top * (1 - fy) + bottom * fy

    def normal_map(self, strength):
        """The fine relief the geometry cannot hold: the brightness's high-pass taken as height, 1024 px, OpenGL (y up) as glTF has it."""
        if self.normal_path:
            return self.normal_path
        h, w = self.full.shape
        lum = self.full.reshape(h // 2, 2, w // 2, 2).mean(axis=(1, 3))
        fine = lum - blur(lum, 6)
        fine = np.clip(fine, -0.25, 0.25)
        dx = (np.roll(fine, -1, axis=1) - np.roll(fine, 1, axis=1)) * 0.5
        dy = (np.roll(fine, -1, axis=0) - np.roll(fine, 1, axis=0)) * 0.5
        n = np.stack([-dx * strength, -dy * strength, np.ones_like(dx)], axis=-1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        rgba = np.concatenate([(n + 1) * 0.5, np.ones((*n.shape[:2], 1), np.float32)], axis=-1).astype(np.float32)
        image = bpy.data.images.new(f"{self.name}_normal", lum.shape[1], lum.shape[0], alpha=False, float_buffer=False)
        image.colorspace_settings.name = "Non-Color"
        image.pixels.foreach_set(rgba.ravel())
        path = WORK / f"{self.name}_normal.jpg"
        image.filepath_raw = str(path)
        image.file_format = "JPEG"
        bpy.context.scene.render.image_settings.quality = 92
        image.save()
        self.normal_path = path
        return path


def blur(a, r):
    """A box blur of radius r, three times (near a Gaussian), wrapping across (the textures tile across)."""
    for _ in range(3):
        for axis in (0, 1):
            acc = np.zeros_like(a)
            for k in range(-r, r + 1):
                acc += np.roll(a, k, axis=axis)
            a = acc / (2 * r + 1)
    return a


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def round_profile(x):
    """A cylinder's section across it: 1 on its crown, 0 at its sides (x in half widths)."""
    return np.sqrt(np.clip(1 - x * x, 0, 1))


def ends(t, t0, t1, r):
    """1 between t0 and t1, rounded off over r at both ends (a cylinder's domed end seen from the front)."""
    a = np.clip((t - t0) / r, 0, 1)
    b = np.clip((t1 - t) / r, 0, 1)
    return np.sqrt(np.clip(1 - (1 - np.minimum(a, b)) ** 2, 0, 1))


def vertical(depth, s, t, centre, half, t0, t1, crown, back=None):
    """A vertical cylinder (metres across s, up t) set into depth: its crown that deep, standing out of the back behind it."""
    prof = round_profile((s - centre) / half) * ends(t, t0, t1, half * 0.7)
    base = depth if back is None else np.maximum(depth, back)
    return np.minimum(depth, base - (base - crown) * prof)


def horizontal(depth, t, centre, half, crown, back):
    prof = round_profile((t - centre) / half)
    return np.minimum(depth, back - (back - crown) * prof)


def groove(depth, x, centre, width, deep, where=True):
    """A seam: a V of that width cut that deep into the plate."""
    cut = deep * np.clip(1 - np.abs(x - centre) / (width / 2), 0, 1)
    return np.where(where, depth + cut, depth)


def strips(depth, s, t, width, height, side, foot, top):
    """The contact strips at the face plane: the depth fades to 0 over 3 cm inside them."""
    d = np.minimum.reduce([s - side, width - side - s, t - foot, height - top - t])
    return depth * smooth(0.0, 0.03, d)


# ---------------------------------------------------------------------------------------------------------- the faces


def spine(s, t, w, h, tex):
    """spine_b over a 4 x 8 m wall: rib band, dark band, the big horizontal pipe, the machinery field with its cylinders,
    the copper rail, the brass plinth. Depth in metres into the wall (0: the face)."""
    u, v = s / w, t / h
    m = h / 8.0  # the measures below are for the 8 m wall
    lum = tex.sample(u, v)
    lit = smooth(0.05, 0.30, lum)
    d = np.zeros_like(s)
    # The rib band at the top (its ribs from the picture's light), the dark band under it.
    d = np.where(v > px(250), 0.15 - 0.11 * lit, d)
    d = np.where((v <= px(250)) & (v > px(365)), 0.32 - 0.16 * lit, d)
    # The machinery field: its dark back deep, the lit bits forward.
    field = (v <= px(485)) & (v > px(1480))
    d = np.where(field, 0.42 - 0.20 * lit, d)
    d = np.where((v <= px(365)) & (v > px(485)), 0.36, d)
    # The big pipe across (its crown at the face; it ends in the side strips as if it ran into the next plate).
    tp0, tp1 = h * px(485), h * px(365)
    d = np.where((t > tp0 - 0.02) & (t < tp1 + 0.02), horizontal(d, t, (tp0 + tp1) / 2, (tp1 - tp0) / 2 + 0.01, 0.0, 0.40), d)
    # The cylinders, measured on the picture: centre and half width across, top and bottom (rows), crown.
    for cx, hw, y0, y1, crown in ((420, 80, 515, 1390, 0.02), (808, 72, 570, 1400, 0.03), (1205, 68, 565, 1090, 0.0),
                                  (1210, 55, 1120, 1390, 0.05), (1380, 62, 520, 1290, 0.02), (1780, 66, 580, 1400, 0.03),
                                  (210, 16, 730, 1300, 0.12)):
        d = vertical(d, s, t, ux(cx) * w, ux(hw) * w, h * px(y1), h * px(y0), crown)
    # The copper rail in its slot, the slot under it, the plinth at the face with its seams.
    slot = (v <= px(1480)) & (v > px(1560))
    d = np.where(slot, 0.14, d)
    tr0, tr1 = h * px(1505), h * px(1480)
    d = np.where((t > tr0 - 0.01) & (t < tr1 + 0.01), horizontal(d, t, (tr0 + tr1) / 2, (tr1 - tr0) / 2 + 0.012, 0.02, 0.14), d)
    plinth = v <= px(1560)
    for x in (485, 965, 1445):
        d = groove(d, s, ux(x) * w, 0.03, 0.015, plinth & (t > 0.2 * m))
    return d


def spine2(s, t, w, h, tex):
    """spine2_b: the big pipe along the top (its flange), the riveted plate set back 6 cm with its seams, the copper rail,
    the plinth at the face."""
    u, v = s / w, t / h
    d = np.full_like(s, 0.06)
    # Behind and above the pipe.
    d = np.where(v > px(412), 0.30, d)
    tp0, tp1 = h * px(412), h * px(52)
    pipe = horizontal(d, t, (tp0 + tp1) / 2, (tp1 - tp0) / 2 + 0.01, 0.03, 0.42)
    d = np.where((t > tp0 - 0.02) & (t < tp1 + 0.02), pipe, d)
    # The flange round it, at the face.
    tf0, tf1 = h * px(440), h * px(20)
    ring = (s > ux(1705) * w) & (s < ux(1755) * w)
    d = np.where(ring, horizontal(d, t, (tf0 + tf1) / 2, (tf1 - tf0) / 2, 0.0, 0.42), d)
    # The plate's seams.
    plate = (v <= px(412)) & (v > px(1480))
    for x in (485, 965, 1445):
        d = groove(d, s, ux(x) * w, 0.03, 0.012, plate)
    d = groove(d, t, h * px(985), 0.03, 0.012, plate & (s > 0.25) & (s < w - 0.25))
    # The copper rail, its slot, the plinth.
    slot = (v <= px(1480)) & (v > px(1520))
    d = np.where(slot, 0.10, d)
    tr0, tr1 = h * px(1505), h * px(1480)
    d = np.where((t > tr0 - 0.01) & (t < tr1 + 0.01), horizontal(d, t, (tr0 + tr1) / 2, (tr1 - tr0) / 2 + 0.012, 0.0, 0.10), d)
    plinth = v <= px(1520)
    d = np.where(plinth, 0.0, d)
    for x in (485, 965, 1445):
        d = groove(d, s, ux(x) * w, 0.03, 0.015, plinth & (t > 0.2 * h / 8))
    return d


# stpip_b's pipes: centre and half width across (1932ths), how far forward (1: fully round).
PIPES = ((122, 60), (372, 30), (650, 77), (1047, 65), (1270, 60), (1477, 28), (1750, 78))
# Their flanges and clamps: pipe, rows of their middle, half height (1932ths).
FLANGES = ((0, 270, 22), (0, 518, 22), (0, 1652, 26), (1, 510, 14), (1, 1550, 14), (2, 815, 28), (2, 1420, 28), (2, 1637, 26),
           (3, 265, 18), (3, 1398, 20), (3, 1645, 22), (4, 522, 18), (4, 1258, 22), (5, 508, 12), (5, 1335, 12),
           (6, 238, 28), (6, 962, 28), (6, 1648, 25))


def pipes(s, t, w, h, tex, u0, back):
    """stpip_b with the texture starting at u0 (so its edges fall on the plate, not a pipe): the plate `back` deep, its two
    rails a little forward, the pipes round to the face (the thin ones a little behind), their flanges at the face."""
    u = u0 + s / w
    v = t / h
    d = np.full_like(s, back)
    for y in (260, 1655):
        d = np.where(np.abs(v - px(y)) < 35 / 1932, back * 0.55, d)

    def across(c):
        return (np.mod(u - ux(c) + 0.5, 1.0) - 0.5) * w

    for cx, hw in PIPES:
        half = ux(hw) * w
        crown = 0.0 if hw > 40 else back * 0.3
        d = np.minimum(d, back - (back - crown) * round_profile(across(cx) / half))
    for i, y, hh in FLANGES:
        cx, hw = PIPES[i]
        half = ux(hw + 24) * w
        prof = round_profile(across(cx) / half) * (np.abs(v - px(y)) < hh / 1932)
        d = np.minimum(d, back - back * np.sqrt(prof))
    return d


def rust(s, t, w, h, tex, tile_w, tile_h):
    """rust_b on the corner columns: the plates' seams (every half tile) as 1 cm grooves; the rivets are in the normal map."""
    d = np.zeros_like(s)
    u = s / tile_w
    v = t / tile_h
    for k in range(0, int(h / tile_h * 2) + 2):
        d = groove(d, t, k * tile_h / 2, 0.025, 0.012)
    for k in range(0, int(w / tile_w * 2) + 2):
        d = groove(d, s, k * tile_w / 2, 0.025, 0.012)
    return d


# -------------------------------------------------------------------------------------------------------- the meshes


def material(name, tex=None, strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Metallic"].default_value = 0.0
    if tex is None:
        bsdf.inputs["Base Color"].default_value = (0.012, 0.011, 0.010, 1)
        return mat
    node = nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(TEXTURES / f"{tex.name}.jpg"), check_existing=True)
    mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    if strength > 0:
        nimg = nodes.new("ShaderNodeTexImage")
        nimg.image = bpy.data.images.load(str(tex.normal_map(strength)), check_existing=True)
        nimg.image.colorspace_settings.name = "Non-Color"
        nmap = nodes.new("ShaderNodeNormalMap")
        mat.node_tree.links.new(nimg.outputs["Color"], nmap.inputs["Color"])
        mat.node_tree.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


SIDES = {
    # origin corner (index into the box's lo/hi per axis), across, up, outward: Blender axes, front -y.
    "front": ((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)),
    "right": ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)),
    "back": ((1, 1, 0), (-1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "left": ((0, 1, 0), (0, -1, 0), (0, 0, 1), (-1, 0, 0)),
}


def relief_face(name, lo, hi, side, depth_fn, cell, tris, mat, uv_fn):
    """One side of the box lo..hi as a relief grid sunk by depth_fn(s, t, width, height), decimated to about `tris`."""
    corner, across, up, out = (np.array(a, float) for a in SIDES[side])
    lo, hi = np.array(lo, float), np.array(hi, float)
    origin = np.where(corner > 0, hi, lo)
    width = float(np.abs(across) @ (hi - lo))
    height = float(hi[2] - lo[2])
    ns, nt = max(2, round(width / cell[0])) + 1, max(2, round(height / cell[1])) + 1
    s, t = np.meshgrid(np.linspace(0, width, ns), np.linspace(0, height, nt))
    d = depth_fn(s, t, width, height)
    d[0, :] = d[-1, :] = d[:, 0] = d[:, -1] = 0.0
    pts = origin + s[..., None] * across + t[..., None] * up - d[..., None] * out
    idx = np.arange(ns * nt).reshape(nt, ns)
    quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], axis=-1).reshape(-1, 4)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pts.reshape(-1, 3).tolist(), [], quads.tolist())
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    activate(ob)
    mod = ob.modifiers.new("decimate", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = min(1.0, tris / (2 * len(quads)))
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    # Back onto the box's exact edges and face plane (the decimation moves them by fractions of a millimetre).
    lo_s, hi_s = 0.0, width
    for v in mesh.vertices:
        p = np.array(v.co)
        rel = p - origin
        ss, tt, dd = rel @ across, rel @ up, -(rel @ out)
        ss = lo_s if abs(ss - lo_s) < 1e-3 else hi_s if abs(ss - hi_s) < 1e-3 else ss
        tt = 0.0 if abs(tt) < 1e-3 else height if abs(tt - height) < 1e-3 else tt
        dd = 0.0 if abs(dd) < 1.5e-3 else max(dd, 0.0)
        v.co = origin + ss * across + tt * up - dd * out
    mesh.materials.append(mat)
    uv = mesh.uv_layers.new()
    for poly in mesh.polygons:
        poly.use_smooth = True
        for loop in poly.loop_indices:
            rel = np.array(mesh.vertices[mesh.loops[loop].vertex_index].co) - origin
            uv.data[loop].uv = uv_fn(rel @ across, rel @ up, width, height)
    try:
        mesh.set_sharp_from_angle(angle=math.radians(38))
    except AttributeError:
        pass
    return ob


def flat_faces(name, lo, hi, sides, mat):
    """The box's other sides, flat, in black."""
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    corners = {"front": (0, 1, 5, 4), "back": (2, 3, 7, 6), "left": (3, 0, 4, 7), "right": (1, 2, 6, 5), "top": (4, 5, 6, 7), "bottom": (3, 2, 1, 0)}
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(v, [], [corners[s] for s in sides])
    mesh.materials.append(mat)
    mesh.uv_layers.new()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def textured_flat(name, lo, hi, side, mat, span):
    """A side kept flat but textured as control_kit.py does (the crate's rusted ends and top)."""
    ob = flat_faces(name, lo, hi, [side], mat)
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    w, h = {"front": (x1 - x0, z1 - z0), "back": (x1 - x0, z1 - z0), "left": (y1 - y0, z1 - z0), "right": (y1 - y0, z1 - z0),
            "top": (x1 - x0, y1 - y0)}[side]
    su, sv = w / span[0], h / span[1]
    for loop, c in zip(ob.data.polygons[0].loop_indices, [(0, 0), (su, 0), (su, sv), (0, sv)]):
        ob.data.uv_layers[0].data[loop].uv = c
    return ob


def activate(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def join(name, parts):
    activate(parts[0])
    for p in parts[1:]:
        p.select_set(True)
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    return ob


def export(ob, note):
    activate(ob)
    bpy.ops.export_scene.gltf(filepath=str(PROPS / f"{ob.name}.glb"), export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_image_format="AUTO", export_tangents=True, export_cameras=False,
                              export_lights=False, export_animations=False)
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    car = {"name": ob.name, "kind": "kit", "frame": "GLB frame: metres, y up, the front faces +Z, origin at the bottom centre",
           "bounds": {"min": [round(lo[0], 3), round(lo[2], 3), round(-hi[1], 3)], "max": [round(hi[0], 3), round(hi[2], 3), round(-lo[1], 3)]},
           "height": round(hi[2] - lo[2], 3), "tris": tris,
           "source": "tools/blender/control_relief.py: control's textures redrawn by Gemini, the faces in relief (sunk into the box)",
           "note": note}
    (PROPS / f"{ob.name}.json").write_text(json.dumps(car, indent=2) + "\n", "utf-8")
    print(f"{ob.name}: {tris} tris, bounds {car['bounds']}")
    return ob


# ------------------------------------------------------------------------------------------------------------ pieces


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    tex = {n: Tex(n) for n in ("spine_b", "spine2_b", "stpip_b", "rust_b")}
    black = material("ctrl_black")
    spine_m = material("ctrl_spine", tex["spine_b"], 2.5)
    spine2_m = material("ctrl_spine2", tex["spine2_b"], 2.5)
    pipes_m = material("ctrl_pipes", tex["stpip_b"], 2.0)
    rust_m = material("ctrl_rust", tex["rust_b"], 3.0)
    rust_flat = material("ctrl_rust_flat", tex["rust_b"], 3.0)
    built = []

    def want(name):
        return ONLY is None or name in ONLY

    def once(s, t, w, h):
        return (s / w, t / h)

    def wall(name, h, fn, texname, mat, tris, note):
        lo, hi = (-2, -0.5, 0), (2, 0.5, h)
        face = relief_face(name + "_front", lo, hi, "front",
                           lambda s, t, w, hh: strips(fn(s, t, w, hh, tex[texname]), s, t, w, hh, 0.2, 0.2, 0.05),
                           (0.0125, 0.0125), tris, mat, once)
        rest = flat_faces(name + "_rest", lo, hi, ["back", "left", "right", "top", "bottom"], black)
        built.append(export(join(name, [face, rest]), note))

    if want("ctrl_wall"):
        wall("ctrl_wall", 8, spine, "spine_b", spine_m, 3600, "control's spine_b in relief: cylinders, pipe, rail, plinth")
    if want("ctrl_wall_plain"):
        wall("ctrl_wall_plain", 8, spine2, "spine2_b", spine2_m, 2400, "control's spine2_b in relief: pipe, plate, rail, plinth")
    if want("ctrl_wall_low"):
        wall("ctrl_wall_low", 4, spine2, "spine2_b", spine2_m, 2000, "control's spine2_b in relief: pipe, plate, rail, plinth")

    # Corner columns: rust_b once over 1 x 2 m, its plates' seams as grooves, square corners.
    for name, h in (("ctrl_wall_corner", 8), ("ctrl_wall_low_corner", 4)):
        if not want(name):
            continue
        lo, hi = (-0.4, -0.14, 0), (0.14, 0.4, h)
        faces = [relief_face(f"{name}_{side}", lo, hi, side,
                             lambda s, t, w, hh: strips(rust(s, t, w, hh, tex["rust_b"], 1, 2), s, t, w, hh, 0.015, 0.02, 0.02),
                             (0.005, 0.01), 300 if h == 8 else 200, rust_m, lambda s, t, w, hh: (s / 1, t / 2))
                 for side in ("front", "right", "back", "left")]
        rest = flat_faces(name + "_rest", lo, hi, ["top", "bottom"], black)
        built.append(export(join(name, faces + [rest]), "control's rust_b, its seams as grooves"))

    # The pillar: stpip_b all round (1 x 4 m a copy), the texture moved so that each face's corners fall on plate.
    u0 = ux(1600)
    if want("ctrl_pillar"):
        lo, hi = (-0.5, -0.5, 0), (0.5, 0.5, 8)
        faces = [relief_face(f"ctrl_pillar_{side}", lo, hi, side,
                             lambda s, t, w, hh: strips(pipes_tiled(s, t, w, hh, tex["stpip_b"], u0, 0.07, 4.0),
                                                        s, t, w, hh, 0.03, 0.02, 0.02),
                             (0.008, 0.02), 1000, pipes_m, lambda s, t, w, hh: (u0 + s / 1, t / 4))
                 for side in ("front", "right", "back", "left")]
        rest = flat_faces("ctrl_pillar_rest", lo, hi, ["top", "bottom"], black)
        built.append(export(join("ctrl_pillar", faces + [rest]), "control's stpip_b in relief: pipes and flanges round to the face"))

    # The crate: its long sides stpip_b in relief (3 x 2.1 m once), the ends and top rusted plate, flat.
    if want("ctrl_crate_large"):
        lo, hi = (-1.5, -1.1, 0), (1.5, 1.1, 2.1)
        faces = [relief_face(f"ctrl_crate_large_{side}", lo, hi, side,
                             lambda s, t, w, hh: strips(pipes(s, t, w, hh, tex["stpip_b"], u0, 0.12), s, t, w, hh, 0.08, 0.06, 0.06),
                             (0.015, 0.02), 1500, pipes_m, lambda s, t, w, hh: (u0 + s / w, t / hh))
                 for side in ("front", "back")]
        ends_ = [textured_flat(f"ctrl_crate_large_{side}", lo, hi, side, rust_flat, span)
                 for side, span in (("left", (2.2, 2.1)), ("right", (2.2, 2.1)), ("top", (1.5, 1.1)))]
        rest = flat_faces("ctrl_crate_large_rest", lo, hi, ["bottom"], black)
        built.append(export(join("ctrl_crate_large", faces + ends_ + [rest]), "control's stpip_b in relief and rust_b"))

    if PREVIEW:
        preview(built)
    print("control relief written")


def pipes_tiled(s, t, w, h, tex, u0, back, span):
    """stpip_b repeated every `span` metres up (the pillar's 8 m take two copies of the 4 m texture)."""
    return pipes(s, np.mod(t, span), w, span, tex, u0, back)


def preview(objs):
    """Quick Workbench pictures of the pieces (textured, a light from the side), for checking before Godot."""
    PREVIEW.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    for engine in ("BLENDER_WORKBENCH", "BLENDER_WORKBENCH_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "TEXTURE"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.render.resolution_x, scene.render.resolution_y = 900, 1200
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    for ob in objs:
        for o in objs:
            o.hide_render = o is not ob
        h = max(v.co.z for v in ob.data.vertices)
        cam.location = (2.2 + h * 0.15, -h * 0.9 - 2.5, h * 0.55)
        direction = np.array([0, 0, h * 0.45]) - np.array(cam.location)
        cam.rotation_euler = (math.atan2(math.hypot(direction[0], direction[1]), -direction[2]), 0,
                              math.atan2(direction[1], direction[0]) - math.pi / 2)
        scene.render.filepath = str(PREVIEW / f"{ob.name}.png")
        bpy.ops.render.render(write_still=True)


main()
