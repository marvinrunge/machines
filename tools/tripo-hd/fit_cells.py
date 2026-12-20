"""Mends single views of a redrawn sheet by hand, where a redraw is good but for a view drawn at the wrong size or a
side view that came back twice the same way round, and mending by --fix only moved the fault (the Commander's
treachery emitter and the Overseer's supercharger, 2026-12-07).
    blender -b --factory-startup -P fit_cells.py -- <sheet-mask.png> <redrawn.png> <out.png> <op> [<op> ...]
Cells: 1 top left, 2 top right, 3 bottom left, 4 bottom right. Ops, in the order given:
    fit:<cell>          the piece in that cell is scaled (evenly) and moved so that its bounding box lies on the
                        bounding box of the reference's outline in that cell
    mirror:<from>:<to>  cell <to> becomes cell <from> mirrored left to right
Write the result beside the redraws as the next gemini-<n>.png and let part_sheets.py --gemini --recheck measure it."""
import os, sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
mask_path, source, out = (os.path.abspath(p) for p in args[:3])


def load(path):
    image = bpy.data.images.load(path)
    w, h = image.size
    return np.array(image.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy()  # top row first


def box(inside):
    """(top, bottom, left, right) of what is true, bottom and right exclusive."""
    rows, cols = np.where(inside.any(axis=1))[0], np.where(inside.any(axis=0))[0]
    return rows[0], rows[-1] + 1, cols[0], cols[-1] + 1


px, mask = load(source), load(mask_path)[..., 0] > 0.5
h, w = px.shape[:2]
H, W = h // 2, w // 2


def cell(n):
    row, col = divmod(n - 1, 2)
    return slice(row * H, (row + 1) * H), slice(col * W, (col + 1) * W)


for op in args[3:]:
    name, *cells = op.split(":")
    if name == "mirror":
        px[cell(int(cells[1]))] = px[cell(int(cells[0]))][:, ::-1]
    elif name == "fit":
        n = int(cells[0])
        row, col = divmod(n - 1, 2)
        mh, mw = mask.shape[0] // 2, mask.shape[1] // 2
        t0, t1, l0, l1 = box(mask[row * mh:(row + 1) * mh, col * mw:(col + 1) * mw])
        t0, t1, l0, l1 = t0 * H / mh, t1 * H / mh, l0 * W / mw, l1 * W / mw  # in the redraw's pixels
        old = px[cell(n)].copy()
        p0, p1, q0, q1 = box(old[..., :3].min(axis=2) < 0.86)
        scale = ((t1 - t0) / (p1 - p0) + (l1 - l0) / (q1 - q0)) / 2
        # Every pixel of the new cell looks up where it came from in the old one (bilinear), white outside it.
        ys = (np.arange(H) + 0.5 - (t0 + t1) / 2) / scale + (p0 + p1) / 2 - 0.5
        xs = (np.arange(W) + 0.5 - (l0 + l1) / 2) / scale + (q0 + q1) / 2 - 0.5
        y0, x0 = np.floor(ys).astype(int), np.floor(xs).astype(int)
        fy, fx = (ys - y0)[:, None, None], (xs - x0)[None, :, None]
        padded = np.ones((H + 2, W + 2, 4), np.float32)
        padded[1:-1, 1:-1] = old
        ya, yb = np.clip(y0 + 1, 0, H + 1), np.clip(y0 + 2, 0, H + 1)
        xa, xb = np.clip(x0 + 1, 0, W + 1), np.clip(x0 + 2, 0, W + 1)
        new = ((padded[ya][:, xa] * (1 - fx) + padded[ya][:, xb] * fx) * (1 - fy)
               + (padded[yb][:, xa] * (1 - fx) + padded[yb][:, xb] * fx) * fy)
        px[cell(n)] = new
        print(f"cell {n}: scaled by {scale:.3f}")
    else:
        sys.exit("unknown op " + op)
result = bpy.data.images.new("fitted", w, h)
result.pixels[:] = px[::-1].reshape(-1)
result.filepath_raw = out; result.file_format = "PNG"; result.save()
print("written", out)
