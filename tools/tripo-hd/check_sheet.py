"""Measures a redrawn sheet against the sheet it was drawn from: does each of the four views keep its outline, and are
the colours the house style's (style/rules.txt: armour in the race's red, yellow small, no orange)? Part of
part_sheets.py's self-check, so that a bad redraw is thrown out before the user sees it.
    blender -b --factory-startup -P check_sheet.py -- <sheet.png> <redrawn.png> <out.json> [--orange <share>] [--yellow <share>]
Writes {"cells": [overlap of the outlines per view, 0..1], "overlap": the worst of them, "colours": {"red", "orange",
"yellow": shares of the piece's pixels}, "faults": [sentences for the next prompt]}. The overlap is intersection over
union of what is not background, the redraw scaled to the sheet's size."""
import json, os, sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
sheet_path, redrawn_path, out = (os.path.abspath(p) for p in args[:3])
VIEWS = ("top left", "top right", "bottom left", "bottom right")
# An outline that keeps less than this of the reference's is a fault (pistons and hoses added at a joint cost a few
# per cent; a view turned or scaled costs far more).
OVERLAP = 0.80
# Hues in degrees among the clearly coloured pixels: the race's red up to ORANGE, orange up to YELLOW, yellow up to
# GREEN. Shares of the piece above these are faults.
ORANGE, YELLOW, GREEN = 13, 42, 75
MOST_ORANGE, MOST_YELLOW = 0.05, 0.12
# A machine that keeps a second colour by its own rules (style/units/<id>.txt, "check: orange 0.4, yellow 0.3").
OWN = "--orange" in args or "--yellow" in args
if "--orange" in args:
    MOST_ORANGE = float(args[args.index("--orange") + 1])
if "--yellow" in args:
    MOST_YELLOW = float(args[args.index("--yellow") + 1])


def load(path):
    image = bpy.data.images.load(path)
    w, h = image.size
    px = np.array(image.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3]  # top row first
    return px


def piece(px):
    """What is not the white background (nor a soft shadow on it)."""
    return px.min(axis=2) < 0.86


sheet, redrawn = load(sheet_path), load(redrawn_path)
h, w = sheet.shape[:2]
if redrawn.shape[:2] != (h, w):
    ys = (np.arange(h) * redrawn.shape[0] / h).astype(int)
    xs = (np.arange(w) * redrawn.shape[1] / w).astype(int)
    redrawn = redrawn[ys][:, xs]
def outline(inside):
    """A cell's filled outline at a quarter of its size: everything the white background does not reach from the
    cell's edge. White paint on the piece (the Reaper cannon's back is mostly white) is no hole in it."""
    free = ~inside[::4, ::4]
    reached = np.zeros_like(free)
    reached[0], reached[-1], reached[:, 0], reached[:, -1] = free[0], free[-1], free[:, 0], free[:, -1]
    while True:
        grown = reached.copy()
        grown[1:] |= reached[:-1]; grown[:-1] |= reached[1:]; grown[:, 1:] |= reached[:, :-1]; grown[:, :-1] |= reached[:, 1:]
        grown &= free
        if (grown == reached).all():
            return ~reached
        reached = grown


a, b = piece(sheet), piece(redrawn)
# The sheet's own outline where sheet_glb.py wrote it (<sheet>-mask.png), else found like the redraw's.
known = os.path.splitext(sheet_path)[0] + "-mask.png"
known = load(known)[..., 0] > 0.5 if os.path.exists(known) else None
cells, faults = [], []
for k, view in enumerate(VIEWS):
    row, col = divmod(k, 2)
    part = (slice(row * h // 2, (row + 1) * h // 2), slice(col * w // 2, (col + 1) * w // 2))
    old = known[part][::4, ::4] if known is not None else outline(a[part])
    new = outline(b[part])
    union = (old | new).sum()
    overlap = float((old & new).sum() / union) if union else 1.0
    cells.append(round(overlap, 3))
    if overlap < OVERLAP:
        faults.append(f"The {view} view did not keep the outline of the reference (only {overlap:.0%} of it overlaps): "
                      "same view, same size, same place in its cell.")

rgb = redrawn[b]
top, low = rgb.max(axis=1), rgb.min(axis=1)
spread = top - low
coloured = (spread > 0.4 * np.maximum(top, 1e-6)) & (top > 0.3)
r, g, bl = rgb[:, 0], rgb[:, 1], rgb[:, 2]
hue = np.where(top == r, (g - bl) / np.maximum(spread, 1e-6) % 6,
               np.where(top == g, (bl - r) / np.maximum(spread, 1e-6) + 2, (r - g) / np.maximum(spread, 1e-6) + 4)) * 60
count = max(len(rgb), 1)
share = lambda lo, hi: float(((hue >= lo) & (hue < hi) & coloured).sum() / count)
colours = {"red": round(share(0, ORANGE) + share(345, 360), 3), "orange": round(share(ORANGE, YELLOW), 3),
           "yellow": round(share(YELLOW, GREEN), 3)}
if colours["orange"] > MOST_ORANGE:
    faults.append(f"Too much orange ({colours['orange']:.0%} of the piece, at most {MOST_ORANGE:.0%}): red stays the "
                  "main colour of the armour." if OWN else
                  f"Armour plates, rims or tips were painted orange ({colours['orange']:.0%} of the piece). All armour, "
                  "with its rims, frames and tips, is the race's red; nothing is orange.")
if colours["yellow"] > MOST_YELLOW:
    faults.append(f"Too much yellow ({colours['yellow']:.0%} of the piece, at most {MOST_YELLOW:.0%}): red stays the "
                  "main colour of the armour." if OWN else
                  f"Too much yellow ({colours['yellow']:.0%} of the piece). Yellow is only a narrow recessed light; "
                  "large yellow areas become red armour.")
if "--hues" in args:  # for setting the limits: the share of each 5 degrees of hue
    print("hues", {lo: round(share(lo, lo + 5), 3) for lo in range(0, 360, 5) if share(lo, lo + 5) > 0.005})
json.dump({"cells": cells, "overlap": min(cells), "colours": colours, "faults": faults},
          open(out, "w", encoding="utf-8"), indent=2)
print("checked", redrawn_path, "overlap", cells, "colours", colours, len(faults), "faults")
