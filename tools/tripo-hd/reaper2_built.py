"""The Reaper 2 in HD out of the finished Reaper 3 (user 2026-12-17): both rigs are the same to the millimetre, and the
original's torso is the same mesh but for the right arm, which on the Reaper 2 is a pointed stub with a tall striped
antenna. So pelvis, legs and gun are taken over as they are; the torso loses its right arm pod along the plane of its
side, and gets the stub and the antenna as real geometry in the original's outline, bands and grooves raised and sunk.
    blender -b --factory-startup --python-exit-code 1 -P reaper2_built.py -- <classic> <out.json> <folder for the base maps> [<eye box from this built export>]
Starts from the Overhauled Reaper 2 (classic/remake), so it can run again. The stub and the antenna wear maps of their
own (aggressor-2-assassin-stub, -antenna): the base maps written here are flat colours times baked occlusion, over which
repaint_views.py lays the paint. The eye box comes from fit_piece.py afterwards; given a built export that has it, it is
taken over from there. Run flat_parts.py on the result."""
import json, math, os, sys
import bpy
import numpy as np

classic, target, folder, *kept = sys.argv[sys.argv.index("--") + 1:]
ID, SIBLING = "AGGRESSOR_2_ASSASSIN_L_AUTO_CANNON", "AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2"
read = lambda *p: json.load(open(os.path.join(classic, *p), encoding="utf-8"))
data = read("remake", "models", "red", ID + ".json")
sibling = {}
for n in read("built", "models", "red", SIBLING + ".json")["rig"]["nodes"]:
    sibling.setdefault(n["name"], n)
SIZE = 2048

# The plane of the torso's right side (the original's big side triangle): a point, across (u, forward), up in it (w), out (n).
O = np.array([0.0, 0.648, 0.046])
U, W, OUT = np.array([1.0, 0, 0]), np.array([0, 0.37467, 0.92716]), np.array([0, 0.92716, -0.37467])
at = lambda u, w, n: O + U * u + W * w + OUT * n
CUT = 0.0      # how far outside that plane the old arm is cut off
LOWEST = 0.06  # what lies wholly below is the neck and stays


def clipped(part):
    c = np.c_[np.array(part["positions"]).reshape(-1, 3), np.array(part["normals"]).reshape(-1, 3), np.array(part["uvs"]).reshape(-1, 2)]
    out, rim = [], []
    for poly in c.reshape(-1, 3, 8):
        d = (poly[:, :3] - O) @ OUT - CUT
        if (d <= 0).all() or poly[:, 2].max() < LOWEST:
            out.append(poly)
            continue
        if (d > 0).all():
            continue
        cut = []
        for a, b, da, db in zip(poly, np.roll(poly, -1, 0), d, np.roll(d, -1)):
            if da <= 0:
                cut.append(a)
            if da * db < 0:
                new = a + (b - a) * da / (da - db)
                cut.append(new)
                rim.append(new[:3])
        out += [np.array([cut[0], cut[k], cut[k + 1]]) for k in range(1, len(cut) - 1)]
    out = np.array(out)
    area = np.linalg.norm(np.cross(out[:, 1, :3] - out[:, 0, :3], out[:, 2, :3] - out[:, 0, :3]), axis=1)
    out = out[area > 1e-7].reshape(-1, 8)
    return {**part, "positions": np.round(out[:, :3], 5).ravel().tolist(), "normals": np.round(out[:, 3:6], 4).ravel().tolist(),
            "uvs": np.round(out[:, 6:], 6).ravel().tolist(), "indices": list(range(len(out)))}, np.array(rim)


def hull2(points):
    """The convex outline of points in a plane, counter-clockwise."""
    pts = sorted(map(tuple, np.round(points, 4)))
    def half(ps):
        h = []
        for p in ps:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return np.array(half(pts) + half(pts[::-1]))


RED, BLACK, STEEL, AMBER = (0.72, 0.07, 0.06), (0.085, 0.085, 0.09), (0.27, 0.27, 0.28), (0.86, 0.52, 0.05)


