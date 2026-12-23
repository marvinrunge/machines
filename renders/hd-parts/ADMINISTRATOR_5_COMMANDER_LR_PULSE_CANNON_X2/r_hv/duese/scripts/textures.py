"""Crisp textures for the Commander's hover pods, drawn from the original's 64-pixel ones (no generator):
- the Commander's spiral (ksymb_b) cut out of its black square as sprayed paint, worn: classic/meshy/textures/wappen/
  ksymb_b{t,c,a}.bmp, the colour/alpha pair ClassicAssets.LoadTexture blends (like cut_emblem.py's);
- the flame paint of the pods' flaps (flap_b) on dark worn metal, in the original's UV layout, with a riveted hinge
  band, edge wear and soot towards the tips: classic/meshy/textures/administrator-5-commander-hv-flaps/
  albedo.png, orm.png, normal.png.
    blender -b --python-exit-code 1 -P textures.py -- <classic>"""
import os, sys
import bpy
import numpy as np

classic = sys.argv[sys.argv.index("--") + 1]
rng = np.random.default_rng(7)


def load(path, size):
    im = bpy.data.images.load(path)
    im.scale(size, size)  # smooth enlargement; edges are sharpened below
    px = np.array(im.pixels[:], dtype=np.float32).reshape(size, size, 4)[::-1]  # top row first
    return px


def blur(a, r):
    """Box blur three times (about a Gaussian of sigma r), wrapping."""
    if r < 1:
        return a
    out = a.astype(np.float32)
    for axis in (0, 1):
        for _ in range(3):
            c = np.cumsum(np.concatenate([out.take(range(-r, 0), axis), out, out.take(range(0, r + 1), axis)], axis), axis)
            n = out.shape[axis]
            hi = c.take(range(2 * r + 1, 2 * r + 1 + n), axis)
            lo = c.take(range(0, n), axis)
            out = (hi - lo) / (2 * r + 1)
    return out


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def noise(size, scales):
    n = np.zeros((size, size), np.float32)
    for r, w in scales:
        b = blur(rng.random((size, size), dtype=np.float32), r)
        b = (b - b.mean()) / (b.std() + 1e-6)
        n += w * b
    return n


def save(arr, path, fmt="PNG"):
    h, w = arr.shape[:2]
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :arr.shape[2] if arr.ndim == 3 else 1] = arr if arr.ndim == 3 else arr[..., None]
    if arr.ndim == 2:
        rgba[..., 1] = rgba[..., 2] = arr
    im = bpy.data.images.new(os.path.basename(path), w, h, alpha=False)
    im.pixels = np.ascontiguousarray(rgba[::-1]).ravel()
    im.filepath_raw = path
    im.file_format = fmt
    im.save()
    print("wrote", path)


