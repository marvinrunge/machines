"""blender -P zaehl.py -- <piece>: triangles of the game's mesh by calling line, without baking"""
import sys, collections, traceback; H = "C:/Projekte/machines/renders/hd-parts/"; p = sys.argv[-1]; sys.path[:0] = [H + "hand-commander7", H + "rad"]
import baukasten as B
C = collections.Counter(); S = B.Kit.solid; f = H + f"hand-commander7/{p}/modell.py"
def solid(s, *a, **k):
    n = sum(len(q.vertices) - 2 for q in s.g["low"].polygons) if hasattr(s.g["low"], "polygons") else None
    g = s.g["low"]; g.faces.ensure_lookup_table(); n = len(g.faces); k["high"] = False; S(s, *a, **k); g.faces.ensure_lookup_table(); d = sum(len(x.verts) - 2 for x in g.faces[n:]); l = [t for t in traceback.extract_stack() if t.filename == f][-1]; C[(l.lineno, l.name)] += d
B.Kit.solid = solid
def run(s, *a, **k): print("RESULT", sum(C.values()), sorted(((l, n) for (l, _), n in C.items() if n > 15), key=lambda t: -t[1])); sys.stdout.flush(); import os; os._exit(0)
B.Kit.run = run; sys.argv = [f, "--", "512"]; exec(compile(open(f, encoding="utf8").read(), f, "exec"), {"__name__": "__main__", "__file__": f})
