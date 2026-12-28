"""Behemoth 5: the two guide rails, built by hand, straight, where the original has them (hip node space, metres; x forward,
y left, z up). Each rail: a square bar standing in front of the front wall, a row of steel teeth on its front, a top bar
bending back onto the roof and a foot going back under the hull. Writes schiene.npz (positions, normals, uvs per corner) and
the small texture classic/meshy/textures/constructor-5-behemoth-rails/ (dark steel atlas, worn edges, bright tooth faces).
    blender -b --factory-startup --python-exit-code 1 -P schiene.py [-- noTex]"""
import bpy, os, sys, numpy as np

R = "C:/Projekte/machines/"; W = R + "renders/hd-parts/behemoth5/bau/"; T = R + "classic/meshy/textures/constructor-5-behemoth-rails/"
X0, X1, TOOTH = 6.30, 6.80, 0.10           # bar back and front face, teeth stand this far out
Z0, Z1 = -5.02, 4.92                         # foot and top of the bar
SIDES = {"l": (1.92, 2.49), "r": (-2.27, -1.71)}  # the original's rails, y from..to
tris = []  # (3 corners, region) ; region 0 dark steel, 1 tooth steel


def box(a, b, region=0, skip=()):
    """axis box from a to b, its six faces as two triangles each (outward winding)"""
    (x0, y0, z0), (x1, y1, z1) = a, b
    c = lambda i, j, k: (x1 if i else x0, y1 if j else y0, z1 if k else z0)
    faces = {"-x": [c(0, 0, 0), c(0, 0, 1), c(0, 1, 1), c(0, 1, 0)], "+x": [c(1, 0, 0), c(1, 1, 0), c(1, 1, 1), c(1, 0, 1)],
             "-y": [c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], "+y": [c(0, 1, 0), c(0, 1, 1), c(1, 1, 1), c(1, 1, 0)],
             "-z": [c(0, 0, 0), c(0, 1, 0), c(1, 1, 0), c(1, 0, 0)], "+z": [c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)]}
    cen = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    for k, q in faces.items():
        if k in skip: continue
        tris.append(([q[0], q[1], q[2]], region, cen)); tris.append(([q[0], q[2], q[3]], region, cen))


def slab(p, q, y0, y1, th, region=0):
    """a bar of thickness th (measured downwards) from point p to q in the x-z plane"""
    p, q = np.array(p, float), np.array(q, float); d = q - p; n = np.array([-d[1], d[0]]) / np.linalg.norm(d)  # n points up
    if n[1] < 0: n = -n
    A, B, C, D = p, q, q - n * th, p - n * th  # top edge A-B, bottom D-C
    v = lambda s, y: (s[0], y, s[1])
    quads = [[v(A, y0), v(B, y0), v(B, y1), v(A, y1)][::-1], [v(D, y0), v(D, y1), v(C, y1), v(C, y0)][::-1],
             [v(A, y0), v(D, y0), v(C, y0), v(B, y0)][::-1], [v(A, y1), v(B, y1), v(C, y1), v(D, y1)][::-1],
             [v(A, y0), v(A, y1), v(D, y1), v(D, y0)][::-1], [v(B, y0), v(C, y0), v(C, y1), v(B, y1)][::-1]]
    m = (A + B + C + D) / 4; cen = (m[0], (y0 + y1) / 2, m[1])
    for qd in quads:
        tris.append(([qd[0], qd[1], qd[2]], region, cen)); tris.append(([qd[0], qd[2], qd[3]], region, cen))


for s, (y0, y1) in SIDES.items():
    box((X0, y0, Z0), (X1, y1, Z1))                                                   # the bar
    z = Z0 + 0.55
    while z + 0.32 < Z1 - 0.5:                                                         # the teeth
        box((X1 - .01, y0 + .06, z), (X1 + TOOTH, y1 - .06, z + 0.32), 1, skip=("-x",)); z += 0.62
    slab((X1, Z1), (5.0, Z1 - 0.15), y0, y1, 0.42)                                     # top: back over the front edge of the roof
    slab((5.05, Z1 - 0.15), (3.0, Z1 - 0.95), y0 + .04, y1 - .04, 0.36)               # and down the roof's slope
    box((5.1, y0 + .04, Z0), (X0 + .01, y1 - .04, Z0 + 0.45))                          # the foot, back under the hull

