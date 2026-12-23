p = "C:/Projekte/machines/renders/hd-parts/rad/baukasten.py"; s = open(p).read()
def put(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
put('    d = z["stripe"]; q = is_("stripe"); along', '''    fr = os.path.exists(out + "fremd.npz")
    if fr:      # colours of a texturing service (hoch.py): its paint and wear, every piece held to the colour it was given; stripes, lamps and yellow stay ours
        M = np.load(out + "fremd.npz")["base_color"].astype(np.float32); key = I * 200 + np.rint(Pc * 101).astype(int); own = is_("red", "black", "steel", "gun", "rubber"); wear *= .30; dirt *= .75
        ks, inv = np.unique(key[own], return_inverse=True); V = M[own]; order = np.argsort(inv, kind="stable"); cut = np.searchsorted(inv[order], np.arange(len(ks) + 1)); add = np.zeros((len(ks), 3), np.float32); off = 0
        for i, kk in enumerate(ks):
            want = np.array(LOOK[next(n for n, j in IDS.items() if j == kk // 200)][0], np.float32); med = np.median(V[order[cut[i]:cut[i + 1]]], 0); far = np.abs(med - want).max() > .17; off += far; add[i] = (want - med) * (1. if far else .6)
        q = np.clip(V + add[inv], .01, 1); lum = q.mean(-1, keepdims=True); col[own] = q; g = is_("red"); sat = M.max(-1) - M.min(-1); bare_ = g & (sat < .16) & (M.mean(-1) > .30); metal[bare_] = .55; rough[bare_] = .5; print("RESULT foreign colour,", len(ks), "pieces,", off, "held back")
        y = is_("yellow", "stripe", "lamp"); L_ = M.mean(-1); col[y] *= np.clip(.75 + .45 * L_[y] / max(.05, float(np.median(L_[y]))) if y.any() else 1, .6, 1.12)[..., None] if y.any() else 1
    d = z["stripe"]; q = is_("stripe"); along''')
put('    col *= (.86 + .20 * n2 + .10 * (Pc - .5) + .10 * (n1 - .5))[..., None]', '''    if fr: col *= (.95 + .10 * n2)[..., None]
    else: col *= (.86 + .20 * n2 + .10 * (Pc - .5) + .10 * (n1 - .5))[..., None]''')
put("mix(is_(\"red\") * ss(.55, .8, n1), (.71, .24, .21), .35 * mid)", "mix(is_(\"red\") * ss(.55, .8, n1), (.71, .24, .21), (.12 if fr else .35) * mid)")
put("        s.g[\"hid\"]" if False else "    def run(s, size=2048", "    def run(s, size=2048")
put('        sc = bpy.context.scene; tris = {}; objs = []', '        sc = bpy.context.scene; tris = {}; objs = []; [os.remove(s.out + "fremd.npz") for _ in (0,) if os.path.exists(s.out + "fremd.npz")]      # another unwrap from here on')
put('"steel", "gun") * edge, (.62, .60, .58), .55); col *= (.60 + .40 * ss(.05, .95, Ao))[..., None]', '"steel", "gun") * edge, (.62, .60, .58), .25 if fr else .55); col *= ((.72 + .28 * ss(.05, .95, Ao)) if fr else (.60 + .40 * ss(.05, .95, Ao)))[..., None]')
open(p, "w").write(s)
