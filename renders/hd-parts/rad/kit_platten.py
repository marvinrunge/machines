p = "C:/Projekte/machines/renders/hd-parts/rad/baukasten.py"; s = open(p).read()
def put(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
put("    def group(s, name, mirror=False, dens=1.):\n        s.g = {", "    def group(s, name, mirror=False, dens=1., place=(0, 0, 0)):\n        \"\"\"place: where the piece stands in the machine, for the picture a texturing service gets\"\"\"\n        s.g = {\"place\": tuple(place), ")
put("    def rect(s, fr, a0,", '''    def hull(s, pts, mat, mid=None, **kw):
        """the convex body of the points; flat faces stay whole. panel() lays plates on it afterwards"""
        b = bmesh.new(); [b.verts.new(p) for p in pts]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
        bmesh.ops.dissolve_limit(b, angle_limit=math.radians(2.5), verts=b.verts, edges=b.edges); b.verts.index_update(); P = [v.co.copy() for v in b.verts]; F = [tuple(v.index for v in f.verts) for f in b.faces]; b.free()
        s.mid = sum(P, Vector()) / len(P) if mid is None else Vector(mid); s.solid(P, F, mat, **kw)

    def panel(s, pts, mat, inset=.03, h=.025, clip=(), h0=-.02, bolts=0, bolt_in=.05, out=None, **kw):
        """a plate on the face with these corners, drawn in by inset; clip: (axis vector, low, high) keeps only that part of the face; returns its frame"""
        P = [Vector(p) for p in pts]
        for ax, lo, hi in clip:
            ax = Vector(ax)
            for sg, lim in ((1, lo), (-1, -hi)):
                Q = []
                for i, p in enumerate(P):
                    q = P[(i + 1) % len(P)]; d, e = sg * ax.dot(p) - lim, sg * ax.dot(q) - lim
                    if d >= 0: Q.append(p)
                    if d * e < 0: Q.append(p.lerp(q, d / (d - e)))
                P = Q
        if len(P) < 3: return None
        n = Vector(); c = sum(P, Vector()) / len(P)
        for i, p in enumerate(P): n += (p - c).cross(P[(i + 1) % len(P)] - c)
        n.normalize(); o = Vector(out) if out else c - s.mid
        u = max((P[(i + 1) % len(P)] - P[i] for i in range(len(P))), key=lambda e: e.length).normalized(); fr = Frame(c, u, n.cross(u), o); q = [((p - c).dot(fr.u), (p - c).dot(fr.v)) for p in P]
        if sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) < 0: q.reverse()
        def shrink(q, d):      # half planes moved in, one after the other
            R = list(q)
            for i in range(len(q)):
                (x0, y0), (x1, y1) = q[i], q[(i + 1) % len(q)]; L = math.hypot(x1 - x0, y1 - y0)
                if L < 1e-6: continue
                nx, ny = -(y1 - y0) / L, (x1 - x0) / L; f = lambda t: (t[0] - x0) * nx + (t[1] - y0) * ny - d; S = []
                for j, t in enumerate(R):
                    w = R[(j + 1) % len(R)]; a, b = f(t), f(w)
                    if a >= 0: S.append(t)
                    if a * b < 0: k = a / (a - b); S.append((t[0] + (w[0] - t[0]) * k, t[1] + (w[1] - t[1]) * k))
                R = S
                if len(R) < 3: return []
            Q = []
            for t in R:
                if not Q or math.hypot(t[0] - Q[-1][0], t[1] - Q[-1][1]) > .004: Q.append(t)
            return Q
        r = shrink(q, inset)
        if len(r) < 3: print("RESULT panel vanished", mat, [tuple(round(v, 2) for v in p) for p in pts]); return None
        s.plate(fr, r, h, mat, h0=h0, **kw)
        if bolts: s.bolts(fr, shrink(q, inset + bolt_in), r=bolts, h=h + bolts * .5)
        return fr

    def rect(s, fr, a0,''')
put('sc["size"] = size\n', 'sc["size"] = size; sc["places"] = [v for g in s.groups for v in g["place"]]\n')
open(p, "w").write(s)
p = "C:/Projekte/machines/renders/hd-parts/rad/hoch.py"; s = open(p).read()
put("    hi.data.transform(Matrix(", '''    n = len(hi.data.vertices); co = np.empty(n * 3, np.float32); hi.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); g = np.rint(co[:, 0] / 60).astype(int); co[:, 0] -= g * 60; co += np.array(sc["places"], np.float32).reshape(-1, 3)[g]; hi.data.vertices.foreach_set("co", co.ravel())      # the machine put together
    hi.data.transform(Matrix(''')
open(p, "w").write(s)
p = "C:/Projekte/machines/renders/hd-parts/rad/einbau.py"; s = open(p).read()
put('            if "flip" in opt: P, K = P * F, K * F\n', '''            for q in opt:      # r / l: only that half; s<scale> or s<x>/<y>/<z>; y<shift>
                if q in "rl": P3 = P.reshape(-1, 3, 3); w = (P3[..., 1].mean(1) > 0) == (q == "r"); P, K = P3[w].reshape(-1, 3), K.reshape(-1, 3, 3)[w].reshape(-1, 3); z = {"uv": z["uv"].reshape(-1, 3, 2)[w].reshape(-1, 2)}
                elif q[0] == "s": f_ = np.array([float(v) for v in q[1:].split("/")]); P = P * f_; K = K / f_; K = K / np.linalg.norm(K, axis=1, keepdims=True)
                elif q[0] == "y": P = P + [0, float(q[1:]), 0]
            if "flip" in opt: P, K = P * F, K * F
''')
open(p, "w").write(s)