P = np.array([t[0] for t in tris], float); reg = np.array([t[1] for t in tris])
Cn = np.array([t[2] for t in tris], float)
N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True)
bad = ((P.mean(1) - Cn) * N).sum(1) < 0; P[bad] = P[bad][:, ::-1]; N[bad] *= -1  # every face outwards from its own block
U = np.zeros((len(P), 3, 2))
for i, (t, n) in enumerate(zip(P, N)):
    a = np.abs(n).argmax(); ax = [k for k in range(3) if k != a]
    uv = t[:, ax] * 0.22                                   # 0.22 of the atlas half per metre
    uv = uv - uv.min(0); uv = uv / max(uv.max(), 1.0)      # into one tile, a long face squeezed
    half = 0.5 * reg[i]
    U[i] = np.c_[uv[:, 0] * 0.5 + half, uv[:, 1]]
np.savez(W + "schiene.npz", p=P.reshape(-1, 3), n=np.repeat(N, 3, 0), uv=U.reshape(-1, 2), r=reg)
print("RESULT rails", len(P), "triangles")

if "noTex" not in sys.argv:
    os.makedirs(T, exist_ok=True); S = 512; rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:S, 0:S] / S

    def noise(f, seed):
        r = np.random.default_rng(seed); g = r.random((f + 1, f + 1)); gy, gx = yy * f, xx * f; i, j = gy.astype(int), gx.astype(int); fy, fx = gy - i, gx - j
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        return (g[i, j] * (1 - fx) + g[i, j + 1] * fx) * (1 - fy) + (g[i + 1, j] * (1 - fx) + g[i + 1, j + 1] * fx) * fy

    n1 = noise(6, 1) * .5 + noise(23, 2) * .3 + noise(71, 3) * .2
    dirt = np.clip((noise(9, 4) - .55) * 3, 0, 1)
    left = xx < .5
    edge = np.minimum(np.minimum(xx % .5, .5 - xx % .5) * 2, np.minimum(yy, 1 - yy)) < .025  # tile rims: worn
    dark = np.stack([.085, .082, .08]) [None, None] * (0.8 + .4 * n1[..., None])
    steel = np.stack([.42, .41, .40])[None, None] * (0.75 + .35 * n1[..., None])
    alb = np.where(left[..., None], dark, steel)
    alb = np.where(edge[..., None], np.stack([.36, .35, .34])[None, None] * (0.8 + .3 * n1[..., None]), alb)
    alb = alb * (1 - dirt[..., None] * .45) + np.stack([.17, .11, .06])[None, None] * dirt[..., None] * .45
    rough = np.where(left, .72, .5) + .12 * (n1 - .5); metal = np.where(left, .55, .85); metal = np.where(edge, .9, metal)
    h = n1 * 2.0; gx = np.roll(h, -1, 1) - np.roll(h, 1, 1); gy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
    nm = np.stack([-gx, gy, np.full_like(h, 1.0)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True); nm = nm * .5 + .5
    for name, a, data in (("albedo", alb, False), ("normal", nm, True), ("orm", np.stack([np.ones_like(rough), rough, metal], -1), True)):
        im = bpy.data.images.new(name, S, S)
        if data: im.colorspace_settings.name = "Non-Color"
        im.pixels.foreach_set(np.concatenate([np.clip(a[::-1], 0, 1), np.ones((S, S, 1))], -1).astype(np.float32).ravel())
        im.filepath_raw = T + name + ".png"; im.file_format = "PNG"; im.save()
    print("RESULT texture", T)
