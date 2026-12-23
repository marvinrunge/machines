"""blender -b -P b-flick.py : last hand touches on the B drawings of APC 2 (rear wall back from b1.png, bumper out, middle box closed and symmetrical) and APC 5 (flat rear end of the lane, unbroken yellow strips)."""
s = open("C:/Projekte/machines/renders/hd-parts/apc-gemeinsam/a-flick.py").read(); exec(s[:s.index("a, v = ")])
def fill(a, q, off, c): m = poly(q, off); a[..., :3] = a[..., :3] * (1 - m) + np.array(c, np.float32) * m
def put(a, b, q, off, s=2): m = poly(q, off, s); a[..., :3] = a[..., :3] * (1 - m) + b[..., :3] * m
a, b, o = load(W + "apc2/b2.png"), load(W + "apc2/b1.png"), load(W + "apc2/A.png"); TL, TR = (470, 540), (1490, 340)
put(a, o, [(52, 376), (110, 352), (335, 274), (630, 174), (830, 112), (880, 97), (930, 60), (930, 500), (60, 500), (48, 440)], TL)
fill(a, [(438, 218), (538, 188), (538, 216), (444, 245)], TL, (.13, .125, .125))
put(a, b, [(46, 240), (62, 182), (668, 44), (712, 78), (950, 300), (950, 720), (36, 720), (62, 625)], TR); put(a, b, [(1050, 405), (1078, 405), (1090, 455), (1050, 465)], (0, 0), 1 / 1.06)
fill(a, [(386, 531), (607, 474), (560, 594), (332, 660)], TR, (.15, .145, .145)); fill(a, [(392, 552), (586, 500), (580, 514), (386, 566)], TR, (.9, .62, .1)); fill(a, [(392, 552), (586, 500), (584, 505), (390, 557)], TR, (1, .8, .3))
k = np.arange(515, 700); a[1512:1744, k] = a[1512:1744, 1029 - k]; save(a, W + "apc2/B.png")
a = load(W + "apc5/b2.png"); O = (310, 300); rng = np.random.default_rng(5)
n = np.repeat(np.repeat(rng.random((256, 256)), 8, 0), 8, 1); n = sum(np.roll(n, (i, j), (0, 1)) for i in range(0, 8, 2) for j in range(0, 8, 2)) / 16
c = np.median(a[int(300 + 175 / 2):int(300 + 200 / 2), int(310 + 200 / 2):int(310 + 300 / 2), :3].reshape(-1, 3), 0); print("lane", c)
for q, off, s in (([(62, 90), (206, 45), (398, 214), (242, 258)], O, 2), ([(425, 1289), (541, 1289), (541, 1314), (425, 1314)], (0, 0), 1 / 1.06)):
    m = poly(q, off, s); a[..., :3] = a[..., :3] * (1 - m) + (c * (.9 + .2 * n[..., None])) * m
for q, d in (([(455, 512), (494, 508), (640, 648), (604, 655)], (75, 73)), ([(688, 450), (720, 446), (860, 575), (826, 588)], (85, 79))):  # the strips run on under the blocks
    m = poly(q, O); z = np.roll(a, (d[1], d[0]), (0, 1)); y = np.clip((z[..., 0:1] - z[..., 2:3]) * 6 - 1.5, 0, 1) * (z[..., 1:2] > .35); a[..., :3] = a[..., :3] * (1 - m * y) + z[..., :3] * m * y
save(a, W + "apc5/B.png")
