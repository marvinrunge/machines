"""Comparison sheet Meshy / Tripo / Gemini's drawing of the Commander 5's pulse cannon, from Studio pictures.
    blender -b --factory-startup --python-exit-code 1 -P compare.py -- <vergleich-tripo folder> <views folder> <out.jpg>"""
import bpy, os, sys
import numpy as np
root, views, out = [os.path.abspath(a) for a in sys.argv[sys.argv.index("--") + 1:][:3]]
CW, CH, PAD, HEAD = 760, 600, 16, 70
FONT = {"F": "11111 10000 10000 11110 10000 10000 10000",
        "B": "11110 10001 10001 11110 10001 10001 11110",
        "M": "10001 11011 10101 10101 10001 10001 10001", "E": "11111 10000 10000 11110 10000 10000 11111",
        "S": "01111 10000 10000 01110 00001 00001 11110", "H": "10001 10001 10001 11111 10001 10001 10001",
        "Y": "10001 10001 01010 00100 00100 00100 00100", "T": "11111 00100 00100 00100 00100 00100 00100",
        "R": "11110 10001 10001 11110 10100 10010 10001", "I": "01110 00100 00100 00100 00100 00100 01110",
        "P": "11110 10001 10001 11110 10000 10000 10000", "O": "01110 10001 10001 10001 10001 10001 01110",
        "G": "01111 10000 10000 10111 10001 10001 01111", "N": "10001 11001 10101 10101 10011 10001 10001",
        " ": "00000 00000 00000 00000 00000 00000 00000", "7": "11111 00001 00010 00100 01000 01000 01000",
        "1": "00100 01100 00100 00100 00100 00100 01110", ".": "00000 00000 00000 00000 00000 01100 01100",
        "3": "11110 00001 00001 01110 00001 00001 11110", "8": "01110 10001 10001 01110 10001 10001 01110",
        "6": "01110 10000 10000 11110 10001 10001 01110", "0": "01110 10001 10011 10101 11001 10001 01110",
        "9": "01110 10001 10001 01111 00001 00001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
        "C": "01111 10000 10000 10000 10000 10000 01111", "K": "10001 10010 10100 11000 10100 10010 10001",
        "A": "01110 10001 10001 11111 10001 10001 10001", "U": "10001 10001 10001 10001 10001 10001 01110",
        "Z": "11111 00001 00010 00100 01000 10000 11111", "L": "10000 10000 10000 10000 10000 10000 11111",
        "W": "10001 10001 10001 10101 10101 11011 10001", "V": "10001 10001 10001 10001 01010 01010 00100",
        "2": "01110 10001 00001 00110 01000 10000 11111", "5": "11111 10000 11110 00001 00001 10001 01110",
        "4": "00010 00110 01010 10010 11111 00010 00010", ",": "00000 00000 00000 00000 01100 00100 01000"}


def text(canvas, x, y, s, k=5, ink=(0.1, 0.1, 0.1)):
    for ch in s.upper():
        rows = FONT.get(ch, FONT[" "]).split()
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "1":
                    canvas[y + r * k:y + (r + 1) * k, x + c * k:x + (c + 1) * k] = ink
        x += 6 * k


def load(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1]
    rgb = px[..., :3] * px[..., 3:] + (1 - px[..., 3:])  # on white
    bpy.data.images.remove(im)
    return rgb


def fit(rgb, box=None):
    if box:
        x0, y0, x1, y1 = box
        rgb = rgb[y0:y1, x0:x1]
    else:  # to its content
        ink = (rgb.min(-1) < 0.97)
        ys, xs = np.where(ink)
        m = 20
        rgb = rgb[max(ys.min() - m, 0):ys.max() + m, max(xs.min() - m, 0):xs.max() + m]
    h, w = rgb.shape[:2]
    s = min(CW / w, CH / h)
    nw, nh = max(1, int(w * s)), max(1, int(h * s))
    yy = np.minimum((np.arange(nh) / s).astype(int), h - 1)
    xx = np.minimum((np.arange(nw) / s).astype(int), w - 1)
    if s < 1:  # box filter by averaging the source over each target pixel, roughly
        k = int(np.ceil(1 / s))
        acc = np.zeros((nh, nw, 3), np.float32)
        for dy in range(k):
            for dx in range(k):
                acc += rgb[np.minimum(yy + dy, h - 1)][:, np.minimum(xx + dx, w - 1)]
        small = acc / (k * k)
    else:
        small = rgb[yy][:, xx]
    cell = np.ones((CH, CW, 3), np.float32)
    oy, ox = (CH - nh) // 2, (CW - nw) // 2
    cell[oy:oy + nh, ox:ox + nw] = small
    return cell


BOX = {"seite": (700, 760, 1460, 1360), "vorn": (380, 860, 1140, 1460), "gerade": (330, 800, 730, 1280)}
GEM = {"seite": "4-other.png", "gerade": "1-front.png", "vorn": None}
cols = [("OVERHAULED VORHER", "ov0"), ("RELIEF STARK", "ov1"), ("RELIEF FEIN", "ov2")]
rows = ["vorn", "seite"]
W = PAD + len(cols) * (CW + PAD)
H = HEAD + 2 * (CH + PAD)
canvas = np.ones((H, W, 3), np.float32)
canvas[:HEAD] = 0.9
for c, (title, key) in enumerate(cols):
    x = PAD + c * (CW + PAD)
    text(canvas, x + 10, 18, title)
    for r, row in enumerate(rows):
        y = HEAD + r * (CH + PAD)
        if key:
            cell = fit(load(os.path.join(root, f"{key}-{row}", "commander", "commander-5-context.png")), BOX[row])
        elif GEM[row]:
            cell = fit(load(os.path.join(views, GEM[row])))
        else:
            cell = np.full((CH, CW, 3), 0.96, np.float32)
        canvas[y:y + CH, x:x + CW] = cell
        canvas[y - 1:y, x:x + CW] = 0.75
scene = bpy.context.scene
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "JPEG"; scene.render.image_settings.quality = 90
o = bpy.data.images.new("out", W, H)
o.pixels[:] = np.concatenate([canvas[::-1], np.ones((H, W, 1), np.float32)], -1).reshape(-1)
os.makedirs(os.path.dirname(out), exist_ok=True)
o.filepath_raw = out[:-4] + ".png"; o.file_format = "PNG"; o.save()
im = bpy.data.images.load(out[:-4] + ".png"); im.save_render(out, scene=scene)
os.remove(out[:-4] + ".png")
print("written", out, W, H)
