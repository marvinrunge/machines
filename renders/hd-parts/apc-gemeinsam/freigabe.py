"""blender -b -P freigabe.py -- 2 4 5 : original (35/25), A and B side by side, 3990 px wide."""
import bpy, sys, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/"; Q = 1330
def load(p): i = bpy.data.images.load(p); i.scale(Q, Q); a = np.array(i.pixels[:], np.float32).reshape(Q, Q, 4)[::-1]; return a[..., :3] * a[..., 3:] + 1 - a[..., 3:]
for k in sys.argv[sys.argv.index("--") + 1:]:
    T = np.concatenate([load(W + f"apc{k}/{n}.png") for n in ("o-35_25", "A", "B")], 1); T[:, [Q - 1, Q, 2 * Q - 1, 2 * Q]] = .6; T = np.concatenate([T, np.ones_like(T[..., :1])], -1)
    i = bpy.data.images.new("f", T.shape[1], Q); i.pixels.foreach_set(T[::-1].astype(np.float32).ravel()); i.filepath_raw = W + f"apc{k}/freigabe.png"; i.file_format = "PNG"; i.save(); print("apc", k, i.size[:])
