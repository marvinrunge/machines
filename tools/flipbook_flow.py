# How the picture moves from each frame of a flipbook to the next, for game/scripts/Effects.Books.cs: the shader pushes both
# frames along it while it fades from one to the other, so that a sheet of 16 or 25 pictures runs smoothly (what Unity's
# visual effects do with motion vectors). Red and green: how far, 0.5 for not at all, a frame's width times REACH at 0 and 1.
#
#   <Blender's python> tools/flipbook_flow.py            writes game/assets/particles/flipbooks/**/<name>_flow.png
#
# Pyramidal Lucas and Kanade on brightness and cover, with numpy alone; ffmpeg reads and writes the pictures.
import subprocess, sys
import numpy as np

ROOT = 'C:/Projekte/machines/'
FF = ROOT + 'tools/film-upscale/bin/ffmpeg/ffmpeg.exe'
SIDE, REACH = 128, 0.125
BOOKS = [('splash', 4, 4, False), ('unity/explosion_big', 5, 5, False), ('unity/explosion_small', 5, 5, False)]
# Not the others: there the found motion came out no better than merely fading (billow 0.022 against 0.017, fireball 0.0064
# against 0.0048, wisp 0.0043 against 0.0042) or hardly (cloud, fireball_loop, flame).


def read(path):
    size = subprocess.run([FF, '-i', path], capture_output=True, text=True).stderr
    import re
    w, h = map(int, re.search(r', (\d+)x(\d+)', size).groups())
    raw = subprocess.run([FF, '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 4).astype(np.float32) / 255


def sample(img, x, y):
    h, w = img.shape[:2]
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    if img.ndim == 3:
        u, v = u[..., None], v[..., None]
    return (img[j, i] * (1 - u) + img[j, i + 1] * u) * (1 - v) + (img[j + 1, i] * (1 - u) + img[j + 1, i + 1] * u) * v


def blur(a, r):
    k = np.exp(-0.5 * (np.arange(-2 * r, 2 * r + 1) / r) ** 2)
    k /= k.sum()
    a = np.apply_along_axis(lambda m: np.convolve(np.pad(m, 2 * r, 'edge'), k, 'valid'), 0, a)
    return np.apply_along_axis(lambda m: np.convolve(np.pad(m, 2 * r, 'edge'), k, 'valid'), 1, a)


def half(a):
    return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4


GRID = {n: np.meshgrid(np.arange(n, dtype=np.float32), np.arange(n, dtype=np.float32)) for n in (16, 32, 64, 128)}


def flow(a, b):
    """How far each place of a has gone in b, in pixels; a and b are lists of pictures."""
    layers = [(a, b)]
    while layers[-1][0][0].shape[0] > 16:
        layers.append(([half(x) for x in layers[-1][0]], [half(x) for x in layers[-1][1]]))
    f = np.zeros((16, 16, 2), np.float32)
    for pa, pb in reversed(layers):
        n = pa[0].shape[0]
        gx, gy = GRID[n]
        if f.shape[0] != n:
            f = 2 * sample(f, (gx - 0.5) / 2, (gy - 0.5) / 2)
        r = max(2, n // 24)
        for _ in range(4):
            sxx = sxy = syy = sxt = syt = 0
            for x, y in zip(pa, pb):
                y = sample(y, gx + f[..., 0], gy + f[..., 1])
                m = (x + y) / 2
                dy, dx = np.gradient(m)
                dt = y - x
                sxx, sxy, syy, sxt, syt = sxx + dx * dx, sxy + dx * dy, syy + dy * dy, sxt + dx * dt, syt + dy * dt
            sxx, sxy, syy, sxt, syt = (blur(q, r) for q in (sxx, sxy, syy, sxt, syt))
            e = 2e-4 + 0.02 * (sxx + syy)
            sxx, syy = sxx + e, syy + e
            det = sxx * syy - sxy * sxy
            step = np.stack([-(syy * sxt - sxy * syt) / det, -(sxx * syt - sxy * sxt) / det], -1)
            f = np.clip(f + np.clip(step, -2, 2), -REACH * n, REACH * n)
        f = np.stack([blur(f[..., 0], 1), blur(f[..., 1], 1)], -1)
    return f


def parts(frame):
    bright = frame[..., :3].max(-1) * frame[..., 3]
    return [bright, frame[..., 3]]


def between(a, b, f, t):
    gx, gy = GRID[SIDE]
    return sample(a, gx - f[..., 0] * t, gy - f[..., 1] * t) * (1 - t) + sample(b, gx + f[..., 0] * (1 - t), gy + f[..., 1] * (1 - t)) * t


for name, across, down, loop in BOOKS:
    if len(sys.argv) > 1 and name not in sys.argv[1:]:
        continue
    path = f'{ROOT}game/assets/particles/flipbooks/{name}.png'
    sheet = read(path)
    h, w = sheet.shape[0] / down, sheet.shape[1] / across
    gx, gy = GRID[SIDE]
    # Averaged over the pixels a point stands for.
    frames = []
    for i in range(across * down):
        x0, y0 = i % across * w, i // across * h
        n = max(1, round(w / SIDE))
        frames.append(sum(sample(sheet, x0 + (gx + (k + .5) / n) * w / SIDE - .5, y0 + (gy + (l + .5) / n) * h / SIDE - .5) for k in range(n) for l in range(n)) / n / n)
    count = len(frames)
    out = np.full((down * SIDE, across * SIDE, 3), 128, np.uint8)
    for i in range(count):
        if i == count - 1 and not loop:
            continue
        f = flow(parts(frames[i]), parts(frames[(i + 1) % count])) / SIDE
        y, x = i // across * SIDE, i % across * SIDE
        out[y:y + SIDE, x:x + SIDE, :2] = np.clip(np.round(127.5 + f / REACH * 127.5), 0, 255)
    # How good it is: every other frame left out and made from its neighbours, moved and merely faded.
    errors = []
    for i in range(1, count - 1, max(1, count // 8)):
        a, b, real = (q[..., :3] * q[..., 3:] for q in (frames[i - 1], frames[i + 1], frames[i]))
        f = flow(parts(frames[i - 1]), parts(frames[i + 1]))
        errors.append((np.abs(between(a, b, f, .5) - real).mean(), np.abs((a + b) / 2 - real).mean()))
    moved, faded = np.mean(errors, 0)
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{across * SIDE}x{down * SIDE}', '-i', '-', path[:-4] + '_flow.png'], input=out.tobytes(), check=True)
    print(f'{name}: {count} frames, error moved {moved:.4f} faded {faded:.4f}', flush=True)
