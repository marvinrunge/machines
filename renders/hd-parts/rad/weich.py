"""One-off: the kit's fine mesh is shaded softly (user 2026-12-22: "Shading ist an vielen Stellen noch flat ... smooth verwenden"): round
pieces (ten corners or more on a circle) get one running surface, folds in plates and bodies a wide rounding; plate rims stay crisp."""
f = "C:/Projekte/machines/renders/hd-parts/rad/baukasten.py"; t = open(f, encoding="utf8").read()
def one(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:70]); t = t.replace(a, b)
one("def solid(s, pts, faces, mat, wl=0., wh=.012, hide=(), low=True, high=True, seg=3):", "def solid(s, pts, faces, mat, wl=0., wh=.012, hide=(), low=True, high=True, seg=3, soft=None, fold=5.):")
one('''hide: faces the low mesh leaves out"""''', '''hide: faces the low mesh leaves out;
        soft(i, j): this edge of the fine mesh lies on a round and runs through; fold: how many times wh a flat fold (up to 50 degrees) is rounded"""''')
one('''            b, L = make(); w = max(wh, wl)
            if w: bmesh.ops.bevel(b, geom=list(b.edges), offset=w, segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
''', '''            b, L = make(); w = max(wh, wl); b.verts.index_update(); R = b.edges.layers.int.new("round")
            for e in b.edges:
                a_ = math.degrees(e.calc_face_angle(3.)); e[R] = 1 if soft and a_ < 37 and soft(e.verts[0].index, e.verts[1].index) else 2 if fold and 4 < a_ < 50 else 0
            if w:
                sharp = lambda: [e for e in b.edges if e[R] == 0 and math.degrees(e.calc_face_angle(3.)) > 1.5]; keep = {e for e in b.edges if e[R] == 0}
                q = [e for e in b.edges if e[R] == 2]
                if q: bmesh.ops.bevel(b, geom=q, offset=w * fold, segments=6, profile=.5, affect="EDGES", clamp_overlap=True); q = [e for e in b.edges if e[R] != 1 and len(e.link_faces) == 2 and math.degrees(e.calc_face_angle(3.)) > 30]
                else: q = [e for e in b.edges if e[R] != 1]
                bmesh.ops.bevel(b, geom=q, offset=w, segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
''')
one('''                sharp = lambda: [e for e in b.edges if e[R] == 0 and math.degrees(e.calc_face_angle(3.)) > 1.5]; keep = {e for e in b.edges if e[R] == 0}
''', "")
one('''        s.solid(pts, F, mat, hide=h, **kw)

    def plate''', '''        def circle(r):
            r = [Vector(p) for p in r]; c = sum(r, Vector()) / n; d = [(p - c).length for p in r]; return max(d) - min(d) < .04 * max(d)
        if n >= 10 and all(circle(r) for r in rings): kw.setdefault("soft", lambda i, j: i % n == j % n or i // n == j // n)
        s.solid(pts, F, mat, hide=h, **kw)

    def plate''')
open(f, "w", encoding="utf8", newline="\n").write(t)