class Solid:
    """Rings of equally many corners, joined one to the next; every band a colour of its own and flat shaded."""
    def __init__(self):
        self.faces, self.tone = [], []

    def face(self, points, colour, outward):
        """A flat face (a fan), turned towards outward."""
        points = [np.asarray(p, float) for p in points]
        n = sum(np.cross(points[k] - points[0], points[k + 1] - points[0]) for k in range(1, len(points) - 1))
        if n @ outward < 0:
            points = points[::-1]
        self.faces.append(points)
        self.tone.append(colour)

    def loft(self, rings, colours, middle=None):
        for r0, r1, colour in zip(rings, rings[1:], colours):
            c = (np.mean(r0, 0) + np.mean(r1, 0)) / 2
            along = np.mean(r1, 0) - np.mean(r0, 0)
            for k in range(len(r0)):
                j = (k + 1) % len(r0)
                quad = [r0[k], r0[j], r1[j], r1[k]]
                n = np.cross(quad[2] - quad[0], quad[3] - quad[1])
                if np.linalg.norm(n) < 1e-9:
                    continue
                # the rings run the same way round, so the winding follows from the first ring's sense
                sense = np.sign(np.cross(r0[1] - r0[0], r0[2] - r0[1]) @ self.forward)
                self.faces.append(quad if sense > 0 else quad[::-1])
                self.tone.append(colour)


# ---- the torso without its right arm ----
body = sibling["body"]["parts"][0]
torso, rim = clipped(body)
edge = np.stack([(rim - O) @ U, (rim - O) @ W], 1)
outline = hull2(edge)
# few corners: those where the outline really turns
while len(outline) > 8:
    a, b, c = np.roll(outline, 1, 0), outline, np.roll(outline, -1, 0)
    loss = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
    outline = np.delete(outline, loss.argmin(), 0)
print("the cut:", np.round(outline, 3).tolist())
mid = outline.mean(0)

stub = Solid()
stub.forward = OUT
ring2 = lambda pts, n: [at(u, w, n) for u, w in pts]
grown = lambda g: mid + (outline - mid) * (1 + g / np.linalg.norm(outline - mid, axis=1, keepdims=True))
# the closing plate: over the cut's edge a bevelled black rim, a groove, and in it a raised red armour panel (the original's
# torso is red there, between black contours)
plate = [(0.012, -0.03, BLACK), (0.012, 0.02, BLACK), (-0.018, 0.045, BLACK), (-0.06, 0.045, BLACK), (-0.072, 0.012, BLACK), (-0.095, 0.012, RED),
         (-0.11, 0.04, RED)]
stub.loft([ring2(grown(g), n) for g, n, _ in plate], [c for *_, c in plate[:-1]])
stub.face(ring2(grown(-0.11), 0.04), RED, OUT)

# ---- the stub: the original's three-sided spike, its edges broken ----
A, B, C = np.array([-0.35, 1.145]), np.array([0.352, 1.128]), np.array([0.018, 0.26])
TIP = np.array([0.022, 1.183, 0.659])


def three(t, grow=0.0, chamfer=0.17):
    """The spike's section at t of its length, six corners: a triangle with its corners cut off."""
    tip, corners = TIP[:2], [A, B, C]
    centre = (A + B + C) / 3 * (1 - t) + tip * t
    tri = [c * (1 - t) + tip * t for c in corners]
    scale = 1 + grow / max(0.02, np.mean([np.linalg.norm(c - centre) for c in tri])) * 1.6
    tri = [centre + (c - centre) * scale for c in tri]
    out = []
    for k in range(3):
        out += [tri[k] + (tri[(k - 1) % 3] - tri[k]) * chamfer, tri[k] + (tri[(k + 1) % 3] - tri[k]) * chamfer]
    return [at(u, w, TIP[2] * t) for u, w in out]


