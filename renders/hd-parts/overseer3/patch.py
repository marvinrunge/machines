p="tools/tripo-hd/thin_parts.py"; s=open(p,encoding="utf8").read()
def r(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
r('Open edges (a neck cut without a cap) keep their place."""','Open edges (a neck cut without a cap) and the line a part was mirrored at (the paint turns back there, a face across it\nwould show it as streaks) keep their place."""')
r("for o in [x for x in bpy.data","""

def folds(bm):
    \"\"\"The edges where the paint turns back on itself: the two faces lie the other way round in the UVs.\"\"\"
    uv = bm.loops.layers.uv.active

    def way(f):
        q = [l[uv].uv for l in f.loops]
        return sum(q[i].x * q[i - len(q) + 1].y - q[i - len(q) + 1].x * q[i].y for i in range(len(q))) > 0
    return [e for e in bm.edges if len(e.link_faces) == 2 and way(e.link_faces[0]) != way(e.link_faces[1])]


for o in [x for x in bpy.data""")
r("        bmesh.ops.dissolve_limit(","        for e in folds(bm):\n            e.seam = True\n        bmesh.ops.dissolve_limit(")
r('delimit={"UV"}','delimit={"UV", "SEAM"}')
r("edge = [v.index for v in bm.verts if v.is_boundary]; bm.free()","edge = list({v.index for v in bm.verts if v.is_boundary} | {v.index for e in folds(bm) for v in e.verts}); bm.free()")
open(p,"w",encoding="utf8",newline="\n").write(s)
p="renders/hd-parts/overseer3/fertig.py"; s=open(p,encoding="utf8").read()
r("face = orig[","""# The shoulders end inside the rifles, not in front of them: beyond 1.1 m the flank is drawn in, the antennas stay.
for p in at["body"]["parts"]:
    P = np.array(p["positions"]).reshape(-1, 3); far = np.clip(np.abs(P[:, 1]) - 1.1, 0, None)
    P[:, 1] -= np.sign(P[:, 1]) * far * .6 * np.clip((1.45 - P[:, 2]) / .3, 0, 1)
    p["positions"] = [round(float(v), 5) for v in P.reshape(-1)]
face = orig[""")
open(p,"w",encoding="utf8",newline="\n").write(s)
