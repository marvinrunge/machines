"""Clay preview without baking: builds all pieces of a building (or of several), counts triangles and draws the shots of bau.json "sicht" in flat colours. Seconds instead of minutes; finds errors in modell.py.
  schwer.py <log> blender -b --factory-startup --python-exit-code 1 -P bau-teile/ton.py -- <folder>...      -> <folder>/ton/<shot>.png
After the pictures it prints the finished count and the texels a metre at 2048. Pieces without a modell.py (borrowed ones) are left out."""
import bpy, bmesh, sys, os, json, math, time, traceback, numpy as np
from mathutils import Vector, Matrix
H = "C:/Projekte/machines/renders/hd-parts/"; sys.path.insert(0, H + "bau-teile"); import bau_teile, teile_militaer as TM
KITS, TURN = {}, {}


class Ohne:
    """bpy whose ops.wm.read_factory_settings does nothing: every new Kit would empty the file and take the pieces before it along"""
    def __init__(s, q, weg=()): s.q, s.weg = q, weg
    def __getattr__(s, n): return (lambda **k: None) if n == "read_factory_settings" else Ohne(getattr(s.q, n)) if n in ("ops", "wm") else getattr(s.q, n)


def fake_main(name, folder, build, **kw):
    bau_teile.B.bpy = Ohne(bpy); k = bau_teile.Kit(name, H + folder + "/ton/"); bau_teile.B.bpy = bpy; k.mid = Vector((0, 0, 0)); k.fine = 1.; build(k); KITS[folder] = k


def fake_turned(folder, group, name, deg=0., at=(0, 0, 0), flip=False): TURN[folder + "/" + group + "@" + name] = (group, deg, at, flip)


bau_teile.main = TM.main = fake_main; TM.turned = fake_turned
for fam in sys.argv[sys.argv.index("--") + 1:]:
    t0 = time.time(); E = json.load(open(H + fam + "/bau.json", encoding="utf8")); KITS.clear(); TURN.clear(); sys.modules.pop("masse", None); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; ok = True; path0 = list(sys.path)
    for t in E["teile"]:
        f = H + fam + "/" + t + "/modell.py"
        if not os.path.exists(f): continue
        try: exec(compile(open(f, encoding="utf8").read(), f, "exec"), {"__name__": "x"})
        except Exception:
            ok = False; print("RESULT ERROR", fam, t, traceback.format_exc().strip().splitlines()[-1]); [print("RESULT    ", l.strip()) for l in traceback.format_exc().splitlines() if "File" in l][-4:]
    sys.path[:] = path0; mesh = {}; tris = {}
    for fo, k in KITS.items():
        dg = bpy.context.evaluated_depsgraph_get()
        for i, g in enumerate(k.groups):
            b = g["low"].copy()
            if g["mirror"]: bmesh.ops.bisect_plane(b, geom=list(b.verts) + list(b.edges) + list(b.faces), plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True, dist=1e-5)
            n = sum(len(f.verts) - 2 for f in b.faces) * (2 if g["mirror"] else 1); A = sum(f.calc_area() for f in b.faces); obs = [o for o in k.high if round((o.data.vertices[0].co.x) / 120) == i]; mesh[fo + "/" + g["name"]] = (obs, Vector(g["off"])); tris[fo + "/" + g["name"]] = n; print("RESULT", fo, g["name"], "triangles", n, "own faces", round(A), "m2", "mirrored" if g["mirror"] else "")
    N = json.load(open("C:/Projekte/machines/classic/remake/models/red/" + E["id"] + ".json", encoding="utf8"))["rig"]["nodes"]; tot = 0; col = bpy.data.collections.new(fam); bpy.context.scene.collection.children.link(col); low_z = 9

    def world(i):
        t = N[i]["transform"]; M = Matrix(((t[0], t[3], t[6], t[9]), (t[1], t[4], t[7], t[10]), (t[2], t[5], t[8], t[11]), (0, 0, 0, 1))); return world(N[i]["parent"]) @ M if N[i]["parent"] >= 0 else M
    for i, n in enumerate(N):
        for s in E["knoten"].get(n["name"], []):
            q, *opt = s.split(":"); key = fam + "/" + q; M = Matrix()
            if key in TURN: g, deg, at, fl = TURN[key]; key = "/".join(key.split("/")[:-1]) + "/" + g; c, si = math.cos(math.radians(deg)), math.sin(math.radians(deg)); M = Matrix.Translation(at) @ Matrix(((c, -si, 0, 0), (si, c, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Diagonal((1, -1 if fl else 1, 1, 1))
            if "flip" in opt: M = M @ Matrix.Diagonal((1, -1, 1, 1))
            if key not in mesh: continue
            obs, off = mesh[key]; tot += tris[key]; W = world(i) @ M @ Matrix.Translation(-off)
            for o in obs: c_ = bpy.data.objects.new("i", o.data); c_.matrix_world = W; col.objects.link(c_)
    print("RESULT", fam, "triangles in all", tot, "ok" if ok else "WITH ERRORS", round(time.time() - t0), "s")
    for k in KITS.values(): [setattr(o, "hide_render", True) for o in k.high]
    for n, i in bau_teile.B.IDS.items():
        m = bpy.data.materials.get("H" + n)
        if m: m.diffuse_color = {"red": (.62, .10, .07, 1), "yellow": (.85, .5, .1, 1), "stripe": (.8, .6, .05, 1), "black": (.09, .09, .095, 1), "gun": (.17, .17, .18, 1), "steel": (.45, .45, .44, 1), "hole": (.01, .01, .01, 1), "lamp": (1, .55, .2, 1), "extra": tuple(v ** 2.2 for v in next((q["toene"]["extra"][0] for q in E["teile"].values() if "extra" in q.get("toene", {})), (.4, .42, .47))) + (1,)}.get(n, (.3, .3, .3, 1))
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.show_shadows = True; sh.shadow_intensity = .35; sc.render.resolution_x, sc.render.resolution_y = 1500, 1000; sc.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); sc.world = w; w.color = (.55, .58, .62)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 500; os.makedirs(H + fam + "/ton", exist_ok=True)
    for name, (c, t, deg) in E["sicht"].items():
        cam.data.angle = math.radians(deg); cam.location = c; cam.rotation_euler = (Vector(t) - Vector(c)).to_track_quat("-Z", "Y").to_euler(); f = H + fam + "/ton/" + name + ".png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
        i = bpy.data.images.load(f, check_existing=False); x = np.empty(1500 * 1000 * 4, np.float32); i.pixels.foreach_get(x); i.pixels.foreach_set(x.reshape(1000, 1500, 4)[:, ::-1].ravel()); i.filepath_raw = f; i.file_format = "PNG"; i.save(); bpy.data.images.remove(i)
    print("RESULT drawn", fam, round(time.time() - t0), "s", flush=True); bpy.data.collections.remove(col)
    for fo, k in KITS.items():      # the real count and the real density: the kit's own way up to the packed sheet
        class Fertig(Exception): pass

        def pack(low, size, k=k): type(k).pack(k, low, size); raise Fertig
        k.pack = pack; print("RESULT ==", fo)
        try: k.run(2048)
        except Fertig: pass
        if bpy.context.object and bpy.context.object.mode != "OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name in [g["name"] for g in k.groups] or o in k.high]
