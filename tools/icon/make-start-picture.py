"""The start's loading picture in the remake's looks: the HD Reaper with both its auto cannons before a wall of fire, as the original's
picture had its own (gui/menu/wait.bmp), with nothing taken from that. Two pictures, the guns still and firing.

    MACHINES_LOOK=hd MACHINES_STUDIO=<folder> MACHINES_STUDIO_POSTER=start godot --path game res://scenes/Studio.tscn
    python tools/icon/make-start-picture.py <folder>

Writes game/assets/start/machine.jpg and firing.jpg (2560 x 1440; StartupFilms shows them)."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "game", "assets", "start")
FONT = os.path.join(ROOT, "game", "assets", "fonts", "saira", "Saira.ttf")
W, H = 2560, 1440
SCALE, AT = 1.42, (-560, -390)      # how large the rendered machine is, and where its picture's corner goes
FLOOR = 1090                        # below it the picture is black: the title and the bar
rng = np.random.default_rng(7)


def noise(scale, octaves=5, stretch=1.0):
    """Clouds: random grids of ever finer mesh, each half as strong, 0 to 1."""
    out, strength, total = np.zeros((H, W), np.float32), 1.0, 0.0
    for o in range(octaves):
        n = scale * 2 ** o
        grid = rng.random((max(2, int(n * H / W * stretch)) + 1, n + 1)).astype(np.float32)
        out += np.asarray(Image.fromarray(grid).resize((W, H), Image.BICUBIC)) * strength
        total += strength
        strength *= 0.52
    return out / total


def warp(img, dx, dy):
    y, x = np.mgrid[0:H, 0:W]
    return img[np.clip(y + dy, 0, H - 1).astype(int), np.clip(x + dx, 0, W - 1).astype(int)]


def ramp(v):
    stops = [0, 0.22, 0.42, 0.62, 0.8, 1.0]
    colours = np.array([(0, 0, 0), (60, 8, 2), (190, 45, 6), (250, 130, 22), (255, 205, 90), (255, 245, 200)], np.float32)
    v = np.clip(v, 0, 1)
    return np.stack([np.interp(v, stops, colours[:, c]) for c in range(3)], axis=-1)


def fire():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    bend = (noise(5, 4) - 0.5) * 420
    lift = (noise(6, 4) - 0.5) * 420
    flames = warp(noise(7, 7, 0.8), bend, lift)
    flames = np.clip((flames - 0.33) / 0.34, 0, 1)
    # Thick on the left, a blast of its own on the right, dark between and above the floor.
    wall = np.clip(1.25 - x / 1500, 0, 1) ** 0.8
    blast = np.exp(-(((x - 2060) / 300) ** 2 + ((y - 600) / 330) ** 2) * 1.1)
    heat = np.clip(wall * 0.8 + blast * 0.85, 0, 1.1)
    v = heat * (0.42 + 0.62 * flames) - (1 - flames) * 0.22
    smoke = np.clip((warp(noise(4, 6), lift, bend) - 0.42) * 3, 0, 1)
    colour = ramp(v) * (1 - 0.55 * smoke[..., None] * np.clip(1.15 - heat, 0, 1)[..., None])
    haze = np.array((26, 9, 5), np.float32) * (0.4 + smoke[..., None])
    return np.maximum(colour, haze)


def embers(draw, count, near):
    for _ in range(count):
        x, y = rng.uniform(0, W), rng.uniform(0, FLOOR)
        length, angle = rng.uniform(3, 26) * near, rng.normal(-0.5, 0.35)
        draw.line([x, y, x + np.cos(angle) * length, y + np.sin(angle) * length], fill=(255, int(rng.uniform(130, 225)), 60, int(rng.uniform(120, 255))),
                  width=max(1, int(rng.uniform(1, 4) * near)))


def flash(at, size):
    """A gun's fire: a white heart, tongues all round, a wide glow; added to the picture."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (x - at[0]) / size, (y - at[1]) / size
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    tongues = 0.55 + 0.3 * np.cos(a * 5 + rng.uniform(0, 6)) + 0.2 * np.cos(a * 11 + rng.uniform(0, 6))
    core = np.exp(-(r / (0.16 + 0.24 * tongues)) ** 2)
    glow = np.exp(-(r / 1.1) ** 2) * 0.5
    return core[..., None] * np.array((255, 236, 170), np.float32) * 1.2 + glow[..., None] * np.array((255, 130, 30), np.float32)


def title(img):
    font = ImageFont.truetype(FONT, 132)
    font.set_variation_by_axes([600, 125])
    text, apart = "MACHINES", 46
    draw = ImageDraw.Draw(img)
    widths = [draw.textlength(c, font=font) for c in text]
    x = (W - sum(widths) - apart * (len(text) - 1)) / 2
    layer = Image.new("L", (W, H))
    pen = ImageDraw.Draw(layer)
    for c, w in zip(text, widths):
        pen.text((x, 1232), c, font=font, fill=255, anchor="ls")
        x += w + apart
    img.paste((255, 96, 24), (0, 0), layer.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.55)))
    img.paste((246, 240, 228), (0, 0), layer)


def main():
    folder = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    muzzles = [tuple(float(v) * SCALE + o for v, o in zip(line.split()[1:], AT)) for line in open(os.path.join(folder, "start.txt"))]
    back = Image.fromarray(np.clip(fire(), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
    embers(ImageDraw.Draw(back, "RGBA"), 260, 0.7)
    y = np.arange(H, dtype=np.float32)[:, None, None]
    x = np.arange(W, dtype=np.float32)[None, :, None]
    fade = np.clip((FLOOR - y) / 230, 0, 1) ** 0.8 * np.clip((y + 60) / 260, 0, 1) * np.clip((W - x) / 260, 0, 1)
    for name in ("machine", "firing"):
        img = back.copy()
        machine = Image.open(os.path.join(folder, f"start-{name}.png")).convert("RGBA")
        machine = machine.resize((int(machine.width * SCALE), int(machine.height * SCALE)), Image.LANCZOS)
        layer = Image.new("RGBA", (W, H))
        layer.paste(machine, AT)
        # The fire's light eats a little into its outline.
        glow = np.asarray(back.filter(ImageFilter.GaussianBlur(26)), np.float32)
        alpha = np.asarray(layer.getchannel("A"), np.float32) / 255
        inner = np.asarray(layer.getchannel("A").filter(ImageFilter.GaussianBlur(16)), np.float32) / 255
        rim = (alpha * np.clip(1.15 - inner, 0, 1))[..., None]
        img.paste(layer, (0, 0), layer)
        pixels = np.asarray(img, np.float32) + glow * rim * 0.9
        if name == "firing":
            for at in muzzles:
                pixels += flash(at, 300)
        front = Image.new("RGB", (W, H))
        embers(ImageDraw.Draw(front, "RGBA"), 60, 1.5)
        pixels += np.asarray(front.filter(ImageFilter.GaussianBlur(1.5)), np.float32)
        pixels = np.clip(pixels, 0, 255) * fade
        done = Image.fromarray(np.clip(pixels, 0, 255).astype(np.uint8))
        title(done)
        done.save(os.path.join(OUT, f"{name}.jpg"), quality=90, optimize=True)
        print(name, done.size, muzzles)


if __name__ == "__main__":
    main()
