"""Reading and writing PNG with nothing but numpy, zlib and the ffmpeg that tools/film-upscale fetched (Blender's Python has no PIL)."""
import os, pathlib, struct, subprocess, zlib
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
FFMPEG = ROOT / "tools/film-upscale/bin/ffmpeg/ffmpeg.exe"


def read(path):
    """a picture as floats 0..1, height x width x 3 (or 4 where a PNG has an alpha channel)"""
    path = str(path)
    if path.lower().endswith(".bmp"):
        return read_bmp(path)
    with open(path, "rb") as f:
        head = f.read(26)
    w, h = struct.unpack(">II", head[16:24])
    n = 4 if head[25] in (4, 6) else 3
    out = subprocess.run([str(FFMPEG), "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgba" if n == 4 else "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, np.uint8).reshape(h, w, n).astype(np.float32) / 255


def read_bmp(path):
    """the original's uncompressed 8- and 24-bit pictures"""
    b = open(path, "rb").read()
    start, head, w, h = struct.unpack("<iIii", b[10:26])
    bits = struct.unpack("<H", b[28:30])[0]
    stride = (w * bits + 31) // 32 * 4
    a = np.frombuffer(b, np.uint8, stride * abs(h), start).reshape(abs(h), stride)
    if bits == 8:
        colours = np.frombuffer(b, np.uint8, min(1024, (start - 14 - head) // 4 * 4), 14 + head).reshape(-1, 4)
        a = colours[np.minimum(a[:, :w], len(colours) - 1)][..., 2::-1]
    else:
        a = a[:, :w * bits // 8].reshape(abs(h), w, bits // 8)[..., 2::-1]
    return (a[::-1] if h > 0 else a).astype(np.float32) / 255


def write(path, a):
    """a float picture 0..1 (grey, colour or colour with alpha) as PNG, every row with the filter that packs it best"""
    a = np.clip(np.asarray(a) * 255 + .5, 0, 255).astype(np.uint8)
    if a.ndim == 2:
        a = a[..., None]
    h, w, n = a.shape
    x = a.reshape(h, w * n).astype(np.int16)
    left = np.zeros_like(x); left[:, n:] = x[:, :-n]
    up = np.zeros_like(x); up[1:] = x[:-1]
    corner = np.zeros_like(x); corner[1:, n:] = x[:-1, :-n]
    p = left + up - corner
    da, db, dc = np.abs(p - left), np.abs(p - up), np.abs(p - corner)
    paeth = np.where((da <= db) & (da <= dc), left, np.where(db <= dc, up, corner))
    tries = np.stack([x, x - left, x - up, x - (left + up) // 2, x - paeth]).astype(np.uint8)
    cost = np.abs(tries.astype(np.int8).astype(np.int32)).sum(2)
    best = cost.argmin(0)
    rows = np.concatenate([best[:, None].astype(np.uint8), tries[best, np.arange(h)]], 1).tobytes()
    chunk = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    os.makedirs(os.path.dirname(os.path.abspath(str(path))), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, {1: 0, 3: 2, 4: 6}[n], 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def resize(a, w, h):
    """to another size: averaged when smaller by a whole number, else bilinear"""
    H, W = a.shape[:2]
    if W % w == 0 and H % h == 0:
        return a.reshape(h, H // h, w, W // w, -1).mean((1, 3)).reshape((h, w) + a.shape[2:])
    x = np.clip((np.arange(w) + .5) * W / w - .5, 0, W - 1); y = np.clip((np.arange(h) + .5) * H / h - .5, 0, H - 1)
    x0, y0 = x.astype(int), y.astype(int); x1, y1 = np.minimum(x0 + 1, W - 1), np.minimum(y0 + 1, H - 1)
    fx = (x - x0).reshape((1, -1) + (1,) * (a.ndim - 2)); fy = (y - y0).reshape((-1, 1) + (1,) * (a.ndim - 2))
    top = a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx
    return top * (1 - fy) + (a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx) * fy
