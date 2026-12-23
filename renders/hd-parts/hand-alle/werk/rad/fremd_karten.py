"""Maps for lack.py out of a machine that Meshy or Tripo made and painted: its mesh, its normal map and its old picture stand in for our own fine mesh.
  blender -b --factory-startup -P fremd_karten.py -- <model.json> <reach of edge> <reach of near shade> <reach of wide shade> <folder>:<texture>=<node,node>[:hole][:rot][:steel]...
  -> <folder>/bau/karten.npz, karten2.npz, weit.npy, flaechen.png (old picture, the faces read from it, edges and shades)
Which coat a texel has is read from the old picture: clear red, yellow and dark texels are sure, worn and blurred ones take the nearest sure
neighbour on the same island, then small spots go. Yellow that stayed yellow in the old blue picture is a warning stripe, what the old
glow map lights and every other clear colour is fixed (class glass, its colour from the old picture).
  ... fremd_karten.py -- auto <texture>...: finds the machines, parts and sizes itself, paints at once (lack.py) -> auto/<texture>/bau, <texture>-lack hole: large near-black areas are openings (eye box). rot: everything else is main colour."""
import bpy, sys, os, json, time, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"; T = "C:/Projekte/machines/renders/hd-parts/hand-alle/stufe/"; A = sys.argv[sys.argv.index("--") + 1:]; AUTO = A[0] == "auto"; edge_r, near, wide = map(float, A[1:4]) if not AUTO else (.05, .12, 2.2)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
M = json.load(open(A[0], encoding="utf8")) if not AUTO else None; sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]


def placed(turn):
    out = []
    for n in M["rig"]["nodes"]:
        t = np.array(n["transform"], float); r = t[:9].reshape(3, 3); r = r.T if turn else r
        p = out[n["parent"]] if n["parent"] >= 0 else (np.eye(3), np.zeros(3)); out.append((p[0] @ r, p[0] @ t[9:] + p[1]))
    return out


def feet(w):
    return [round(float((np.array(p["positions"], float).reshape(-1, 3) @ r.T + o)[:, 2].min()), 2) for n, (r, o) in zip(M["rig"]["nodes"], w) for p in n["parts"] if p.get("maps") and n["name"][-1] == "s"]


off = lambda w: np.ptp(feet(w) or [0]) + abs(np.mean(feet(w) or [0]))
PL = placed(True) if not AUTO else None
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"
except Exception as e: print("RESULT on the processor", e)
sc.render.threads_mode = "FIXED"; sc.render.threads = 6


def picture(path, S, data):
    i = bpy.data.images.load(path); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; w, h = i.size; q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q)
    q = q.reshape(h, w, 4)[..., :3]; y, x = (np.arange(S) + .5) * h / S, (np.arange(S) + .5) * w / S; return q[y.astype(int)][:, x.astype(int)]


def box(q, k):
    for ax in (0, 1):
        n = q.shape[ax]; c = np.cumsum(np.concatenate([np.repeat(q.take([0], ax), k + 1, ax), q, np.repeat(q.take([-1], ax), k, ax)], ax), ax, dtype=np.float64)
        q = ((c.take(range(2 * k + 1, 2 * k + 1 + n), ax) - c.take(range(0, n), ax)) / (2 * k + 1)).astype(np.float32)
    return q


def soft(q, w, k):
    q, w = q * 1., w * 1.
    for _ in range(2): q, w = box(q, k), box(w, k)
    return q, w


