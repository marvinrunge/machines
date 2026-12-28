"""Paints the wheel from the baked maps (karten.npz): black rubber with light dust in the grooves, dark dish, steel lip and spokes,
the yellow-orange ring and the red hub cap, chipped edges. Writes wheel-hd/{albedo,normal,orm}.jpg.   blender -b --factory-startup -P farbe.py"""
import bpy, numpy as np
R = "C:/Projekte/machines/"; T = R + "renders/hd-parts/hand-alle/stufe/wheel-hd/"; z = np.load(R + "renders/hd-parts/rad/karten.npz")
I, P, Ao, Ed, Nm = z["id"].astype(int), z["p"].astype(float), z["ao"].astype(float), z["ed"].astype(float), z["n"].astype(float); s = I.shape[0]
g = np.random.default_rng(5)


def noise(f, seed, oct=4):
    """smooth noise from the position (value noise on a lattice), no seams between islands"""
    out = 0; amp = 1; tot = 0
    for o in range(oct):
        q = P * f * 2 ** o + seed * 7.3; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); v = 0
        for c in range(8):
            d = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); k = i + d; h = np.sin(k[..., 0] * 127.1 + k[..., 1] * 311.7 + k[..., 2] * 74.7 + seed) * 43758.5453; h -= np.floor(h)
            v = v + h * np.prod(np.where(d, t, 1 - t), -1)
        out = out + v * amp; tot += amp; amp *= .55
    return out / tot


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
n1, n2, n3 = noise(4, 1), noise(16, 2), noise(60, 3)
r = np.hypot(P[..., 0], P[..., 2]); edge = ss(.03, .16, Ed) * ss(.62, .8, Ao); cav = 1 - ss(.35, .85, Ao)
base = {0: (.052, .050, .049), 1: (.060, .058, .056), 2: (.36, .35, .34), 3: (.86, .56, .06), 4: (.075, .073, .076), 5: (.58, .145, .125), 6: (.30, .29, .28)}   # sRGB-like values
col = np.zeros((s, s, 3)); rough = np.full((s, s), .8); metal = np.zeros((s, s))
for k, c in base.items(): col[I == k] = c
rough[I == 0] = .90; rough[I == 1] = .86
for k, (ro, mt) in {2: (.50, .75), 3: (.62, 0), 4: (.62, .35), 5: (.60, 0), 6: (.48, .8)}.items(): rough[I == k] = ro; metal[I == k] = mt
rub = (I <= 1); paint = (I == 3) | (I == 5) | (I == 4)
col *= (.82 + .36 * n2)[..., None]                                    # a little life in every surface
def mix(m, c, a=1.):
    m = np.clip(m * a, 0, 1)[..., None]; global col; col = col * (1 - m) + np.array(c) * m
# rubber: worn paler tops and edges, dust in the grooves and on the shoulders
mix(rub * edge, (.17, .165, .16), .7); top = (I == 1) & (r > .592); mix(top * ss(.45, .7, n2), (.125, .12, .115), .6)
mix(rub * ss(.45, .75, n1 * .5 + n2 * .3 + cav * .45), (.27, .205, .145), .72)
mix((I == 0) * ss(.545, .55, r) * ss(.3, .6, n2), (.27, .205, .145), .45)
# paint: chips along the edges down to steel, dirt in the corners
chip = paint * edge * ss(.42, .55, n3 * .5 + n2 * .5); mix(chip, (.47, .45, .43), .9); metal = np.where(chip > .5, .7, metal); rough = np.where(chip > .5, .5, rough)
mix((I == 2) * edge, (.62, .60, .58), .6); mix((~rub) * cav, (.045, .036, .03), .75); mix((~rub) * ss(.55, .78, n1 * .6 + n2 * .4), (.20, .135, .085), .5)
col[I < 0] = base[0]; col *= (.55 + .45 * ss(.1, .9, Ao))[..., None]
rough = np.clip(rough + (n2 - .5) * .14 + .15 * cav, .3, 1)


def save(q, name, colour):
    o = np.ones((s, s, 4), np.float32); o[..., :3] = np.clip(q, 0, 1); j = bpy.data.images.new(name, s, s); j.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    j.pixels.foreach_set(o.ravel()); j.filepath_raw = T + name + ".jpg"; j.file_format = "JPEG"; j.save(quality=93)
Nm[I < 0] = (.5, .5, 1); save(col, "albedo", True); save(Nm, "normal", False); save(np.stack([ss(0, 1, Ao), rough, metal], -1), "orm", False); print("RESULT painted", s)
