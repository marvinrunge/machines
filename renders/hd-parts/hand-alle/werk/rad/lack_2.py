"""One-off: lack.py gets an age (0 straight from the factory, 1 long in use), calmer plates with the wear at edges and corners, and base pictures (grund.py) in place of the reckoned clouds."""
f = "C:/Projekte/machines/renders/hd-parts/rad/lack.py"; t = open(f, encoding="utf8").read()
def one(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:70]); t = t.replace(a, b)
one('def lack(name, out, unit=1., tones=None, glow=(1., .43, .02), floor=.21, wear=1., dirt=1., seed=0):\n    """', '''def sheet(key, base, P, W, Pc, size):
    """a base picture laid on from three sides, every piece at a place of its own: its difference from its own middle colour"""
    j = bpy.data.images.load(ROOT + f"renders/hd-parts/rad/grund/{key}.png", check_existing=True); s = j.size[0]; a = np.empty(s * s * 4, np.float32); j.pixels.foreach_get(a); a = a.reshape(s, s, 4)[..., :3]; k = s // 1024; a = a.reshape(1024, k, 1024, k, 3).mean((1, 3)); n = 1024
    w = np.abs(W) ** 5 + 1e-4; w /= w.sum(1, keepdims=True); o = 0
    for ax, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))):
        x = (P[:, u] / size + Pc * 17.3 + ax * .37) * n; y = (P[:, v] / size + Pc * 11.9 + ax * .61) * n; i, q = np.floor(x), np.floor(y); fx, fy = (x - i)[:, None], (y - q)[:, None]; i, q = i.astype(int) % n, q.astype(int) % n; i1, q1 = (i + 1) % n, (q + 1) % n
        o = o + w[:, ax:ax + 1] * ((a[q, i] * (1 - fx) + a[q, i1] * fx) * (1 - fy) + (a[q1, i] * (1 - fx) + a[q1, i1] * fx) * fy)
    return o, np.median(a.reshape(-1, 3), 0)


def lack(name, out, unit=1., tones=None, glow=(1., .43, .02), floor=.21, wear=1., dirt=1., seed=0, age=1., grund=False):
    """age: 0 straight from the factory, 1 long in use; grund: the coats' clouds, smears, flakes and scratches from the base pictures; ''')
one("    # ---- the coat:", "    dirt = dirt * age; own = 0. if grund else 1.\n    # ---- the coat:")
one(" + .10 * up - .30 * ss(.15, .75, rim) - .32 * (1 - ss(.35, .95, Ao2)) + .10\n", " + .10\n    if grund: t = .22 * (Pc - .5) + .10\n    t = t * (.30 + .70 * age) + .10 * up - (.10 + .20 * age) * ss(.15, .75, rim) - (.14 + .18 * age) * (1 - ss(.35, .95, Ao2))\n")
one("        col[q] = np.where(a > 0,", '''        if grund and k in GRUND: v, m_ = sheet(GRUND[k], base, P[q], W[q], Pc[q], 4.2 * unit); add = (v - m_) * (.75 if k in ("black", "gun") else .62) * (.25 + .75 * age) * (1 if k != "extra" else .5)
        else: add = 0
        col[q] = add + np.where(a > 0,''')
one("    for k, (r, m) in ROUGH.items():", "    col = np.clip(col, .012, .97)\n    for k, (r, m) in ROUGH.items():")
one("DIRT, SOOT,", 'GRUND = {"red": "rot", "yellow": "gelb", "stripe": "gelb", "extra": "metall", "black": "metall", "gun": "metall"}\nDIRT, SOOT,')
one("col * .55 + grey * .30 + .17, .42)", "col * .55 + grey * .30 + .17, .36 * age)"); one("np.float32), .8); mix(bare * ss(.62", "np.float32), .8 * own); mix(bare * ss(.62"); one("(.30, .225, .17), .30 * dirt)", "(.30, .225, .17), .30 * dirt * own)")
one("mix(body * joint, DIRT, .62 * dirt)", "mix(body * joint, DIRT, .16 + .50 * dirt)")
one("mix(body * ss(.80, .97, even(", "mix(body * ss(.86, .995, even("); one("col * .38 + DIRT * .30, .62 * dirt)", "col * .46 + DIRT * .28, .42 * dirt * own)"); one("ss(.90, .985, even(N(9.5, 43))) * ss(.3, .7, patch), DIRT * .75, .55 * dirt)", "ss(.93, .995, even(N(9.5, 43))) * ss(.45, .85, patch), DIRT * .75, .42 * dirt * own)")
one("DIRT, .46 * dirt); mix(body * ss(.45, 1.,", "DIRT, .34 * dirt * (.4 + .6 * own)); mix(body * ss(.45, 1.,")
one("F = F * wear\n", "F = F * wear - .62 * (1 - age)\n"); one("much = .16 * (cloud - .5) + .34 *", "much = .20 * (cloud - .5) + .40 *")
one("worn = ss(.42, .66, F); chip = ss(.655, .705, F); ring = ss(.60, .655, F) * (1 - chip)", "worn = ss(.34, .62, F); chip = ss(.625, .675, F); ring = ss(.57, .625, F) * (1 - chip)")
one("+ .10 * (rim - .3); core = ss(.905, .925, fl); edge = ss(.86, .90, fl) * (1 - core)", "+ .24 * ss(.0, .5, rim) - .10; cut_ = 1.02 - .085 * age * (age > .02); core = ss(cut_, cut_ + .02, fl) * own; edge = ss(cut_ - .045, cut_ - .005, fl) * (1 - core) * own")
one("ss(.55, .8, even(N(2.6, 75))) * open_\n", "ss(.55, .8, even(N(2.6, 75))) * open_ * age * own\n")
one("    # ---- the tight joint last", "    if grund: off = ss(.35, .50, col.mean(1)) * ss(.20, .10, col.max(1) - col.min(1)) * is_(\"red\", \"yellow\"); core = np.maximum(core, off)\n    # ---- the tight joint last")
open(f, "w", encoding="utf8", newline="\n").write(t)
f = "C:/Projekte/machines/renders/hd-parts/rad/lackiere.py"; t = open(f, encoding="utf8").read()
one("for f in sys.argv", '''# further words: age=<0..1>, grund (Gemini's base pictures), as=<texture ending>, haupt=/zweit=/metall=<r,g,b> other colours for red, yellow and the dark metal
A = sys.argv[sys.argv.index("--") + 1:]; kw = {}; end = ""; T2 = {}
for w in [w for w in A if w not in WHO]:
    k, _, v = w.partition("=")
    if k == "age": kw["age"] = float(v)
    elif k == "grund": kw["grund"] = True
    elif k == "as": end = v
    else: T2.update({q: (tuple(map(float, v.split(","))), None, None) for q in {"haupt": ("red",), "zweit": ("yellow",), "metall": ("black", "gun")}[k]})
for f in sys.argv'''); one("for f in sys.argv[sys.argv.index(\"--\") + 1:]:\n    tex, unit, tones, show = WHO[f]; lack(tex, W + f + \"/bau\", unit=unit, tones=tones); B.preview(tex, W + f + \"/bau/\", show, W + f + \"/bau/sicht-lack.png\",", "for f in [w for w in A if w in WHO]:\n    tex, unit, tones, show = WHO[f]; tex += end; lack(tex, W + f + \"/bau\", unit=unit, tones={**tones, **T2}, **kw); B.preview(tex, W + f + \"/bau/\", show, W + f + f\"/bau/sicht-lack{end}.png\",")
open(f, "w", encoding="utf8", newline="\n").write(t)
