"""Cuts the white background of a redraw's view away (flood fill from the border over near-white), leaving what is
white inside the outline (a glowing muzzle, a white core between ribs) opaque.
    blender -b --factory-startup --python-exit-code 1 -P cut_bg.py -- <out folder> <white 0..1> <view.png> ...
Writes <name>.png (RGBA, background transparent with a mid grey under it) and <name>-check.png (on magenta)."""
import bpy, os, sys
import numpy as np
args = sys.argv[sys.argv.index("--") + 1:]
out, white = os.path.abspath(args[0]), float(args[1])
os.makedirs(out, exist_ok=True)
for path in args[2:]:
    im = bpy.data.images.load(os.path.abspath(path))
    w, h = im.size
    px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
    rgb = px[..., :3]
    near = rgb.min(-1) >= white
    reach = np.zeros_like(near)
    reach[0, :], reach[-1, :], reach[:, 0], reach[:, -1] = near[0, :], near[-1, :], near[:, 0], near[:, -1]
    while True:
        grown = reach.copy()
        grown[1:, :] |= reach[:-1, :]; grown[:-1, :] |= reach[1:, :]
        grown[:, 1:] |= reach[:, :-1]; grown[:, :-1] |= reach[:, 1:]
        grown &= near
        # sweep along rows and columns so long runs fill in one pass
        for axis in (0, 1):
            for flip in (False, True):
                g = np.flip(grown, axis) if flip else grown
                n = np.flip(near, axis) if flip else near
                # a run of near-white after a reached pixel is reached: cumulative trick
                blocks = np.cumsum(~n, axis=axis)
                first = np.where(g, blocks, -1)
                best = np.maximum.accumulate(first, axis=axis)
                g2 = n & (best == blocks)
                grown = np.flip(g2, axis) if flip else g2
                grown = grown | (np.flip(g, axis) if flip else g)
        if (grown == reach).all():
            break
        reach = grown
    alpha = (~reach).astype(np.float32)
    soft = alpha.copy()  # one pixel of feather at the rim
    soft[1:-1, 1:-1] = (alpha[1:-1, 1:-1] * 4 + alpha[:-2, 1:-1] + alpha[2:, 1:-1] + alpha[1:-1, :-2] + alpha[1:-1, 2:]) / 8
    soft = np.where(alpha > 0, np.maximum(soft, 0.5), 0.0)
    res = np.empty((h, w, 4), np.float32)
    res[..., :3] = np.where(reach[..., None], 0.5, rgb)
    res[..., 3] = soft
    name = os.path.splitext(os.path.basename(path))[0]
    o = bpy.data.images.new(name, w, h, alpha=True)
    o.alpha_mode = "STRAIGHT"
    o.pixels[:] = res.reshape(-1)
    o.filepath_raw = os.path.join(out, name + ".png"); o.file_format = "PNG"; o.save()
    chk = np.empty((h, w, 4), np.float32)
    chk[..., :3] = rgb * soft[..., None] + np.array([1, 0, 1], np.float32) * (1 - soft[..., None]); chk[..., 3] = 1
    c = bpy.data.images.new(name + "-check", w, h)
    c.pixels[:] = chk.reshape(-1)
    c.filepath_raw = os.path.join(out, name + "-check.png"); c.file_format = "PNG"; c.save()
    inside_white = (near & ~reach).mean()
    print(f"{name}: {w}x{h}, background {100 * reach.mean():.1f} %, white kept inside {100 * inside_white:.2f} %, size {os.path.getsize(o.filepath_raw)}")