# root collar, then bands: (t, how far out, colour of the band that follows)
steps = [(0.03, 0.035, STEEL), (0.12, 0.035, STEEL), (0.145, 0.012, BLACK), (0.30, 0.012, BLACK), (0.315, -0.012, BLACK),
         (0.345, -0.012, BLACK), (0.36, 0.014, AMBER), (0.505, 0.014, AMBER), (0.52, -0.010, BLACK), (0.55, -0.010, BLACK),
         (0.565, 0.012, AMBER), (0.70, 0.012, AMBER), (0.715, -0.008, BLACK), (0.745, -0.008, BLACK), (0.76, 0.008, STEEL),
         (0.955, 0.002, STEEL)]
rings = [three(t, g) for t, g, _ in steps]
stub.loft(rings, [c for *_, c in steps[:-1]])
point = at(*TIP)
for k in range(6):
    stub.face([rings[-1][k], rings[-1][(k + 1) % 6], point], STEEL, (rings[-1][k] + rings[-1][(k + 1) % 6]) / 2 - np.mean(rings[-1], 0) + OUT * 0.02)

# ---- the antenna: the original's tall triangle, a blade with a ridge, segmented like an insect's feeler ----
FOOT, BEND, END = np.array([1.364, 0.784]), np.array([1.292, 1.84]), np.array([1.691, 2.923])
mast = Solid()
mast.forward = np.array([0, 0, 1.0])


def blade(z, grow=0.0):
    """The section at height z: six corners, knife edges at both sides and a broad ridge between them."""
    right = FOOT[0] + (END[0] - FOOT[0]) * (z - FOOT[1]) / (END[1] - FOOT[1])
    left = (FOOT + (BEND - FOOT) * (z - FOOT[1]) / (BEND[1] - FOOT[1]) if z < BEND[1] else BEND + (END - BEND) * (z - BEND[1]) / (END[1] - BEND[1]))[0]
    half = max((right - left) / 2, 0.004 if z < END[1] else 0.0)
    c, wide = (right + left) / 2, half + grow
    thick = min(0.055, 0.016 + 0.40 * half) + grow * 0.8
    if z >= END[1]:
        wide = thick = 0.0
    return [np.array([0.004 + x * thick, c + y * wide, z]) for x, y in ((0, -1), (1, -0.35), (1, 0.35), (0, 1), (-1, 0.35), (-1, -0.35))]


top = 1.03  # about where it leaves the spike's upper face
bands, z = [], top + 0.10
heights = np.geomspace(1.0, 0.72, 9)
heights *= (2.78 - z) / heights.sum()
collar = [np.array([0.004 + r * 0.075 * math.cos(t), 1.348 + r * 0.095 * math.sin(t), h]) for r, h in ((1.15, top - 0.14), (1.15, top + 0.03), (0.85, top + 0.07), (0.62, top + 0.07))
          for t in np.arange(6) * math.pi / 3 + math.pi / 6]
mast.loft([collar[k:k + 6] for k in range(0, 24, 6)], [STEEL, STEEL, BLACK])
mast.face(collar[18:24], BLACK, np.array([0, 0, 1.0]))
rings, colours = [blade(top - 0.02, -0.004), blade(z, -0.004)], [BLACK]
for h in heights:
    groove = 0.26 * h
    rings += [blade(z + 0.008, 0.008), blade(z + h - groove - 0.008, 0.008), blade(z + h - groove, -0.005), blade(z + h, -0.005)]
    colours += [AMBER, AMBER, BLACK, BLACK]
    z += h
rings += [blade(z + 0.006, 0.005)]
colours += [STEEL]
mast.loft(rings, colours)
last = rings[-1]
for k in range(6):
    mast.face([last[k], last[(k + 1) % 6], np.array([0.004, END[0], END[1]])], STEEL, (last[k] + last[(k + 1) % 6]) / 2 - np.mean(last, 0))


