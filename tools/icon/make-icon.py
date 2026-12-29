"""The game's icon: a machine's eye box with two angry eyes and its antennas (user 2026-12-29: "einfach so eine Augenbox mit den 2 bösen
Augen"), the HD look's, as the studio renders it.

    MACHINES_LOOK=hd MACHINES_STUDIO=<folder> MACHINES_STUDIO_POSTER=icon godot --path game res://scenes/Studio.tscn
    python tools/icon/make-icon.py <folder>

Writes game/assets/icon.png (256 px, the window's icon, application/config/icon) and game/assets/icon.ico (16 to 256
px, the Windows executable's and taskbar's icon, application/config/windows_native_icon and the export preset). The
antennas are drawn shorter than they are, so the box fills the square; below 48 px they are left off and the eyes stand larger."""
import os
import sys

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "game", "assets")
SIZES = [256, 128, 64, 48, 32, 24, 16]
S = 1024
EYE = (255, 246, 214)


def eyes(img):
    """The eyes' mask, its coarse steps smoothed, from the brightest of the picture."""
    p = np.asarray(img, np.float32)
    white = (p[..., :3].min(-1) > 205) & (p[..., 3] > 200)
    mask = Image.fromarray((white * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(9))
    return mask.point(lambda v: max(0, min(255, int((v - 104) * 5.3))))


def fit(img, room):
    box = img.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    img = img.crop(box)
    k = room / max(img.size)
    img = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
    out = Image.new("RGBA", (S, S))
    out.paste(img, ((S - img.width) // 2, (S - img.height) // 2), img)
    return out


def finish(img, larger=0):
    mask = eyes(img)
    if larger:
        mask = mask.filter(ImageFilter.MaxFilter(larger))
    alpha = img.getchannel("A")
    rgb = ImageEnhance.Contrast(ImageEnhance.Color(img.convert("RGB")).enhance(1.35)).enhance(1.1)
    glow = np.asarray(mask.filter(ImageFilter.GaussianBlur(34)), np.float32)[..., None] / 255
    p = np.clip(np.asarray(rgb, np.float32) + glow * np.array((255, 176, 70), np.float32) * 0.75, 0, 255)
    rgb = Image.fromarray(p.astype(np.uint8))
    rgb.paste(EYE, (0, 0), mask)
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    # A dark rim, so it stands on a light and on a dark taskbar.
    rim = Image.new("RGBA", (S, S), (12, 10, 12, 0))
    rim.putalpha(alpha.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(3)))
    return Image.alpha_composite(rim, out)


def main():
    render = Image.open(os.path.join(sys.argv[1], "icon-eyes.png")).convert("RGBA")
    a = np.asarray(render.getchannel("A")) > 40
    # The box's top: the first row that is filled over most of its width.
    wide = a.sum(1)
    top = int(np.argmax(wide > wide.max() * 0.4))
    first = int(np.argmax(wide > 0))
    antennas = render.crop((0, first, render.width, top))
    short = antennas.resize((render.width, round(antennas.height * 0.52)), Image.LANCZOS)
    whole = Image.new("RGBA", (render.width, short.height + render.height - top))
    whole.paste(short, (0, 0))
    whole.paste(render.crop((0, top, render.width, render.height)), (0, short.height))
    large = finish(fit(whole, 970))
    small = finish(fit(render.crop((0, top, render.width, render.height)), 1000), 25)
    images = [(large if n >= 48 else small).resize((n, n), Image.LANCZOS) for n in SIZES]
    images[0].save(os.path.join(OUT, "icon.png"))
    images[0].save(os.path.join(OUT, "icon.ico"), sizes=[(n, n) for n in SIZES], append_images=images[1:])
    print("wrote", os.path.join(OUT, "icon.png"), "and icon.ico", SIZES)


if __name__ == "__main__":
    main()
