"""Cuts the background out of the original's race emblems (gnt2l1..4_b, each a symbol on a square of the race's colour)
so they can be laid on a remade hull like sprayed paint: the background is the colour around the edge, flood-filled in
from the border within <tolerance>, plus the dark frame; the rest is the symbol, its edge softened. Writes, per race,
<name>_bt.bmp (the colour, unused but named so the game treats the plate as see-through), <name>_bc.bmp (the colour
with the background bled from the symbol, so soft edges carry no halo) and <name>_ba.bmp (coverage, white = paint),
the colour/alpha pair ClassicAssets.LoadTexture blends; and a preview sheet.
    python cut_emblem.py <hd texture folder> <out folder> <preview.png> [size 512] [tolerance 0.22] [names ...]"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter

src, out, preview = sys.argv[1:4]
size = int(sys.argv[4]) if len(sys.argv) > 4 else 512
tolerance = float(sys.argv[5]) if len(sys.argv) > 5 else 0.22
names = sys.argv[6:] or [f"gnt2l{k}_b" for k in range(1, 5)]
# Background beyond the edge colour, as points (x, y in 0..1) to sample: Green's field inside its brown frame, the
# shadow Yellow's disc casts on its square.
EXTRA = {"gnt2l3_b": [(0.5, 0.2), (0.5, 0.8), (0.2, 0.5), (0.8, 0.5)], "gnt2l4_b": [(0.15, 0.9), (0.4, 0.95)]}
# Pieces of symbol smaller than this share of the picture are leftovers (a highlight of Blue's faint ring).
SPECK = 0.004
SPECKS = {"gnt2l2_b": 0.02}  # Blue: only the V is symbol; its ring's highlight is a sizeable crescent
os.makedirs(out, exist_ok=True)


def dilate(mask):
    m = mask.copy()
    m[1:] |= mask[:-1]; m[:-1] |= mask[1:]; m[:, 1:] |= mask[:, :-1]; m[:, :-1] |= mask[:, 1:]
    return m


def save_bmp(array, path):
    Image.fromarray(array.astype(np.uint8)).convert("RGB").save(path, format="BMP")


cells = []
for name in names:
    image = Image.open(os.path.join(src, name + ".png")).convert("RGB").resize((size, size), Image.LANCZOS)
    rgb = np.asarray(image).astype(np.float32) / 255
    frame = int(size * 0.05)
    band = np.zeros((size, size), bool)
    band[frame:frame * 3, frame:-frame] = band[-frame * 3:-frame, frame:-frame] = True
    band[frame:-frame, frame:frame * 3] = band[frame:-frame, -frame * 3:-frame] = True
    background = np.median(rgb[band], axis=0)
    colours = [background] + [rgb[int(y * (size - 1)), int(x * (size - 1))] for x, y in EXTRA.get(name, [])]
    distance = np.min([np.linalg.norm(rgb - c, axis=2) for c in colours], axis=0) / np.sqrt(3)
    like = distance < tolerance
    outer = np.zeros((size, size), bool)
    outer[:frame], outer[-frame:], outer[:, :frame], outer[:, -frame:] = True, True, True, True
    region = outer | (band & like)
    while True:
        grown = region | (dilate(region) & like)
        if grown.sum() == region.sum():
            break
        region = grown
    symbol = ~region
    # Connected pieces of symbol; the small ones join the background.
    label = np.full((size, size), -1, np.int32)
    pieces = []
    for y0, x0 in zip(*np.nonzero(symbol)):
        if label[y0, x0] >= 0:
            continue
        stack, n = [(y0, x0)], len(pieces)
        label[y0, x0] = n
        count = 0
        while stack:
            y, x = stack.pop(); count += 1
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < size and 0 <= xx < size and symbol[yy, xx] and label[yy, xx] < 0:
                    label[yy, xx] = n; stack.append((yy, xx))
        pieces.append(count)
    small = [n for n, c in enumerate(pieces) if c < SPECKS.get(name, SPECK) * size * size]
    symbol &= ~np.isin(label, small)
    paint = symbol.astype(np.uint8) * 255
    # Specks of background colour left inside the symbol stay; specks of symbol in the background go.
    alpha = Image.fromarray(paint).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    alpha = alpha.filter(ImageFilter.GaussianBlur(size / 512 * 1.2))
    a = np.asarray(alpha).astype(np.float32) / 255
    # Bleed the symbol's colour outward over the background so blended edges stay clean.
    colour = rgb.copy()
    known = a > 0.5
    filled = colour * known[..., None]
    for _ in range(size // 16):
        if known.all():
            break
        k = known.astype(np.float32)
        acc = np.zeros_like(colour); cnt = np.zeros(known.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc += np.roll(filled, (dy, dx), (0, 1)); cnt += np.roll(k, (dy, dx), (0, 1))
        new = (~known) & (cnt > 0)
        filled[new] = acc[new] / cnt[new][:, None]
        known = known | new
    colour = np.where(a[..., None] > 0.5, rgb, filled)
    save_bmp(rgb * 255, os.path.join(out, name + "t.bmp"))
    save_bmp(colour * 255, os.path.join(out, name + "c.bmp"))
    save_bmp(np.repeat((a * 255)[..., None], 3, 2), os.path.join(out, name + "a.bmp"))
    print(f"{name}: background {np.round(background * 255).astype(int)}, symbol covers {a.mean():.0%}, {len(pieces) - len(small)} pieces kept, {len(small)} specks dropped")
    # Preview on the race colour and on grey.
    over = []
    for bg in (background, np.array([0.5, 0.5, 0.5])):
        over.append(Image.fromarray((255 * (colour * a[..., None] + bg * (1 - a[..., None]))).astype(np.uint8)))
    cells.append((image, *over))
sheet = Image.new("RGB", (size * 3, size * len(cells)), "white")
for r, row in enumerate(cells):
    for c, im in enumerate(row):
        sheet.paste(im, (c * size, r * size))
sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(preview)
