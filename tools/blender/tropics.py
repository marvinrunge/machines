"""Builds the green planets' palms and undergrowth in Blender from code (user 2026-12-28: "ein bisschen mehr wie bei Crysis ...
Die Palmen sind jetzt irgendwie noch so platt"): palms with arching, twisted fronds whose leaflets hang from the midrib, a
rosette of fronds for the low palm, a round bush, ferns, and plants with big veined leaves. They take the places of the palms
and the green bush that tools/blender/trees.py makes and add the last two.

    blender --background --factory-startup --python tools/blender/tropics.py -- <bark> <models out> <previews out> [size share]

<bark> is a folder with albedo.jpg and normal.jpg (build-nature.sh fetches Poly Haven's palm_bark, CC0) or a palm built before,
as .glb, whose bark is taken. The leaves' pictures and their relief are painted here, pixel by pixel; nothing else is needed.
Every surface is smooth: its points are shared, its normals its own, a little turned out of the crown. The points' colour says how
much light reaches them (the depth of the crown is dark), which the scenery's shader multiplies in. Everything is seeded.
"""
import json
import math
import os
import random
import struct
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

UP = Vector((0, 0, 1))


# ---- the pictures ---------------------------------------------------------------------------------------------------------

class Picture:
    """A picture under paint: colour, cover and relief (the slope across and along, as a normal map holds them)."""

    def __init__(self, width, height, base):
        self.w, self.h = width, height
        self.rgb = np.empty((height, width, 3), np.float32)
        self.rgb[:] = base
        self.alpha = np.zeros((height, width), np.float32)
        self.slope = np.zeros((height, width, 2), np.float32)

    def blade(self, at, angle, length, width, bend, colour, tip, fold, streak, rng):
        """A leaf blade: from a point (pixels, y up) at an angle from straight up, bending sideways towards its tip (a share of its
        length), folded along its middle like a roof."""
        across = np.array([math.cos(angle), -math.sin(angle)])
        along = np.array([math.sin(angle), math.cos(angle)])
        reach = length * (1 + abs(bend)) + width
        x0, x1 = max(0, int(at[0] - reach)), min(self.w, int(at[0] + reach) + 1)
        y0, y1 = max(0, int(at[1] - reach)), min(self.h, int(at[1] + reach) + 1)
        if x0 >= x1 or y0 >= y1:
            return
        ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        dx, dy = xs - at[0], ys - at[1]
        t = (dx * along[0] + dy * along[1]) / length
        d = dx * across[0] + dy * across[1] - bend * length * np.clip(t, 0, 1) ** 2
        half = width / 2 * np.clip(np.minimum(1, t * 9 + 0.35) * (1 - np.clip(t, 0, 1) ** 2.2), 0, 1)
        inside = (t >= 0) & (t <= 1) & (np.abs(d) <= half)
        if not inside.any():
            return
        s = np.where(half > 0, d / np.maximum(half, 1e-3), 0)
        shade = 1 + streak * np.sin(s * 9 + rng.uniform(0, 6)) * 0.5 + 0.10 * (1 - np.abs(s))
        rib = np.exp(-(d / 1.1) ** 2) * 0.30
        body = np.array(colour)[None, None] * (1 - t[..., None] ** 3) + np.array(tip)[None, None] * t[..., None] ** 3
        # A blade lying over another shades it along its own edge, so they stand apart.
        paint = body * (shade * (1 - 0.32 * np.abs(s) ** 4))[..., None] + rib[..., None] * np.array([0.32, 0.36, 0.14])
        part = (slice(y0, y1), slice(x0, x1))
        self.rgb[part][inside] = paint[inside]
        self.alpha[part][inside] = 1
        lean = fold * np.sign(s) * np.minimum(1, np.abs(s) * 3)
        slope = lean[..., None] * across[None, None]
        self.slope[part][inside] = slope[inside]

    def save(self, folder, name):
        """Halved (it was painted at twice its size), the leaves' colours carried out into the clear parts; as PNG with its relief beside it."""
        def halve(a):
            return (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4
        alpha = halve(self.alpha)
        weight = np.maximum(alpha, 1e-4)[..., None]
        rgb = halve(self.rgb * self.alpha[..., None]) / weight
        slope = halve(self.slope * self.alpha[..., None]) / weight
        known = alpha > 0.02
        mean = rgb[known].mean(axis=0)
        rgb[~known] = mean
        slope[~known] = 0
        for _ in range(10):
            total, count = np.zeros_like(rgb), np.zeros_like(alpha)
            for shift, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
                near = np.roll(known, shift, axis)
                total += np.roll(rgb * known[..., None], shift, axis)
                count += near
            grow = ~known & (count > 0)
            rgb[grow] = total[grow] / count[grow][:, None]
            known |= grow
        normal = np.concatenate([-slope, np.ones_like(alpha)[..., None]], axis=2)
        normal /= np.linalg.norm(normal, axis=2, keepdims=True)
        write(os.path.join(folder, name + ".png"), np.concatenate([np.clip(rgb, 0, 1), alpha[..., None]], axis=2))
        write(os.path.join(folder, name + "_relief.png"), np.concatenate([normal * 0.5 + 0.5, np.ones_like(alpha)[..., None]], axis=2))


def write(path, pixels):
    h, w = pixels.shape[:2]
    image = bpy.data.images.new("out", w, h, alpha=True)
    image.colorspace_settings.name = "Non-Color"
    image.alpha_mode = "STRAIGHT"
    image.pixels.foreach_set(pixels.astype(np.float32).ravel())
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)


