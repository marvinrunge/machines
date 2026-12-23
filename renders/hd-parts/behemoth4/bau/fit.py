# read by backen.py (exec): how Meshy's hull is laid on the original, what is cut away, and the hand-built rails.
# Meshy units (x forward, y right, z up): length -0.951 .. 0.951 (rail front), half width 0.578 (the bottom plates), height -0.611 .. 0.607
# (rail spikes). The rails stand at y +-0.272, x 0.87 .. 0.95, a gap to the hull face (x 0.84) over most of their height.
K = S = None


def FIT(h):
    global K, S
    lo, hi = h.min(0), h.max(0)
    kx = (1.98 - -9.11) / (hi[0] - lo[0]); ky = HALF / np.abs(h[:, 1]).max(); kz = (8.16 - 1.05) / (hi[2] - lo[2])
    K = np.array([kx, ky, kz]); S = np.array([-9.11 - lo[0] * kx, 0, 1.05 - lo[2] * kz]); return K, S


def w(x=None, y=None, z=None):  # Meshy units to world
    v = [x, y, z]; return [None if v[i] is None else v[i] * K[i] + S[i] for i in range(3)]


def CUT(bm):
    g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, -1, 0), clear_outer=True, dist=1e-5)
    x0, = [q for q in w(x=.855) if q is not None]; xb, = [q for q in w(x=.45) if q is not None]; zt, = [q for q in w(z=.50) if q is not None]
    y0, y1 = .19 * K[1], .40 * K[1]; gone = []
    for f in bm.faces:
        c = f.calc_center_median()
        if y0 < c.y < y1 and c.x > x0: gone.append(f)   # the column only: below the bar the roof is the roof
    bmesh.ops.delete(bm, geom=gone, context="FACES"); print("RESULT rail faces cut", len(gone))


def RAILS():
    """the right rail, straight: an eight-sided column with a spike at each end, two collars and the bar back into the roof"""
    cx, cy = (.91 * K[0] + S[0]), .272 * K[1]; r = .21; z0, z1 = 1.55, 7.55; bm = bmesh.new()
    an = [i * math.pi / 4 + math.pi / 8 for i in range(8)]

    def ring(z, rad, dx=0.): return [bm.verts.new((cx + dx + rad * math.cos(a), cy + rad * math.sin(a), z)) for a in an]

    def tube(A, B):
        for i in range(8): bm.faces.new((A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i]))

    def cap(A, tip, down):
        t = bm.verts.new(tip)
        for i in range(8): bm.faces.new((A[(i + 1) % 8], A[i], t) if down else (A[i], A[(i + 1) % 8], t))
    lo, hi = ring(z0, r), ring(z1, r); tube(lo, hi); cap(lo, (cx + .22, cy, 1.05), True)
    top = ring(7.86, r * .9); tube(hi, top); cap(top, (cx + .3, cy, 8.2), False)
    for zc in (1.85, 7.1):  # collars
        a, b, c, d = ring(zc - .08, r), ring(zc - .05, r * 1.22), ring(zc + .05, r * 1.22), ring(zc + .08, r); tube(a, b); tube(b, c); tube(c, d)
    # the bar back into the roof, sloping down with Meshy's own (its top 8.18 over the column, into the roof near x -1.9)
    xs, xe, yh = cx, -1.9, .19; zf, zr = (7.58, 7.94), (7.0, 7.36)
    P = [bm.verts.new(p) for p in ((xs, cy - yh, zf[0]), (xs, cy + yh, zf[0]), (xs, cy + yh, zf[1]), (xs, cy - yh, zf[1]), (xe, cy - yh, zr[0]), (xe, cy + yh, zr[0]), (xe, cy + yh, zr[1]), (xe, cy - yh, zr[1]))]
    for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)): bm.faces.new([P[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new("rail"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("rail", me); bpy.context.scene.collection.objects.link(o)
    a = me.attributes.new("rail", "INT", "FACE"); a.data.foreach_set("value", [1] * len(me.polygons)); print("RESULT rail", len(me.polygons), "at", round(cx, 2), round(cy, 2)); return o
