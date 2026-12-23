"""blender -b --factory-startup -P fertig.py: last local repairs, the final names and freigabe.png (original | A | B | extra piece)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/geo3")
src = open("C:/Projekte/machines/renders/hd-parts/geo3/flicken.py").read().split("# Spy 3 A")[0]; exec(src)
# Geo 3 A: the correction broke the spindle in the side view; it comes back from a-2
a, b = load("geo3/a-3.png"), load("geo3/a-2.png")
paste(a, b, [(1185, 1080), (1307, 1080), (1307, 1100), (1296, 1195), (1286, 1350), (1273, 1450), (1261, 1575), (1259, 1642), (1316, 1742), (1290, 1770), (1185, 1770)]); a[poly(a, [(1200, 1375), (1224, 1375), (1268, 1452), (1200, 1452)])] = 1; save(a, "geo3/A.png")
save(load("geo3/b-1.png"), "geo3/B.png"); save(load("geo3/t-2.png"), "geo3/triebwerk.png")
save(load("spy3/a-3.png"), "spy3/A.png"); save(load("spy3/b-3.png"), "spy3/B.png")
a, b = load("spy5/a-3.png"), load("spy5/a-1.png"); paste(a, b, rect(239, 1364, 247, 1448), [(1620, 1335), (1645, 1335), (1645, 1425), (1634, 1425)]); save(a, "spy5/A.png")
save(load("spy5/b-2.png"), "spy5/B.png")
for f in ("spy3", "spy5"): save(load("spy5/k-1.png"), f + "/kamera.png")
def small(p):
    i = bpy.data.images.load(W + p); i.scale(1000, 1000); a = np.array(i.pixels[:], np.float32).reshape(1000, 1000, 4)[::-1].copy(); a[..., :3] = a[..., :3] * a[..., 3:] + 1 - a[..., 3:]; a[..., 3] = 1; return a
for f, x in (("geo3", "triebwerk"), ("spy3", "kamera"), ("spy5", "kamera")): save(np.concatenate([small(f"{f}/{n}.png") for n in ("o-35_25", "A", "B", x)], 1), f + "/freigabe.png")