def baked(solid, name, distance):
    """The solid as a part of the export, unwrapped, with its base map (colour times occlusion) written."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    corners, faces = [], []
    for f in solid.faces:
        faces.append(list(range(len(corners), len(corners) + len(f))))
        corners += [tuple(p) for p in f]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(corners, [], faces)
    tone = mesh.color_attributes.new("tone", "FLOAT_COLOR", "CORNER")
    for poly, colour in zip(mesh.polygons, solid.tone):
        for i in poly.loop_indices:
            tone.data[i].color = (*colour, 1)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    weld = obj.modifiers.new("weld", "WELD")
    weld.merge_threshold = 1e-5
    tri = obj.modifiers.new("tri", "TRIANGULATE")
    for m in ("weld", "tri"):
        bpy.ops.object.modifier_apply(modifier=m)
    mesh = obj.data
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.006)
    bpy.ops.object.mode_set(mode="OBJECT")
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    tree = material.node_tree
    mesh.materials.append(material)
    picture = tree.nodes.new("ShaderNodeTexImage")
    tree.nodes.active = picture
    read_tone = tree.nodes.new("ShaderNodeVertexColor")
    read_tone.layer_name = "tone"
    glow = tree.nodes.new("ShaderNodeEmission")
    tree.links.new(read_tone.outputs["Color"], glow.inputs["Color"])
    tree.links.new(glow.outputs[0], next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    if not scene.world:
        scene.world = bpy.data.worlds.new("w")
    scene.world.light_settings.distance = distance
    got = {}
    for kind in ("EMIT", "AO"):
        picture.image = bpy.data.images.new(kind, SIZE, SIZE, float_buffer=True)
        bpy.ops.object.bake(type=kind, margin=10)
        got[kind] = np.array(picture.image.pixels[:], np.float32).reshape(SIZE, SIZE, 4)[..., :3]
    out = bpy.data.images.new("out", SIZE, SIZE)
    result = np.clip(got["EMIT"] * (0.3 + 0.7 * got["AO"]), 0, 1)
    out.pixels[:] = np.dstack([result, np.ones((SIZE, SIZE), np.float32)]).astype(np.float32).ravel()
    out.filepath_raw = os.path.abspath(os.path.join(folder, name + "-base.png"))
    out.file_format = "PNG"
    out.save()
    uv = mesh.uv_layers[0].data
    P, N, T = [], [], []
    for poly in mesh.polygons:
        for i in poly.loop_indices:
            P += [round(x, 5) for x in mesh.vertices[mesh.loops[i].vertex_index].co]
            N += [round(x, 4) for x in poly.normal]
            T += [round(uv[i].uv[0], 6), round(1 - uv[i].uv[1], 6)]
    print(name, len(mesh.polygons), "triangles")
    return {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": P, "normals": N, "uvs": T,
            "indices": list(range(len(P) // 3)), "maps": {k: f"meshy/textures/{name}/{k}.jpg" for k in ("albedo", "orm", "normal")}}


bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs(folder, exist_ok=True)
extra = [baked(stub, "aggressor-2-assassin-stub", 0.25), baked(mast, "aggressor-2-assassin-mast", 0.12)]
for node in data["rig"]["nodes"]:
    name = node["name"]
    if name == "body":
        node["parts"] = [torso, *extra]
    elif name == "hip" or name == "gun" or (len(name) == 3 and name[0] in "lr" and name[2] in "ts"):
        node["parts"] = sibling[name]["parts"]
if kept:
    old = next(n for n in json.load(open(kept[0], encoding="utf-8"))["rig"]["nodes"] if n["name"] == "fplat")
    for node in data["rig"]["nodes"]:
        if node["name"] == "fplat":
            node.update({k: old[k] for k in ("parts", "spinners", "sprites") if k in old})
    data["spinners"] = []
json.dump(data, open(target, "w", encoding="utf-8"), separators=(",", ":"))
print("torso", len(body["positions"]) // 9, "->", len(torso["positions"]) // 9, "; the machine",
      sum(len(p["positions"]) // 9 for n in data["rig"]["nodes"] for p in n.get("parts") or []), "triangles")