def frond_picture(rng, size, colours, tips, pairs, missing):
    """A palm's frond from above, one to a column of the picture: the bare stalk below, then the leaflets in pairs, pointing forward."""
    columns = len(colours)
    wide, high = size[0] * 2, size[1] * 2
    picture = Picture(wide * columns, high, colours[0])
    for column in range(columns):
        middle = wide * (column + 0.5)
        order = []
        for k in range(pairs):
            s = 0.13 + 0.85 * k / pairs
            for sign in (-1, 1):
                if rng.random() < missing:
                    continue
                order.append((s + rng.uniform(-0.004, 0.004), sign))
        # From the tip down, so the lower ones lie over the upper as on a real frond.
        for s, sign in reversed(order):
            swell = math.sin(math.pi * min(1, 0.16 + 0.8 * s)) ** 0.55
            reach = wide * 0.56 * swell * rng.uniform(0.88, 1.06)
            angle = sign * (math.radians(63 - 40 * s) + rng.uniform(-0.09, 0.09))
            shade = rng.uniform(0.78, 1.18)
            colour = [c * shade for c in colours[column]]
            picture.blade((middle, s * high), angle, reach, wide * 0.05 * (0.75 + 0.4 * swell), -sign * rng.uniform(0.02, 0.10),
                          colour, [c * shade for c in tips[column]], 0.75, 0.12, rng)
        # The midrib, thick at the stalk.
        for y in range(high):
            s = y / high
            half = wide * (0.018 * (1 - s) + 0.0035)
            x0, x1 = int(middle - half), int(middle + half) + 1
            across = np.linspace(-1, 1, x1 - x0)
            stalk = np.array(colours[column]) * 0.8 + np.array([0.20, 0.18, 0.06])
            picture.rgb[y, x0:x1] = stalk[None] * (1.1 - 0.4 * across[:, None] ** 2)
            picture.alpha[y, x0:x1] = 1 if s < 0.985 else 0
            picture.slope[y, x0:x1, 0] = across * 0.9
            picture.slope[y, x0:x1, 1] = 0
    return picture


