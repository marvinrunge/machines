"""The prototypes' reference sheets, for remaking them elsewhere (docs/story/prototypen-prompts.md): each prototype's four
views (the recipes' --sheet: front, back, right, left, flat on white at one scale) in a row with their names, for an
image-to-3D tool such as Tripo, each view alone as well, and all four prototypes in one square picture (a row each) for an
image model such as Gemini.

    python tools/blender/reference_sheets.py <the recipes' --sheet folder> classic/referenzen/prototypen
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

src = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
models = [("two", "alter-grunt"), ("quad", "vieraeugiger-ketten"), ("wheels", "vieraeugiger-raeder"), ("walker", "laeufer")]
views = ["FRONT", "BACK", "RIGHT", "LEFT"]
try:
    font = ImageFont.truetype("arial.ttf", 34)
except OSError:
    font = ImageFont.load_default()


def trimmed(path):
    """The view cropped to the machine with a margin, on white."""
    image = Image.open(path).convert("RGB")
    box = ImageOps.invert(image).getbbox()
    return image, box


rows = []
for key, name in models:
    shots = [src / f"{key}_{i}.png" for i in range(4)]
    if not all(s.exists() for s in shots):
        print("missing", key)
        continue
    images = [Image.open(s).convert("RGB") for s in shots]
    # One crop for all four views, so they keep one scale and line up.
    boxes = [ImageOps.invert(i).getbbox() for i in images]
    top = min(b[1] for b in boxes) - 30
    bottom = max(b[3] for b in boxes) + 30
    width = images[0].width
    cells = [i.crop((0, max(top, 0), width, min(bottom, i.height))) for i in images]
    cell_w, cell_h = cells[0].size
    label = 50
    strip = Image.new("RGB", (cell_w * 4, cell_h + label), "white")
    draw = ImageDraw.Draw(strip)
    for k, (cell, view) in enumerate(zip(cells, views)):
        strip.paste(cell, (k * cell_w, label))
        draw.text((k * cell_w + 20, 8), view, fill=(60, 60, 60), font=font)
    strip.save(out / f"{name}_4-ansichten.png")
    # Each view alone too (Tripo's multi-view takes them one by one).
    for cell, view in zip(cells, views):
        cell.save(out / f"{name}_{view.lower()}.png")
    rows.append(strip)

# Gemini: all of them in one square picture, a row each, at one width.
width = max(r.width for r in rows)
rows = [r.resize((width, round(r.height * width / r.width))) for r in rows]
height = sum(r.height for r in rows)
grid = Image.new("RGB", (width, height), "white")
y = 0
for r in rows:
    grid.paste(r, (0, y))
    y += r.height
side = max(width, height)
square = Image.new("RGB", (side, side), "white")
square.paste(grid, ((side - width) // 2, (side - height) // 2))
square.resize((2048, 2048), Image.LANCZOS).save(out / "alle-prototypen_gemini.png")
print("done", [p.name for p in sorted(out.iterdir())])