def every(tex):
    """each differently unwrapped piece that wears the texture, from the machine with most of it on; the unit of its marks"""
    global M
    import glob
    L = []
    for g in glob.glob("C:/Projekte/machines/classic/built/models/red/*.json"):
        s = open(g, encoding="utf8").read()
        if f"textures/{tex}/" not in s: continue
        M = json.loads(s); pl = placed(True); z = np.concatenate([np.array(p["positions"], float).reshape(-1, 3) @ r.T + o for n, (r, o) in zip(M["rig"]["nodes"], pl) for p in n["parts"] if p.get("maps")]); big = float(np.ptp(z, 0).max())
        for n, (r, o) in zip(M["rig"]["nodes"], pl):
            for p in n["parts"]:
                if f"textures/{tex}/" in ((p.get("maps") or {}).get("albedo") or ""): L.append((len(p["indices"]), big, p, r, o, bool(p["maps"].get("emission"))))
    L.sort(key=lambda t: -t[0]); seen = set(); out = []
    for k, big, p, r, o, glow in L:
        u = np.array(p["uvs"], float).reshape(-1, 2)[np.array(p["indices"], int)].reshape(-1, 3, 2).mean(1).round(4); h = {tuple(t) for t in u.tolist()}
        if len(h & seen) >= .9 * len(h) or len(out) > 100: continue
        seen |= h; out.append((big, p, r, o, glow))
    own = max(float(np.ptp(np.array(p["positions"], float).reshape(-1, 3), 0).max()) for _, p, _, _, _ in out); unit = float(np.clip(min(.16 * max(t[0] for t in out), .42 * own), .25, 1.7)); return out, unit, any(t[4] for t in out)


