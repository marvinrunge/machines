"""blender -b -P apc4-lampen.py : the three tiny flank lamps of the slanted views were garbled marks; now three clean ones. Writes apc4/A.png and B.png."""
import re
s = open("C:/Projekte/machines/renders/hd-parts/apc-gemeinsam/a-flick.py").read(); exec(s[:s.index("a, v = ")])
def fill(a, q, off, c): m = poly(q, off); a[..., :3] = a[..., :3] * (1 - m) + np.array(c, np.float32) * m
for i, o in (("a3", "A"), ("b-flick", "B")):
    a = load(W + f"apc4/{i}.png")
    for off, strip, at, d, e in (((1300, 400), [(35, 122), (60, 84), (76, 92), (48, 130)], [(46, 118), (54, 106), (62, 94)], (4.5, 2.2), (-2, 3)), ((290, 410), [(95, 138), (110, 108), (119, 113), (105, 148)], [(101, 139), (106, 128), (111, 117)], (3.2, 1.8), (-1.8, 3))):
        fill(a, strip, off, (.11, .10, .10))
        for x, y in at: fill(a, [(x - d[0] - e[0], y - d[1] - e[1]), (x + d[0] - e[0], y + d[1] - e[1]), (x + d[0] + e[0], y + d[1] + e[1]), (x - d[0] + e[0], y - d[1] + e[1])], off, (1, .78, .22))
    save(a, W + f"apc4/{o}.png")