# ---------- the spiral ----------
S = 512
src = load(os.path.join(classic, "hd/models/texture4/ksymb_b.png"), S)
lum = src[..., :3].max(2)
mask = smooth(0.40, 0.52, blur(lum, 4))                   # the symbol, its edge crisp and smooth
core = smooth(0.55, 0.75, blur(src[..., 1] / np.maximum(src[..., 0], 1e-3), 6) * mask)  # yellow inside, orange rim
yellow, orange = np.array([0.98, 0.76, 0.12]), np.array([0.93, 0.38, 0.05])
colour = orange[None, None] * (1 - core[..., None]) + yellow[None, None] * core[..., None]
n = noise(S, [(2, 0.5), (8, 1.0)])
chips = smooth(1.25, 1.55, n)                              # flaked-off paint
speck = smooth(2.2, 2.6, noise(S, [(1, 1.0)]))
shade = 1 + 0.06 * noise(S, [(12, 1.0)])
alpha = np.clip(mask * (1 - chips) * (1 - speck) * 0.96, 0, 1)
colour = np.clip(colour * shade[..., None], 0, 1)
# bleed the colour out past the symbol so soft edges carry no black halo
grow = blur(colour * mask[..., None], 10) / np.maximum(blur(mask, 10)[..., None], 1e-3)
colour = colour * mask[..., None] + np.clip(grow, 0, 1) * (1 - mask[..., None])
wappen = os.path.join(classic, "meshy/textures/wappen")
os.makedirs(wappen, exist_ok=True)
save(colour, os.path.join(wappen, "ksymb_bc.bmp"), "BMP")
save(colour, os.path.join(wappen, "ksymb_bt.bmp"), "BMP")
save(alpha, os.path.join(wappen, "ksymb_ba.bmp"), "BMP")
red = np.array([0.62, 0.1, 0.07])[None, None]
save(colour * alpha[..., None] + red * (1 - alpha[..., None]), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wappen-vorschau.png"))

# ---------- the flaps ----------
F = 1024
v, u = np.mgrid[0:F, 0:F].astype(np.float32) / F             # v down (row), u across
# the flap's outline in the original's layout: top edge v 0.02 from u 0 to 1, tip v 0.98 from u 0.26 to 0.74
t = np.clip((v - 0.02) / 0.96, 0, 1)
left, right = 0.26 * t, 1.0 - 0.26 * t
edge = np.minimum.reduce([u - left, right - u, v - 0.02, 0.98 - v])
metal_n = noise(F, [(3, 0.4), (16, 1.0), (60, 0.6)])
black = np.array([0.045, 0.045, 0.05])[None, None] * (1 + 0.15 * metal_n[..., None])
yellow = np.array([0.93, 0.72, 0.08])[None, None] * (1 + 0.05 * metal_n[..., None])
# warning stripes, 45 degrees, each about 8 cm across (5 cm at first; user 2026-12-08: a little wider)
phase = (u + v) / 0.22
stripe = smooth(0.47, 0.53, np.abs((phase % 1.0) - 0.5) * 2)   # 1 on yellow, crisp anti-aliased edge
band = smooth(0.082, 0.076, v)                                # the hinge band at the top
inner_line = smooth(0.006, 0.0, np.abs(edge - 0.03)) * (1 - band)   # a thin groove inset along the outline
paint = stripe * (1 - band)
chips = smooth(1.8, 2.05, noise(F, [(2, 0.5), (7, 1.0)]))
worn = smooth(0.03, 0.0, edge) * smooth(-0.2, 0.8, noise(F, [(3, 1.0), (10, 0.7)]))
bare = np.clip(np.maximum(chips, worn), 0, 1)
steel = np.array([0.40, 0.40, 0.42])[None, None] * (1 + 0.1 * metal_n[..., None])
col = black * (1 - paint[..., None]) + yellow * paint[..., None]
col = col * (1 - bare[..., None]) + steel * bare[..., None]
bandcol = np.array([0.17, 0.17, 0.18])[None, None] * (1 + 0.15 * metal_n[..., None])
col = col * (1 - band[..., None]) + bandcol * band[..., None]
rivet = np.zeros((F, F), np.float32)
for k in range(9):
    d = np.hypot(u - (0.08 + k * 0.105), v - 0.042) * F
    rivet = np.maximum(rivet, smooth(10, 6, d))
col = col * (1 - rivet[..., None]) + np.array([0.36, 0.36, 0.38])[None, None] * rivet[..., None]
col = col * (1 - 0.6 * inner_line[..., None])
soot = smooth(0.55, 1.0, v) * (0.6 + 0.4 * smooth(-1, 1, noise(F, [(24, 1.0)])))
col = col * (1 - 0.45 * soot[..., None])
grime = 1 - 0.10 * smooth(0.5, 2.0, noise(F, [(6, 1.0), (30, 1.0)]))
col = np.clip(col * grime[..., None], 0, 1)
paint_amt = paint * (1 - bare)
out = os.path.join(classic, "meshy/textures/administrator-5-commander-hv-flaps")
os.makedirs(out, exist_ok=True)
save(col, os.path.join(out, "albedo.png"))
rough = 0.55 + 0.03 * metal_n
rough = rough * (1 - paint_amt) + 0.62 * paint_amt
rough = rough * (1 - bare) + 0.38 * bare
metal = 0.85 * bare + 0.6 * band + 0.08 * (1 - bare) * (1 - band)
orm = np.stack([np.ones_like(rough), np.clip(rough, 0, 1), np.clip(metal, 0, 1)], 2)
save(orm, os.path.join(out, "orm.png"))
height = 0.6 * band + 1.2 * rivet + 0.1 * paint_amt - 0.4 * inner_line - 0.25 * smooth(0.012, 0.0, np.abs(v - 0.079))
height = blur(height, 1)
gy, gx = np.gradient(height)
s = 6.0
nx, ny = -gx * s, gy * s          # v runs down the picture: a slope down the picture is -y in tangent space
nz = np.ones_like(nx)
ln = np.sqrt(nx * nx + ny * ny + nz * nz)
normal = np.stack([nx / ln * 0.5 + 0.5, ny / ln * 0.5 + 0.5, nz / ln * 0.5 + 0.5], 2)
save(normal, os.path.join(out, "normal.png"))

# ---------- the emblem plaque: the spiral painted on a bolted plate of dark metal ----------
E = 1024
v, u = np.mgrid[0:E, 0:E].astype(np.float32) / E


def sample(a, uu, vv):
    """Bilinear lookup of a square map at (u, v) in 0..1, v down; outside is 0."""
    n = a.shape[0]
    x, y = uu * n - 0.5, vv * n - 0.5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    out = np.zeros(uu.shape + a.shape[2:], np.float32)
    for dy, wy in ((0, 1 - fy), (1, fy)):
        for dx, wx in ((0, 1 - fx), (1, fx)):
            xi, yi = np.clip(x0 + dx, 0, n - 1), np.clip(y0 + dy, 0, n - 1)
            ok = (x0 + dx >= 0) & (x0 + dx < n) & (y0 + dy >= 0) & (y0 + dy < n)
            w = (wx * wy * ok)
            out += a[yi, xi] * (w[..., None] if a.ndim == 3 else w)
    return out


SCALE = 0.80  # the spiral fills the middle, clear of the bolts
su, sv = (u - 0.5) / SCALE + 0.5, (v - 0.5) / SCALE + 0.5
smask = smooth(0.3, 0.7, sample(mask, su, sv))
scol = sample(colour, su, sv)
metal_e = noise(E, [(3, 0.4), (16, 1.0), (60, 0.6)])
plate_col = np.array([0.10, 0.10, 0.11])[None, None] * (1 + 0.15 * metal_e[..., None])
edge = np.minimum.reduce([u, 1 - u, v, 1 - v])
rim = smooth(0.035, 0.028, edge)
wear = smooth(0.02, 0.0, edge) * smooth(-0.3, 0.7, noise(E, [(3, 1.0), (10, 0.7)]))
pchips = smooth(1.7, 1.95, noise(E, [(2, 0.5), (7, 1.0)]))
paint_e = smask * (1 - pchips) * (1 - rim)
steel = np.array([0.42, 0.42, 0.44])[None, None] * (1 + 0.1 * metal_e[..., None])
col = plate_col * (1 - paint_e[..., None]) + scol * paint_e[..., None]
col = col * (1 - rim[..., None] * 0.35)
col = col * (1 - wear[..., None]) + steel * wear[..., None]
bolts = np.zeros((E, E), np.float32)
for bu in (0.075, 0.925):
    for bv in (0.075, 0.925):
        d = np.hypot(u - bu, v - bv) * E
        bolts = np.maximum(bolts, smooth(22, 17, d))
col = col * (1 - bolts[..., None]) + np.array([0.30, 0.30, 0.32])[None, None] * bolts[..., None]
col = np.clip(col * (1 - 0.08 * smooth(0.5, 2.0, noise(E, [(6, 1.0), (30, 1.0)])))[..., None], 0, 1)
out = os.path.join(classic, "meshy/textures/administrator-5-commander-hv-emblem")
os.makedirs(out, exist_ok=True)
save(col, os.path.join(out, "albedo.png"))
rough = 0.5 * (1 - paint_e) + 0.62 * paint_e
rough = rough * (1 - wear) + 0.35 * wear
metal = 0.8 * (1 - paint_e) + 0.08 * paint_e
save(np.stack([np.ones_like(rough), rough, metal], 2), os.path.join(out, "orm.png"))
height = blur(1.4 * bolts + 0.12 * paint_e - 0.3 * smooth(0.006, 0.0, np.abs(edge - 0.035)), 1)
gy, gx = np.gradient(height)
nx, ny, nz = -gx * 6.0, gy * 6.0, np.ones_like(height)
ln = np.sqrt(nx * nx + ny * ny + nz * nz)
save(np.stack([nx / ln * 0.5 + 0.5, ny / ln * 0.5 + 0.5, nz / ln * 0.5 + 0.5], 2), os.path.join(out, "normal.png"))