def piece(spec):
    global edge_r, near, wide
    t0 = time.time(); found = None
    if AUTO:
        tex = spec; f = "auto/" + tex; ns = []; opt = ["steel"] + (["hole", "rot"] if tex.endswith("fplat") else []); found, unit, glow = every(tex); edge_r, near, wide = .055 * unit, .13 * unit, 2.4 * unit
    else: name, ns = spec.split("="); f, tex = name.split(":"); ns, *opt = ns.split(":"); ns = ns.split(","); glow = False
    D = T + tex + "/"
    named = {k: T[:-len("meshy/textures/")] + v for k, v in (found[0][1]["maps"] if AUTO else {}).items() if v}; file = lambda k: named[k] if os.path.exists(named.get(k, "")) else next(D + k + e for e in (".jpg", ".png") if os.path.exists(D + k + e)); out = H + f + "/bau/"; os.makedirs(out, exist_ok=True)
    i = bpy.data.images.load(file("albedo")); S = int(np.clip(2 ** int(np.ceil(np.log2(max(i.size)))), 512, 2048)); a = picture(file("albedo"), S, False); nm = picture(file("normal"), S, True) if any(os.path.exists(D + "normal" + e) for e in (".jpg", ".png")) else np.tile(np.array([.5, .5, 1], np.float32), (S, S, 1)); q, k, u = [], [], []
    todo = [(p, r, o, j) for j, (_, p, r, o, _) in enumerate(found)] if AUTO else [(p, r, o, ns.index(n["name"])) for n, (r, o) in zip(M["rig"]["nodes"], PL) if n["name"] in ns for p in n["parts"] if tex + "/" in ((p.get("maps") or {}).get("albedo") or "")]
    for p, r, o, j in todo:
            x = np.array(p["indices"], int); P = np.array(p["positions"], float).reshape(-1, 3)[x] @ r.T + o; K = np.array(p["normals"], float).reshape(-1, 3)[x] @ r.T
            U = np.array(p["uvs"], float).reshape(-1, 2)[x] * [1, -1] + [0, 1]; P, K, U = P.reshape(-1, 3, 3), K.reshape(-1, 3, 3), U.reshape(-1, 3, 2)
            turn = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * K.sum(1)).sum(1) < 0
            for v in (P, K, U): v[turn] = v[turn][:, ::-1]
            q.append(P + [60. * j, 0, 0]); k.append(K); u.append(U)
    q, k, u = np.concatenate(q), np.concatenate(k), np.concatenate(u); u = u - np.floor(u.mean(1, keepdims=True))
    v, inv = np.unique(q.reshape(-1, 3).round(4), axis=0, return_inverse=True); F = inv.reshape(-1, 3); good = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])      # welded, so that the edge finder sees neighbours
    F, k, u = F[good], k[good], u[good]
    if AUTO:      # shells that stand inside out (the game draws both sides): shades belong outside
        import bmesh; b = bmesh.new(); vs = [b.verts.new(t) for t in v]; key = {}
        for i_, t in enumerate(F.tolist()):
            try: key[b.faces.new([vs[j_] for j_ in t])] = i_
            except ValueError: pass
        b.normal_update(); old = {g: g.normal.copy() for g in key}; bmesh.ops.recalc_face_normals(b, faces=list(key)); wrong = np.array([key[g] for g in key if g.normal.dot(old[g]) < 0], int); area = np.linalg.norm(np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]), axis=1); part = float(area[wrong].sum() / area.sum()); b.free()
        if part > .25: F[wrong] = F[wrong][:, ::-1]; k[wrong] = -k[wrong][:, ::-1]; u[wrong] = u[wrong][:, ::-1]
        print("RESULT inside out", tex, round(part, 2))
    me = bpy.data.meshes.new("m"); me.from_pydata(v.tolist(), [], F.tolist()); me.uv_layers.new(name="u").data.foreach_set("uv", u.ravel())
    x = me.attributes.new("fid", "FLOAT", "FACE"); x.data.foreach_set("value", np.arange(len(F), dtype=np.float32)); o = bpy.data.objects.new(f, me); sc.collection.objects.link(o); mt = bpy.data.materials.new(f); mt.use_nodes = True; nt = mt.node_tree; me.materials.append(mt); im = bpy.data.images.new(f, S, S, float_buffer=True, is_data=True)

    def bake(kind, n, margin=0):
        nt.nodes.clear(); N = nt.nodes.new; link = nt.links.new; em = N("ShaderNodeEmission"); link(em.outputs[0], N("ShaderNodeOutputMaterial").inputs[0]); tn = N("ShaderNodeTexImage"); tn.image = im; nt.nodes.active = tn; geo = N("ShaderNodeNewGeometry")
        if kind == "p": link(geo.outputs["Position"], em.inputs[0])
        elif kind == "way":
            s = N("ShaderNodeVectorMath"); s.operation = "MULTIPLY_ADD"; s.inputs[1].default_value = s.inputs[2].default_value = (.5, .5, .5); link(geo.outputs["Normal"], s.inputs[0]); link(s.outputs[0], em.inputs[0])
        elif kind == "face": x = N("ShaderNodeAttribute"); x.attribute_name = "fid"; link(x.outputs["Fac"], em.inputs[0])
        elif kind == "real":      # which way the fine surface looks in space: the normal map on the smooth normals
            j = bpy.data.images.new("nm", S, S, float_buffer=True, is_data=True); j.pixels.foreach_set(np.concatenate([nm, np.ones((S, S, 1), np.float32)], -1).astype(np.float32).ravel()); j.update(); x = N("ShaderNodeTexImage"); x.image = j; b = N("ShaderNodeNormalMap"); link(x.outputs[0], b.inputs["Color"]); nt.nodes.active = tn
            s = N("ShaderNodeVectorMath"); s.operation = "MULTIPLY_ADD"; s.inputs[1].default_value = s.inputs[2].default_value = (.5, .5, .5); link(b.outputs[0], s.inputs[0]); link(s.outputs[0], em.inputs[0])
        elif kind == "edge":
            b = N("ShaderNodeBevel"); b.samples = 12; b.inputs["Radius"].default_value = edge_r; d = N("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; link(b.outputs[0], d.inputs[0]); link(geo.outputs["Normal"], d.inputs[1]); link(d.outputs["Value"], em.inputs[0])
        else: b = N("ShaderNodeAmbientOcclusion"); b.samples = 12; b.inputs["Distance"].default_value = kind; link(b.outputs["AO"], em.inputs[0])
        im.pixels.foreach_set(np.full(S * S * 4, -999, np.float32)); im.update(); sc.cycles.samples = n; sc.render.bake.margin = margin; sc.render.bake.use_clear = False
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type="EMIT")
        z = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(z); return z.reshape(S, S, 4)[..., :3]
    on = bake("p", 1)[..., 0] > -900; P = bake("p", 1, 6); ok = P.min(-1) > -30; grp = np.where(ok, np.rint(P[..., 0] / 60), 0); P[..., 0] -= 60 * grp; P = np.where(ok[..., None], P, 0); fix = lambda q: np.where(ok & (q > -1.01), q, 1)      # Blender mixes the empty value into the margin at the picture's rim
    ed, ao1, ao2, far = (fix(bake(*x, 6)[..., 0]) for x in (("edge", 48), (near, 48), (near * 3, 32), (wide, 64)))      # with flat faces: the smooth normals of so coarse a mesh dip below it at every edge and darken it
    me.normals_split_custom_set(k.reshape(-1, 3).tolist()); W = np.clip(bake("way", 4, 6) * 2 - 1, -1, 1); Nw = np.clip(bake("real", 4, 6) * 2 - 1, -1, 1); Nw /= np.maximum(np.linalg.norm(Nw, axis=-1, keepdims=True), 1e-6); bakes = time.time() - t0
    fid = bake("face", 1, 6)[..., 0]; rim_ = sum((np.abs(fid - np.roll(fid, d, ax)) > .3) & ok & np.roll(ok, d, ax) for ax in (0, 1) for d in (1, -1)) > 0
    # ---- which texels are neighbours on the model too, and how many metres one is wide
    NB = {(ax, d): ok & np.roll(ok, d, ax) & (np.abs(P - np.roll(P, d, ax)).max(-1) < .06) for ax in (0, 1) for d in (1, -1)}
    step = np.linalg.norm(P - np.roll(P, 1, 1), axis=-1); inner = on & np.roll(on, 1, 1); m = float(np.median(step[inner & (step < .05) & (step > 0)]))
    # ---- the relief of the normal map: its edges (> 0) and ditches (< 0), from its slope
    # taken in space and not in the picture: the map also makes up for the coarse mesh, which would show as a crack along every triangle
    bend = 0
    for ax in (0, 1):
        dp = np.roll(P, -1, ax) - np.roll(P, 1, ax); dn = np.roll(Nw, -1, ax) - np.roll(Nw, 1, ax); bend = bend + np.where(NB[ax, 1] & NB[ax, -1], (dn * dp).sum(-1) / np.maximum(np.linalg.norm(dp, axis=-1), 1e-6) / 2, 0)
    e = max(1, round(.007 / m)); b1, w = soft(bend, ok, e); b1 = b1 / np.maximum(w, .05) * (2 * e + 1); b2, w = soft(bend, ok, 3 * e); b2 = b2 / np.maximum(w, .05) * (6 * e + 1)
    kante = np.where(ok, np.maximum(np.degrees(np.arccos(np.clip(ed, -1, 1))) / 45, np.clip(b1 * 1.7, 0, .8)), 0); ditch = ss(.07, .50, -b1)
    # ---- the coats; round an island the old picture is black, and that bleeds into its outermost texels: they take after the inner ones
    core = on & np.roll(on, 1, 0) & np.roll(on, -1, 0) & np.roll(on, 1, 1) & np.roll(on, -1, 1)
    if AUTO:
        sys.path.insert(0, H + "hand-alle/werk/rad"); from baukasten import fill
        near_ = box(core * 1., 2) > .001; c1 = box(core * 1., 2); a = np.where(core[..., None], a, np.where(near_[..., None], box(a * core[..., None], 2) / np.maximum(c1, 1e-3)[..., None], fill(a, core)))
    hi, lo = a.max(-1), a.min(-1); L = a.mean(-1); sat = (hi - lo) / np.maximum(hi, .02); hue = np.degrees(np.arctan2(1.7320508 * (a[..., 1] - a[..., 2]), 2 * a[..., 0] - a[..., 1] - a[..., 2]))
    red = ok & (sat > .42) & (hue > -30) & (hue < 17) & (hi > np.where(hue > 9, .46, .30)); yel = ok & (sat > .50) & (hue > np.where(hi > .7, 19, 26)) & (hue < 65) & (hi > (.50 if AUTO else .30)); blk = ok & (((sat < .28) & (L < .42)) | (AUTO & (hue > 20) & (hue < 80) & (hi < .26))); sure = np.where(red, 0, np.where(yel, 1, np.where(blk, 2, -1)))
    if "steel" in opt:
        pale = ok & (sat < .25); x, w = soft(L * pale, pale, 6 * max(1, S // 1024)); x = x / np.maximum(w, .02); s_ = pale & (x > .47); may = pale & (x > .37)      # a light plate is steel as a whole, from its lightest place outwards
        for _ in range(250):
            n_ = s_.copy()
            for (ax, d), nb in NB.items(): n_ |= np.roll(s_, d, ax) & nb & may
            if (n_ == s_).all(): break
            s_ = n_
        sure = np.where(s_, 3, sure)
    lit = np.zeros((S, S), bool)
    if AUTO:
        blue = D + "albedo-blue.jpg"; blue = blue if os.path.exists(blue) else blue[:-3] + "png"
        if os.path.exists(blue):      # yellow in every race: a warning stripe
            b = picture(blue, S, False); bh = np.degrees(np.arctan2(1.7320508 * (b[..., 1] - b[..., 2]), 2 * b[..., 0] - b[..., 1] - b[..., 2])); bs = (b.max(-1) - b.min(-1)) / np.maximum(b.max(-1), .02); sure = np.where((sure == 1) & (bs > .4) & (bh > 19) & (bh < 65), 5, sure)
        sure = np.where(ok & (sat > .50) & (hi > .28) & ((hue < -35) | (hue > 70)), 4, sure)
        if glow and any(os.path.exists(D + "emission" + e) for e in (".jpg", ".png")): lit = ok & (picture(file("emission"), S, False).max(-1) > .12)
    if (sure == 5).any():      # stripes are yellow and black by turns: a face that is yellow all over is the second colour
        q_ = (sure == 5) | (sure == 1); s_ = (sure == 5) & (box(q_ * 1., 12 * max(1, S // 1024)) / np.maximum(box(ok * 1., 12 * max(1, S // 1024)), .05) > .9) & (box(ok * 1., 12 * max(1, S // 1024)) > .6)
        for _ in range(13 * max(1, S // 1024)):      # back out to the rim, no further
            n_ = s_.copy()
            for (ax, d), nb in NB.items(): n_ |= np.roll(s_, d, ax) & nb & (sure == 5)
            if (n_ == s_).all(): break
            s_ = n_
        sure = np.where(s_, 1, sure)
    few = AUTO and red.sum() < .07 * ok.sum() and (red & (hue < 6) & (hi > .5)).sum() < .5 * red.sum()
    if few: sure = np.where(sure == 0, 2, sure)      # rust, no paint
    know = sure >= 0; c = np.where(know, sure, 0)
    for _ in range(60 * max(1, S // 1024) if AUTO else 600):      # the unsure ones ask their neighbours, ring by ring
        more = False
        for (ax, d), nb in NB.items(): t = ~know & np.roll(know, d, ax) & nb; c = np.where(t, np.roll(c, d, ax), c); know = know | t; more |= bool(t.any())
        if not more: break
    c = np.where(ok & ~know, np.where((hi > .45) & AUTO, 4, 2), c); r_ = max(1, S // 1024)
    for k_ in (r_, r_, r_ * 2):      # small spots go, borders grow smooth; the thin yellow lines keep their weight
        v = np.stack([box(((c == j) & ok) * 1., k_) * w for j, w in enumerate((1, 1.55, 1, 1, 1.2, 1.3))], -1); c = np.where(ok, v.argmax(-1), 0)
    q_ = box(ok * 1., 4 * r_); v = np.stack([box(((c == j) & ok) * 1., 4 * r_) for j in range(6)], -1) / np.maximum(q_, .05)[..., None]; thin = (c == 0) & ok & (v[..., 0] < .42); v[..., 0] = 0; c = np.where(thin, v.argmax(-1), c)      # a red hem round a yellow plate is only their blurred border
    if "rot" in opt: c = np.where(ok & (~AUTO | (c == 2) | (c == 3)), 0, c)
    ID = np.where(ok, np.array([0, 3, 8, 2, 9, 5])[c], -1); ID = np.where(lit, 9, ID)
    if "hole" in opt: x = (box(((L < .06) & ok) * 1., 3) > .6) & (box(((L < .06) & ok) * 1., 40) > .3); ID = np.where(ok & (x | (box(x * 1., 14) > .62)), 4, ID)
    # ---- what the old picture says about joints and bolts: darker than its own coat round about
    base = np.ones((S, S), np.float32)
    for j in range(6): t = (c == j) & ok; x, w = soft(L * t, t, 24 * r_); base = np.where(t, x / np.maximum(w, .02), base)
    line = np.where(ok, ss(.30, .75, 1 - box(L * ok, 1) / np.maximum(box(ok * 1., 1), .1) / np.maximum(base, .03)), 0)
    dim = 1 - box(L * ok, 1) / np.maximum(box(ok * 1., 1), .1) / np.maximum(base, .03); on_edge = box(rim_ * 1., e + 1) > .02      # along the coarse mesh's own edges a ditch must be dark in the old picture too
    ditch = np.where(on_edge, ditch * ss(.12, .40, dim), ditch); b2 = np.where(on_edge & (b2 < 0), b2 * ss(.12, .40, dim), b2)
    Ao = np.clip(ao1 * (1 - .70 * ditch) * (1 - .40 * line), 0, 1); Ao2 = np.clip(ao2 * (1 - .55 * ss(.10, .9, -b2)) * (1 - .30 * line), 0, 1)
    deep = (ID == 3) & ok & (np.minimum(ao2, far) < .75); kante = np.where(deep, kante * .25, kante); Ao = np.where(deep, .72 + .28 * Ao, Ao); Ao2 = np.where(deep, .80 + .20 * Ao2, Ao2); far = np.where(deep, .70 + .30 * far, far)
    f16 = lambda q: q.astype(np.float16); W /= np.maximum(np.linalg.norm(W, axis=-1, keepdims=True), 1e-6)      # islands are not plates, so every one gets the same tone (piece)
    np.savez(out + "karten.npz", stripe=np.array([0, 0, 0, np.nan]), farbe=f16(a), id=ID.astype(np.int8), piece=f16(np.full((S, S), .5)), n=f16(nm), p=P.astype(np.float32), wn=f16(np.where(ok[..., None], W, 0)), ao=f16(Ao), ed=f16(ed))
    np.savez(out + "karten2.npz", kante=f16(np.clip(kante, 0, 1.5)), ao=f16(Ao2), gruppe=grp.astype(np.int8), reach=edge_r); x, w = soft(far * ok, ok, 5 * r_); np.save(out + "weit.npy", np.where(ok, x / np.maximum(w, .02), 1).astype(np.float32))
    z = np.ones((S, S * 3, 4), np.float32); z[:, :S, :3] = a
    for j, t in {0: (.8, .1, .08), 3: (.95, .7, .1), 8: (.25, .25, .27), 2: (.7, .7, .7), 4: (0, 0, 0), 9: (.1, .8, .9), 5: (1, 1, .2)}.items(): z[:, S:2 * S][ID == j, :3] = t
    z[:, 2 * S:, 0] = np.clip(kante, 0, 1); z[:, 2 * S:, 1] = Ao; z[:, 2 * S:, 2] = Ao2; j = bpy.data.images.new("z", S * 3, S); j.pixels.foreach_set(z.ravel()); j.scale(3000, 1000); j.filepath_raw = out + "flaechen.png"; j.file_format = "PNG"; j.save()
    print("RESULT", f, S, "mm a texel", round(m * 1000, 1), "covered", round(float(on.mean()), 2), "unsure", round(float((sure[ok] < 0).mean()), 2), "share", {k_: round(float((ID[on] == j).mean()), 3) for k_, j in (("red", 0), ("yellow", 3), ("metal", 8), ("steel", 2), ("stripe", 5), ("fixed", 9), ("hole", 4))},
          "edge", np.percentile(kante[on], [50, 90]).round(2), "ao", np.percentile(Ao[on], [5, 50]).round(2), "bakes", round(bakes), "all", round(time.time() - t0), "s", "unit", round(unit, 2) if AUTO else "", "pieces", len(todo)); bpy.data.objects.remove(o)
    if AUTO: sys.path.insert(0, H + "hand-alle/werk/rad"); from lack import lack; lack(tex + "-lack", out, unit=unit, zutaten=True); print("RESULT done", tex, round(time.time() - t0), "s")


for s in A[1 if AUTO else 4:]:
    try: piece(s)
    except Exception as e:
        if not AUTO: raise
        import traceback; traceback.print_exc(); print("RESULT FAILED", s, repr(e)[:200])
    if AUTO: [bpy.data.images.remove(i) for i in list(bpy.data.images)]; [bpy.data.meshes.remove(i) for i in list(bpy.data.meshes)]
