"""Last touch by hand and the final pictures: blender -b -P fertig.py"""
exec(open("C:/Projekte/machines/renders/hd-parts/geo2/flicken.py").read().split("# Carrier 5")[0])
# Carrier 4: front view alike left and right, the clean bonnet into the slanted view
a = load("carrier4/a2.png"); c = round(483.3 * K); y0, y1, w = round(1200 * K), round(1760 * K), round(390 * K)
a[y0:y1, c:c + w] = a[y0:y1, c - w:c][:, ::-1]
warp(a, a.copy(), [(574, 482), (773, 423), (828, 602), (668, 653)], [(314, 1256), (652, 1256), (630, 1450), (337, 1450)]); save(a, "carrier4/A.png"); A4 = a
# Carrier 5: roof beside and round the middle plate, and the block's flank, in gunmetal
a = load("carrier5/a2.png")
for p in ([(212, 276), (278, 270), (522, 402), (482, 432)], [(488, 210), (782, 346), (742, 356), (460, 230)], [(208, 271), (484, 207), (500, 216), (278, 270)], [(480, 434), (522, 400), (742, 346), (782, 350)],
          [(1176, 277), (1242, 270), (1484, 372), (1442, 396)], [(1453, 226), (1744, 331), (1700, 340), (1422, 236)], [(1174, 274), (1450, 225), (1424, 238), (1242, 271)], [(1442, 397), (1484, 368), (1698, 324), (1744, 333)],
          [(1470, 735), (1574, 712), (1551, 785)], [(530, 762), (612, 735), (596, 802)]): grey(a, p)
save(a, "carrier5/A.png"); A5 = a
# Geo Locator 2, B: the dish red in all views, the foot plain gunmetal
a, t = load("geo2/b3.png"), load("geo2/vorlage-b3.png")
for p in ([(1150, 1055), (1488, 1055), (1488, 1190), (1425, 1398), (1335, 1400), (1300, 1430), (1150, 1310)], [(488, 1055), (645, 1055), (640, 1160), (609, 1428), (567, 1422)]):
    m = inside(p); a[m] = t[m]
for p in ([(180, 662), (420, 856), (795, 734), (775, 775), (410, 918), (195, 742)], [(1128, 655), (1392, 812), (1782, 690), (1762, 765), (1372, 892), (1145, 735)],
          [(186, 1797), (779, 1797), (775, 1892), (192, 1892)], [(1166, 1782), (1781, 1782), (1735, 1900), (1206, 1900)]):
    m = inside(p) & (a[..., :3].max(2) < .6); g = a[m][:, :3].max(1, keepdims=True); a[m, :3] = .85 * g * np.array([1, .97, .94]) + .15 * a[m, :3]
save(a, "geo2/B.png"); B2 = a; A2 = load("geo2/a1.png"); save(A2, "geo2/A.png")
# freigabe: original at an angle, A, B side by side
def cell(p, n):
    i = bpy.data.images.load(W + p); i.scale(n, n); q = np.array(i.pixels[:], np.float32).reshape(n, n, 4)[::-1]; q[..., :3] = q[..., :3] * q[..., 3:] + 1 - q[..., 3:]; q[..., 3] = 1; return q
for d, o, f in (("carrier4", "carrier4/o-35_25/resource-carrier/resource-carrier-4-context.png", ["A"]), ("carrier5", "carrier4/o-35_25/resource-carrier/resource-carrier-5-context.png", ["A"]), ("geo2", "geo2/o-35_25/geo-locator/geo-locator-2-context.png", ["A", "B"])):
    n = 1330 if len(f) == 2 else 1900; T = np.concatenate([cell(o, n)] + [cell(f"{d}/{x}.png", n) for x in f], 1); h, w = T.shape[:2]
    i = bpy.data.images.new("f", w, h); i.pixels.foreach_set(T[::-1].astype(np.float32).ravel()); i.filepath_raw = W + d + "/freigabe.png"; i.file_format = "PNG"; i.save(); print(d, w, h)