def broad_picture(rng, size, colour, tip):
    """One big leaf, pointed and full, with a pale midrib and veins between which the blade bulges."""
    w, h = size[0] * 2, size[1] * 2
    picture = Picture(w, h, colour)
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    s, x = ys / h, (xs - w / 2) / (w / 2)
    t = np.clip((s - 0.06) / 0.92, 0, 1)
    half = 0.92 * np.clip(np.sin(math.pi * t ** 0.62), 0, 1) ** 0.8
    half *= 1 + 0.025 * np.sin(s * 47) + 0.02 * np.sin(s * 83 + 1)
    inside = (np.abs(x) <= half) & (s > 0.06) & (s < 0.98)
    # The veins run forward from the midrib; the blade swells between them.
    phase = (s - np.abs(x) * 0.17) * 15
    vein = np.abs(phase - np.round(phase))
    swell = np.sin(phase * 2 * math.pi)
    noise = np.random.default_rng(5).random((h // 32 + 2, w // 32 + 2)).astype(np.float32)
    iy, ix = (ys / 32).astype(int), (xs / 32).astype(int)
    fy, fx = ys / 32 - iy, xs / 32 - ix
    blot = (noise[iy, ix] * (1 - fy) * (1 - fx) + noise[iy + 1, ix] * fy * (1 - fx) + noise[iy, ix + 1] * (1 - fy) * fx + noise[iy + 1, ix + 1] * fy * fx)
    shade = 0.82 + 0.3 * blot + 0.10 * np.cos(phase * 2 * math.pi)
    edge = np.clip((np.abs(x) / np.maximum(half, 1e-3) - 0.9) * 10, 0, 1)
    rgb = np.array(colour)[None, None] * shade[..., None]
    rgb = rgb * (1 - edge[..., None] * 0.35) + np.array(tip)[None, None] * edge[..., None] * 0.35
    line = np.clip(1 - vein * 24, 0, 1) * 0.35 + np.clip(1 - np.abs(x) / (0.035 * (1.2 - s)), 0, 1)
    rgb += np.clip(line, 0, 1)[..., None] * np.array([0.17, 0.19, 0.08])
    picture.rgb[inside] = rgb[inside]
    picture.alpha[inside] = 1
    picture.slope[..., 0] = np.where(inside, np.sign(x) * 0.12 * swell + np.clip(1 - np.abs(x) / 0.06, 0, 1) * np.sign(x) * 0.5, 0)
    picture.slope[..., 1] = np.where(inside, -0.42 * swell, 0)
    stalk = (np.abs(x) < 0.03) & (s <= 0.08)
    picture.rgb[stalk] = np.array(colour) * 0.8 + np.array([0.12, 0.12, 0.05])
    picture.alpha[stalk] = 1
    return picture


# ---- materials ---------------------------------------------------------------------------------------------------------------

def bark_folder(source, folder):
    """The bark's two pictures: as they lie there, or out of a palm built before."""
    if os.path.isdir(source):
        return source
    data = open(source, "rb").read()
    length = struct.unpack("<I", data[12:16])[0]
    parts = json.loads(data[20:20 + length])
    blob = data[20 + length + 8:]
    for image in parts["images"]:
        if image["name"] in ("albedo", "normal"):
            view = parts["bufferViews"][image["bufferView"]]
            start = view.get("byteOffset", 0)
            with open(os.path.join(folder, image["name"] + ".jpg"), "wb") as file:
                file.write(blob[start:start + view["byteLength"]])
    return folder


def material(name, colour, relief, roughness, cut):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    picture = nodes.new("ShaderNodeTexImage")
    picture.image = bpy.data.images.load(colour)
    picture.image.alpha_mode = "STRAIGHT"
    links.new(picture.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nodes.new("ShaderNodeTexImage")
    bump.image = bpy.data.images.load(relief)
    bump.image.colorspace_settings.name = "Non-Color"
    turn = nodes.new("ShaderNodeNormalMap")
    links.new(bump.outputs["Color"], turn.inputs["Color"])
    links.new(turn.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = roughness
    if cut:
        above = nodes.new("ShaderNodeMath")
        above.operation = "GREATER_THAN"
        above.inputs[1].default_value = 0.5
        links.new(picture.outputs["Alpha"], above.inputs[0])
        links.new(above.outputs["Value"], bsdf.inputs["Alpha"])
        mat.use_backface_culling = False
    else:
        mat.use_backface_culling = True
    return mat


# ---- geometry ------------------------------------------------------------------------------------------------------------------

class Plant:
    """Smooth sheets and tubes in one mesh: each a grid of shared points with its own normals and light."""

    def __init__(self):
        self.points, self.normals, self.uvs, self.light, self.faces, self.mats = [], [], [], [], [], []

    def grid(self, rows, uvs, light, mat, turned=None, out=None, share=0.0):
        """Rows of points; the normals are the surface's, a share of them turned out of the crown's middle."""
        base, wide = len(self.points), len(rows[0])
        for i, row in enumerate(rows):
            for j, p in enumerate(row):
                over, under = rows[min(i + 1, len(rows) - 1)][j], rows[max(i - 1, 0)][j]
                right, left = row[min(j + 1, wide - 1)], row[max(j - 1, 0)]
                n = turned[i][j] if turned else (right - left).cross(over - under)
                n = n.normalized() if n.length > 1e-9 else UP
                if out is not None:
                    away = p - out
                    if away.length > 1e-4:
                        n = n.lerp(away.normalized(), share).normalized()
                self.points.append(p)
                self.normals.append(n)
                self.uvs.append(uvs[i][j])
                self.light.append(light[i][j])
        for i in range(len(rows) - 1):
            for j in range(wide - 1):
                a = base + i * wide + j
                self.faces.append((a, a + 1, a + 1 + wide, a + wide))
                self.mats.append(mat)

    def tube(self, path, radii, sides, scale, mat, light):
        rows, uvs, normals, lights, length, frame = [], [], [], [], 0.0, None
        for i, p in enumerate(path):
            ahead = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            frame = (frame - ahead * frame.dot(ahead)).normalized() if frame else ahead.orthogonal().normalized()
            other = ahead.cross(frame)
            length += (p - path[i - 1]).length if i else 0
            ring = [frame * math.cos(math.tau * s / sides) + other * math.sin(math.tau * s / sides) for s in range(sides + 1)]
            rows.append([p + d * radii[i] for d in ring])
            normals.append(ring)
            uvs.append([(s / sides * scale[0], length * scale[1]) for s in range(sides + 1)])
            lights.append([light[i]] * (sides + 1))
        self.grid(rows, uvs, lights, mat, turned=normals)

    def leaf(self, start, direction, length, width, steps, profile, bend, twist, roll, mat, crown, dark, u=(0.0, 1.0), share=0.3, wave=0.0, phase=0.0):
        """
        A frond or a leaf: its spine rises from a point and bends under its weight more and more, while it turns about itself; its
        cross-section is a profile of (across, up) for each column of points, which flattens towards the stalk.
        """
        spine, d = [Vector(start)], Vector(direction).normalized()
        step = length / steps
        for k in range(steps):
            d = (d + Vector((0, 0, -bend)) * step * (0.45 + 1.1 * k / steps)).normalized()
            spine.append(spine[-1] + d * step)
        flat = Vector((direction[0], direction[1], 0))
        side = (flat.normalized() if flat.length > 1e-3 else Vector((1, 0, 0))).cross(UP)
        rows, uvs, light = [], [], []
        for i, p in enumerate(spine):
            s = i / steps
            ahead = (spine[min(i + 1, steps)] - spine[max(i - 1, 0)]).normalized()
            turn = Matrix.Rotation(roll + twist * s, 3, ahead)
            x = turn @ (side - ahead * side.dot(ahead)).normalized()
            up = x.cross(ahead).normalized()
            if i == 0 and up.dot(UP) < 0 and direction[2] > -0.5:
                pass
            row, uv, lit = [], [], []
            for across, rise in profile:
                sag = rise * (0.35 + 0.85 * s) + wave * math.sin(s * 9 + phase + across * 2) * abs(across)
                q = p + x * across * width / 2 + up * sag * width / 2
                row.append(q)
                uv.append((u[0] + (u[1] - u[0]) * (across + 1) / 2, s))
                near = min(1.0, (q - crown).length / (length * 0.75))
                lit.append(dark + (1 - dark) * near ** 0.8)
            rows.append(row)
            uvs.append(uv)
            light.append(lit)
        self.grid(rows, uvs, light, mat, out=crown, share=share)

    def ball(self, at, radius, mat, light):
        rows, normals, uvs, lights = [], [], [], []
        for i in range(6):
            t = math.pi * i / 5
            ring = [Vector((math.sin(t) * math.cos(math.tau * s / 7), math.sin(t) * math.sin(math.tau * s / 7), -math.cos(t))) for s in range(8)]
            rows.append([at + Vector((d.x, d.y, d.z * 1.2)) * radius for d in ring])
            normals.append(ring)
            uvs.append([(s / 7 * 0.4, i / 5 * 0.3) for s in range(8)])
            lights.append([light] * 8)
        self.grid(rows, uvs, lights, mat, turned=normals)

    def make(self, name, materials):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([tuple(p) for p in self.points], [], self.faces)
        layer = mesh.uv_layers.new(name="UVMap")
        for loop in mesh.loops:
            layer.data[loop.index].uv = self.uvs[loop.vertex_index]
        for m in materials:
            mesh.materials.append(m)
        mesh.polygons.foreach_set("material_index", self.mats)
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        colour = mesh.color_attributes.new("Light", "FLOAT_COLOR", "POINT")
        colour.data.foreach_set("color", np.array([(l, l, l, 1) for l in self.light], np.float32).ravel())
        mesh.color_attributes.active_color = colour
        mesh.normals_split_custom_set_from_vertices([tuple(n) for n in self.normals])
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        return obj


# The leaflets rise a little from the midrib and hang down from there; a big leaf is a shallow gutter.
FROND = [(-1, -0.46), (-0.5, 0.02), (0, 0), (0.5, 0.02), (1, -0.46)]
SMALL_FROND = [(-1, -0.30), (0, 0.06), (1, -0.30)]
BROAD = [(-1, 0.16), (-0.5, 0.20), (0, 0), (0.5, 0.20), (1, 0.16)]


def halves(rng):
    return (0.0, 0.5) if rng.random() < 0.5 else (0.5, 1.0)


def crown_of(plant, rng, top, length, rings, mats):
    """Fronds round a point, ring upon ring: (how many, how steep they start, how much they bend, dry, their share of the length)."""
    heart = top + Vector((0, 0, 0.35))
    turn = rng.uniform(0, math.tau)
    for number, (count, rise, bend, dry, share) in enumerate(rings):
        for k in range(count):
            a = turn + number * 1.1 + math.tau * k / count + rng.uniform(-0.22, 0.22)
            out = Vector((math.cos(a), math.sin(a), rise + rng.uniform(-0.18, 0.18)))
            long = length * share * rng.uniform(0.88, 1.1)
            start = top + Vector((math.cos(a), math.sin(a), 0)) * 0.10 + Vector((0, 0, 0.12 * (1 - number / len(rings))))
            plant.leaf(start, out, long, long * 0.37, 8, FROND, bend * rng.uniform(0.85, 1.2), rng.uniform(-0.9, 0.9), rng.uniform(-0.25, 0.25),
                       2 if dry else 1, heart, 0.38 if not dry else 0.3, u=(0, 1) if dry else halves(rng))


def palm(seed, height, lean, mats):
    rng = random.Random(seed)
    plant = Plant()
    a = rng.uniform(0, math.tau)
    way, sway = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    path, radii, light = [], [], []
    steps = 16
    for i in range(steps + 1):
        t = i / steps
        # Leaning out from the foot and rising again, as palms grow to the light.
        path.append(way * lean * height * (1.5 * t - 0.6 * t ** 3) / 0.9 + sway * 0.03 * height * math.sin(t * math.pi * 1.4) + Vector((0, 0, height * t - 0.15)))
        radii.append(0.165 - 0.05 * t + 0.20 * (1 - t) ** 9 + 0.055 * max(0, (t - 0.9) / 0.1))
        light.append(1 - 0.55 * max(0, (t - 0.78) / 0.22))
    plant.tube(path, radii, 10, (1, 0.8), 0, light)
    top = path[-1]
    crown_of(plant, rng, top, 4.3, [(4, 2.6, 0.30, False, 0.72), (6, 1.05, 0.44, False, 0.98), (7, 0.32, 0.50, False, 1.0), (4, -0.35, 0.36, False, 0.88), (3, -1.5, 0.22, True, 0.72)], mats)
    for k in range(4):
        b = rng.uniform(0, math.tau)
        plant.ball(top + Vector((math.cos(b) * 0.24, math.sin(b) * 0.24, -0.2 - 0.1 * (k % 2))), 0.13, 0, 0.45)
    return plant


def low_palm(seed, mats):
    rng = random.Random(seed)
    plant = Plant()
    plant.tube([Vector((0, 0, -0.1)), Vector((0, 0, 0.18)), Vector((0, 0, 0.42))], [0.2, 0.19, 0.1], 8, (1, 0.8), 0, [0.7, 0.55, 0.4])
    crown_of(plant, rng, Vector((0, 0, 0.4)), 3.0, [(4, 2.4, 0.36, False, 0.8), (6, 1.0, 0.55, False, 1.0), (6, 0.42, 0.55, False, 0.95), (2, 0.05, 0.4, True, 0.7)], mats)
    return plant


def fern(seed, mats):
    rng = random.Random(seed)
    plant = Plant()
    for k in range(13):
        a = math.tau * k * 0.382 + rng.uniform(-0.2, 0.2)
        young = k % 4 == 0
        long = rng.uniform(1.0, 1.45) * (0.75 if young else 1)
        plant.leaf(Vector((math.cos(a), math.sin(a), 0)) * 0.05, (math.cos(a), math.sin(a), 2.2 if young else rng.uniform(0.7, 1.3)), long, long * 0.42, 5, SMALL_FROND,
                   rng.uniform(1.1, 1.7), rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.2), 0, Vector((0, 0, 0.15)), 0.35, u=halves(rng))
    return plant


def bush(seed, mats):
    """A round bush of many middling leaves, rising steeply in its middle and lying out at its foot."""
    rng = random.Random(seed)
    plant = Plant()
    heart = Vector((0, 0, 0.45))
    count = 46
    for k in range(count):
        t = (k + 0.5) / count
        a = math.tau * k * 0.382 + rng.uniform(-0.25, 0.25)
        steep = math.radians(82 - 74 * t ** 0.8)
        out = Vector((math.cos(a) * math.cos(steep), math.sin(a) * math.cos(steep), math.sin(steep)))
        start = heart + out * rng.uniform(0.25, 0.62) - Vector((0, 0, 0.25 * t))
        long = rng.uniform(0.55, 0.85)
        plant.leaf(start, out + Vector((0, 0, 0.25)), long, long * 0.46, 3, [(-1, 0.22), (0, 0), (1, 0.22)], rng.uniform(1.2, 2.4), rng.uniform(-0.6, 0.6),
                   rng.uniform(-0.6, 0.6), 0, heart, 0.22, share=0.35)
    return plant


def broadleaf(seed, mats):
    rng = random.Random(seed)
    plant = Plant()
    for k in range(9):
        a = math.tau * k * 0.382 + rng.uniform(-0.2, 0.2)
        rise = rng.uniform(1.6, 2.8) if k < 4 else rng.uniform(0.5, 1.2)
        out = Vector((math.cos(a), math.sin(a), rise)).normalized()
        stalk = rng.uniform(0.35, 0.75) * (1.2 if k < 4 else 0.9)
        base = Vector((math.cos(a), math.sin(a), 0)) * 0.05
        end = base + out * stalk
        plant.leaf(base, out, stalk * 1.05, 0.035, 1, [(-1, 0), (0, 0.5), (1, 0)], 0.1, 0, 0, 0, Vector((0, 0, 0.1)), 0.35, u=(0.49, 0.51), share=0)
        long = rng.uniform(0.75, 1.15)
        droop = Vector((out.x, out.y, out.z * 0.35))
        plant.leaf(end, droop, long, long * 0.62, 5, BROAD, rng.uniform(1.0, 1.9), rng.uniform(-0.4, 0.4), rng.uniform(-0.35, 0.35), 0, Vector((0, 0, 0.25)), 0.45,
                   share=0.15, wave=0.05, phase=k)
    return plant


# ---- export and preview -------------------------------------------------------------------------------------------------------

def export(obj, path):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    # A new file in the old one's place: a checkout may share the old one by a hard link.
    fresh = path[:-4] + "-new.glb"
    bpy.ops.export_scene.gltf(filepath=fresh, use_selection=True, export_format="GLB", export_image_format="AUTO", export_yup=True,
                              export_tangents=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False)
    os.replace(fresh, path)


def preview(obj, path):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.render.resolution_x = scene.render.resolution_y = 700
    scene.view_settings.view_transform = "AgX"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
        scene.world.use_nodes = True
        sky = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
        sky.inputs["Color"].default_value = (0.42, 0.5, 0.6, 1)
        sky.inputs["Strength"].default_value = 0.7
        sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
        sun.data.energy = 5
        sun.rotation_euler = (math.radians(45), math.radians(-30), math.radians(30))
        scene.collection.objects.link(sun)
    for o in scene.objects:
        if o.type == "MESH":
            o.hide_render = o is not obj
    size = max(obj.dimensions)
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    centre = Vector((0, 0, obj.dimensions.z * 0.5))
    cam.location = centre + Vector((size * 1.1, -size * 1.4, size * 0.2))
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    bark, models, previews = args[:3]
    share = float(args[3]) if len(args) > 3 else 1.0
    work = os.path.join(previews, "tropics")
    os.makedirs(work, exist_ok=True)
    os.makedirs(models, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bark = bark_folder(bark, work)
    size = lambda w, h: (int(w * share), int(h * share))
    frond_picture(random.Random(1), size(512, 2048), [(0.235, 0.325, 0.105), (0.205, 0.300, 0.115)], [(0.40, 0.43, 0.14), (0.31, 0.37, 0.13)], 62, 0.04).save(work, "frond")
    frond_picture(random.Random(2), size(512, 1024), [(0.42, 0.33, 0.20)], [(0.50, 0.41, 0.27)], 40, 0.22).save(work, "frond_dry")
    broad_picture(random.Random(3), size(512, 1024), (0.185, 0.305, 0.105), (0.42, 0.42, 0.14)).save(work, "broad")
    wood = material("Bark_palm_bark", os.path.join(bark, "albedo.jpg"), os.path.join(bark, "normal.jpg"), 0.9, False)
    green, dry, broad = [material("Leaves_" + n, os.path.join(work, n + ".png"), os.path.join(work, n + "_relief.png"), r, True)
                         for n, r in (("frond", 0.5), ("frond_dry", 0.8), ("broad", 0.42))]
    palms = [wood, green, dry]
    for name, plant, mats in (
            ("palm_a", palm(1, 8.6, 0.10, palms), palms), ("palm_b", palm(2, 10.4, 0.24, palms), palms), ("palm_c", palm(3, 6.4, 0.34, palms), palms),
            ("palm_shrub", low_palm(11, palms), palms), ("fern", fern(21, [green]), [green]), ("broadleaf", broadleaf(22, [broad]), [broad]),
            ("bush_green", bush(23, [broad]), [broad])):
        obj = plant.make(name, mats)
        export(obj, os.path.join(models, name + ".glb"))
        preview(obj, os.path.join(previews, name + ".png"))
        print(f"plant {name}: {2 * len(plant.faces)} triangles, {obj.dimensions.x:.1f} x {obj.dimensions.y:.1f} x {obj.dimensions.z:.1f} m")


main()
