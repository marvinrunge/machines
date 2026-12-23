"""BUILDINGS' copy of rad/lack.py: chips stay 10 to 30 cm (klein) while clouds, patches and runs of rain have a building's size (gross), marks finer than two
texels are left out, soot (russ), glowing green "screen".   bau_lack.py -- <folder> <piece>   (reads bau.json). The original's head comment:
Worn paint after the look of the Meshy machines (user 2026-12-22: more variety in the coloured faces, edges worn like theirs, more marks
of use, dirt between the plates). Reads karten.npz (baukasten.py) and karten2.npz (mehr_karten.py), writes albedo, normal, orm, emission.
What the Meshy paint does and this does too: the red runs from an orange tone in a plate's middle to a dark crimson at its rim; the wear is
a pale, dull band of uneven width with a soft inner side, wide at corners and nearly gone elsewhere; brown black dirt sits in the joints and
round the bolts and thins out over the plate; smears, a few scratches, flakes with a dark border."""
import json, os, sys, numpy as np, bpy
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile")
from bau_teile import B
from baukasten import IDS, LOOK, ROOT, ss, fill
import zutaten as Z
# base, dark (rim and deep patches), light (middle and faded patches) of each coat; sRGB
TONES = {"red": ((.665, .150, .120), (.435, .070, .080), (.800, .245, .150)), "yellow": ((.900, .610, .200), (.640, .365, .110), (.960, .740, .330)), "stripe": ((.880, .640, .130), (.640, .420, .080), (.930, .740, .260)),
         "black": ((.300, .295, .300), (.165, .158, .162), (.425, .430, .445)), "gun": ((.285, .278, .285), (.160, .150, .150), (.390, .390, .400)), "steel": ((.580, .570, .555), (.330, .300, .275), (.720, .715, .705)),
         "rubber": ((.105, .102, .100), (.060, .056, .054), (.170, .165, .158)), "extra": ((.10, .13, .24), None, None)}
ROUGH = {"red": (.36, .12), "yellow": (.37, .12), "stripe": (.39, .10), "extra": (.37, .12), "black": (.31, .68), "gun": (.30, .72), "steel": (.24, .82), "rubber": (.55, 0), "hole": (.8, 0), "lamp": (.3, 0), "glass": (.25, .1), "screen": (.35, 0)}
GRUND = {"red": "rot", "yellow": "gelb", "stripe": "gelb", "extra": "metall", "black": "metall", "gun": "metall"}
DIRT, SOOT, DUST = np.array((.150, .092, .060), np.float32), np.array((.052, .040, .034), np.float32), np.array((.400, .300, .175), np.float32)


def noise(P, f, sd, stretch=(1, 1, 1), oct=4, gain=.55):
    o = 0; am = 1; tot = 0; Q = P * np.array(stretch, np.float32) * f
    for k in range(oct):
        q = Q * 2 ** k + sd * 7.31; i = np.floor(q); t = q - i; t = t * t * (3 - 2 * t); v = 0
        for c in range(8):
            d = (c & 1, c >> 1 & 1, c >> 2 & 1); h = np.sin((i[:, 0] + d[0]).astype(np.float64) * 127.1 + (i[:, 1] + d[1]) * 311.7 + (i[:, 2] + d[2]) * 74.7 + sd) * 43758.5453; h = (h - np.floor(h)).astype(np.float32)
            v = v + h * (t[:, 0] if d[0] else 1 - t[:, 0]) * (t[:, 1] if d[1] else 1 - t[:, 1]) * (t[:, 2] if d[2] else 1 - t[:, 2])
        o = o + v * am; tot += am; am *= gain
    return o / tot


def sheet(key, base, P, W, Pc, size):
    """a base picture laid on from three sides, every piece at a place of its own: its difference from its own middle colour"""
    j = bpy.data.images.load(ROOT + f"renders/hd-parts/rad/grund/{key}.png", check_existing=True); s = j.size[0]; a = np.empty(s * s * 4, np.float32); j.pixels.foreach_get(a); a = a.reshape(s, s, 4)[..., :3]; k = s // 1024; a = a.reshape(1024, k, 1024, k, 3).mean((1, 3)); n = 1024
    w = np.abs(W) ** 5 + 1e-4; w /= w.sum(1, keepdims=True); o = 0
    for ax, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))):
        x = (P[:, u] / size + Pc * 17.3 + ax * .37) * n; y = (P[:, v] / size + Pc * 11.9 + ax * .61) * n; i, q = np.floor(x), np.floor(y); fx, fy = (x - i)[:, None], (y - q)[:, None]; i, q = i.astype(int) % n, q.astype(int) % n; i1, q1 = (i + 1) % n, (q + 1) % n
        o = o + w[:, ax:ax + 1] * ((a[q, i] * (1 - fx) + a[q, i1] * fx) * (1 - fy) + (a[q1, i] * (1 - fx) + a[q1, i1] * fx) * fy)
    return o, np.median(a.reshape(-1, 3), 0)


def specks(I, r=3):
    """light where the bake caught a few stray texels of a lamp id: anything narrower than 2 r + 1 takes the id beside it"""
    def grow(m, n):
        for _ in range(n): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0); m = m | np.roll(m, 1, 1) | np.roll(m, -1, 1)
        return m
    bad = np.zeros(I.shape, bool)
    for k in ("lamp", "screen"): m = I == IDS[k]; bad |= m & ~grow(~grow(~m, r), r + 2)
    print("RESULT stray lamp texels", int(bad.sum()))
    for _ in range(12):
        for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)): J, B_ = np.roll(I, d, ax), np.roll(bad, d, ax); t = bad & ~B_ & (J >= 0); I[t] = J[t]; bad = bad & ~t
    return I


def fall(P, W, Pc, G):
    """for every texel on a wall: how far below the upper edge of its own plate it lies, the place along the wall, the plate's number. Runs of dirt start there"""
    sec = np.rint(np.arctan2(W[:, 1], W[:, 0]) / (np.pi / 8)).astype(int); a = sec * np.pi / 8; u = (np.cos(a) * P[:, 1] - np.sin(a) * P[:, 0]).astype(np.float32); key = (G.astype(np.int64) * 128 + np.rint(Pc * 101).astype(int)) * 16 + sec % 16
    _, inv = np.unique(key * 8192 + np.floor(u / .12).astype(int) + 4096, return_inverse=True); top = np.full(inv.max() + 1, -1e9, np.float32); np.maximum.at(top, inv, P[:, 2]); return top[inv] - P[:, 2], u, (key % 97).astype(np.float32)


def lack(name, out, unit=1., tones=None, glow=(1., .43, .02), floor=.21, wear=1., dirt=1., seed=0, age=1., grund=False, zutaten=False, gross=3., russ=()):
    """age: 0 straight from the factory, 1 long in use; grund: the coats' clouds, smears, flakes and scratches from the base pictures; unit: how big the marks are (1 for a machine of about six metres, .5 for a small tower); tones: other TONES (base alone will do)"""
    out = out.rstrip("/") + "/"; z, z2 = np.load(out + "karten.npz"), np.load(out + "karten2.npz"); I_ = specks(z["id"].astype(int)); s = I_.shape[0]; ok = I_ >= 0; g = lambda q: q[ok].astype(np.float32); I = I_[ok]
    P, Ao, Ed, W, Pc, E, Ao2, G = g(z["p"]), g(z["ao"]), g(z["ed"]), g(z["wn"]), g(z["piece"]), g(z2["kante"]), g(z2["ao"]), z2["gruppe"][ok]; is_ = lambda *m: np.isin(I, [IDS[k] for k in m]); Tn = {**TONES, **(tones or {})}
    most = .42 * float(z2["dichte"]); N = lambda f, sd, **k: noise(P, min(f / unit, most), sd + seed, **k); GN = lambda f, sd, **k: noise(P, f / gross, sd + seed, **k)
    even = lambda q: np.interp(q, np.percentile(q[::97], np.arange(0, 101, 4)), np.linspace(0, 1, 26)).astype(np.float32)      # every noise spread evenly over 0..1, so a share is a share
    warp = np.stack([noise(P, 1.1 / gross, 21 + k + seed, oct=2) for k in range(3)], 1) - .5; cloud = even(noise(P + warp * 1.1 * gross, .95 / gross, 1 + seed, oct=6)); patch = even(noise(P + warp * .8 * gross, 2.4 / gross, 5 + seed, oct=5)); n2 = even(N(5.5, 2)); n3 = even(N(19, 3)); n4 = even(N(60, 4, oct=1))
    near = .06 + .94 * ss(.0, 1.6, np.abs(P[:, 1])); cloud, patch = .5 + (cloud - .5) * near, .5 + (patch - .5) * near      # marks fade towards the plane a piece is mirrored at, or they would show as ink blots
    n = len(I); col = np.zeros((n, 3), np.float32); rough = np.zeros(n, np.float32); metal = np.zeros(n, np.float32); up = np.clip(W[:, 2], 0, 1); side = 1 - np.abs(W[:, 2]); rim = np.clip(E, 0, 1); open_ = ss(.45, .80, Ao)
    low = np.zeros(n, np.float32)
    for k in np.unique(G): q = G == k; a, b = np.percentile(P[q, 2][::31], [1, 99]); low[q] = 1 - np.clip((P[q, 2] - a) / max(b - a, 1e-3), 0, 1)
    for k in ("hole", "lamp", "glass", "screen"): col[I == IDS[k]] = {**LOOK, "lamp": ((.40, .13, .01), .3, 0)}[k][0]
    if "farbe" in z.files: q = I == IDS["glass"]; col[q] = z["farbe"][ok][q]      # fremd_karten.py: a colour of its own, from the old picture
    dirt = dirt * age; own = 0. if grund else 1.
    # yellow marks are narrow bars: only their very edge counts as an edge, or they would be worn pale all over
    gelb = I == IDS["yellow"]; rim = np.where(gelb, .8 * rim ** 2, rim)
    # dirt: fine and irregular, thick along joints and edges, and running down from every plate's upper edge (no blotches out in the field: they read as camouflage, mirrored as ink blots)
    wand = ss(.20, .55, side); d_, u_, k_ = fall(P, W, Pc, G); Q = lambda a, b: np.stack([u_ * a, k_ * 3.7, P[:, 2] * b], 1); wet = even(noise(Q(min(6., most), .30), 1., 47 + seed, oct=4)); far_ = .45 + 2.4 * noise(Q(1.3, 0.), 1., 48 + seed, oct=3) ** 1.5; middle = .55 + .45 * ss(.0, .8, np.abs(P[:, 1]))
    rinn = wand * ss(.58, 1., wet) * ss(-.02, .14, d_) * np.clip(1 - d_ / far_, 0, 1) ** 1.2 * (.55 + .45 * n2) * middle
    close = np.maximum(1 - ss(.50, .98, Ao2), wand * np.exp(-np.maximum(d_, 0) / .30)); korn = even(noise(P + warp * .35, min(6.5 / unit, most / 2), 43 + seed, oct=5)); grob = ss(.60, .98, korn * .72 + .36 * close) * (.16 + .84 * close) * middle
    # ---- the coat: its tone wanders through the plate and falls off to the rim, every piece a little by itself
    t = .28 * (cloud - .5) + .24 * (patch - .5) + .14 * (n2 - .5) + .10 * (n3 - .5) + .30 * (Pc - .5) + .10
    if grund: t = .22 * (Pc - .5) + .10
    t = t * (.30 + .70 * age) + .10 * up - (.10 + .20 * age) * ss(.15, .75, rim) - (.14 + .18 * age) * (1 - ss(.35, .95, Ao2)); t = np.where(gelb, -.03 - .15 * up + .4 * (t - .1), t)
    for k, (base, dark, light) in Tn.items():
        q = I == IDS[k]
        if not q.any(): continue
        base = np.array(base, np.float32); dark = base * .58 if dark is None else np.array(dark, np.float32); light = np.clip(base * 1.28 + .035, 0, 1) if light is None else np.array(light, np.float32); v = t[q] * (1.25 if k in ("black", "gun") else 1.); a = np.clip(v / .46, -1, 1)[:, None]
        if grund and k in GRUND: v, m_ = sheet(GRUND[k], base, P[q], W[q], Pc[q], 4.2 * unit); add = (v - m_) * (.75 if k in ("black", "gun") else .62) * (.25 + .75 * age) * (1 if k != "extra" else .5)
        else: add = 0
        col[q] = add + np.where(a > 0, base + (light - base) * a, base + (dark - base) * -a)
    col = np.clip(col, .012, .97)
    for k, (r, m) in ROUGH.items(): q = I == IDS[k]; rough[q] = r; metal[q] = m
    d = z["stripe"]; q = is_("stripe"); along = P @ d[:3].astype(np.float32) if d[0] else np.arctan2(P[:, 1], P[:, 0]) * d[1] + P[:, 2] * d[2]; bar = q & (along / d[3] % 1 < .5); col[bar] = np.array(Tn["black"][0], np.float32) * (.55 + .5 * patch[bar, None])
    def mix(m, c, a=1.): nonlocal col; m = np.clip(m * a, 0, 1)[:, None]; c = np.asarray(c, np.float32); col = col * (1 - m) + (c if c.ndim > 1 else c[None]) * m; return m[:, 0]
    paint = is_("red", "yellow", "stripe", "extra") * 1.; bare = is_("black", "gun") * 1.; steel = is_("steel") * 1.; body = paint + bare + steel + is_("rubber")
    # ---- faded by the sun where it faces up, in patches; a cooler or warmer cast on the bare metal
    grey = col.mean(1, keepdims=True); mix(paint * ss(.55, 1, up) * ss(.45, .95, cloud), col * .55 + grey * .30 + .17, .20 * age); mix(bare * ss(.55, .95, patch), col * np.array([.93, 1.0, 1.10], np.float32), .8 * own); mix(bare * ss(.62, .98, even(N(1.7, 31))), (.30, .225, .17), .15 * dirt * own)
    # ---- dirt: brown black in the joints, thinning out over the plate; smears; runs down the sides; dust on ledges and low down
    joint = 1 - ss(.22, .86, Ao2 + .22 * (n2 - .5) + .12 * (n3 - .5)); halo = ss(.10, .55, rim + .30 * (patch - .5)) * (1 - ss(.55, .95, rim)) * ss(.40, .85, n2 * .5 + cloud * .5)
    mix(body * joint, DIRT, .16 + .50 * dirt); mix(paint * halo, col * .55 + DIRT * .10, .50 * dirt); mix(body * grob, DIRT, .46 * dirt * own)
    mix(body * rinn, DIRT, .50 * dirt * (.4 + .6 * own)); mix(body * ss(.45, 1., low + .5 * (cloud - .5)) * ss(.2, .8, n2 * .5 + n3 * .5), DUST * .75, .26 * dirt)
    mix(body * ss(.35, .8, up) * (1 - ss(.45, .92, Ao2)) * ss(.2, .7, n2), DUST * .8, .45 * dirt)
    sooty = np.zeros(n, np.float32)      # black where smoke has passed, between the heights z0 and z1 (full at z1)
    for z0, z1, a_ in russ: sooty = np.maximum(sooty, a_ * ss(0, 1, (P[:, 2] - z0) / (z1 - z0) + .9 * (cloud - .5) + .35 * (n2 - .5)))
    mix(body * sooty, SOOT, .9)
    # ---- wear: a field that is high at the edge, highest at corners, made ragged by noise; some edges are nearly spared, others broad
    much = .20 * (cloud - .5) + .40 * (even(N(1.6, 51)) - .5); F = rim * open_ + much * ss(.12, .5, rim) + .20 * (n2 - .5) + .15 * (n3 - .5) + .05 * (n4 - .5); F = F * wear - .62 * (1 - age)
    F = np.where(rim > .06, F, 0); worn = ss(.34, .62, F); chip = ss(.625, .675, F); ring = ss(.57, .625, F) * (1 - chip)
    mix(paint * worn, col * .42 + np.array((.50, .43, .42), np.float32) * .62, .62); mix(paint * ring, col * .45 + DIRT * .1, .50); mix(paint * chip, np.array((.60, .575, .565), np.float32)[None] * (.72 + .42 * n3[:, None]), .93)
    mix(bare * ss(.40, .72, F), (.50, .495, .49), .60); mix(bare * chip, np.array((.67, .66, .65), np.float32)[None] * (.75 + .35 * n3[:, None]), .85); mix(steel * ss(.45, .8, F), (.82, .81, .79), .7)
    # ---- flakes out in the field, brown at their border, rarer in the middle of a plate; scratches in two ways
    fl = even(N(13, 61)) * .62 + n3 * .38 + .24 * ss(.0, .5, rim) - .10; cut_ = 1.045 - .085 * age * (age > .02); core = ss(cut_, cut_ + .02, fl) * own; edge = ss(cut_ - .045, cut_ - .005, fl) * (1 - core) * own; mix(paint * edge * open_, DIRT * .9 + col * .25, .65); mix(paint * core * open_, (.56, .53, .515), .85); mix(bare * core * open_, (.62, .61, .60), .6)
    a, b = even(noise(P @ np.array([[1, .25, .1], [0, .9, .5], [0, -.5, .9]], np.float32), 2.2 / unit, 71 + seed, stretch=(1, 1, 30), oct=2)), even(noise(P @ np.array([[.7, .7, 0], [-.6, .6, .5], [.4, -.4, .85]], np.float32), 2.2 / unit, 73 + seed, stretch=(1, 30, 1), oct=2)); scr = np.clip(ss(.982, .992, a) + ss(.982, .992, b), 0, 1) * ss(.55, .8, even(N(2.6, 75))) * open_ * age * own
    mix(paint * scr, col * .5 + .33, .55); mix((bare + steel) * scr, (.70, .69, .68), .55)
    if grund: off = ss(.35, .50, col.mean(1)) * ss(.20, .10, col.max(1) - col.min(1)) * is_("red", "yellow"); core = np.maximum(core, off)
    # ---- the tight joint last, black; then the soft shades (weit.npy: the whole part by itself)
    seam = (1 - ss(.22, .74, Ao)) * (1 - is_("lamp", "glass", "screen")); mix(seam, SOOT, .92); col *= (.70 + .30 * ss(.05, .95, Ao))[:, None]; bright = np.clip(chip + core, 0, 1) * paint
    metal = np.where(bright > .5, .60, metal); rough = rough + .16 * (cloud - .5) * body + .10 * (n2 - .5) + .26 * joint + .10 * halo + .22 * seam + .06 * bright - .05 * bare * ss(.4, .72, F)
    if os.path.exists(out + "weit.npy"):
        far = np.load(out + "weit.npy"); k_ = s // far.shape[0]; far = ss(-.10, .72, np.kron(far, np.ones((k_, k_), np.float32))[ok]); lit = is_("lamp", "glass", "screen"); far = np.where(lit, 1, far); col *= (far[:, None] + (1 - far[:, None]) * np.array([.46, .42, .40], np.float32)); rough += .22 * (1 - far); Ao = Ao * (.3 + .7 * far)
    rough = np.clip(rough + .16 * gelb, floor, 1); full = lambda q: (lambda o: (o.__setitem__(ok, q), o)[1])(np.zeros((s, s) + q.shape[1:], np.float32))
    # ---- paint that has come off lies a little lower than what is left of it
    h = full((1 - bright) + 0 * rough); h = np.where(ok, h, 1); gx = np.zeros_like(h); gy = np.zeros_like(h); gx[:, 1:-1] = (h[:, 2:] - h[:, :-2]) / 2; gy[1:-1] = (h[2:] - h[:-2]) / 2; Nm = z["n"].astype(np.float32); Nm = np.where(ok[..., None], Nm - np.stack([gx, gy, 0 * gx], -1) * .16, Nm); Nm = fill(Nm, ok)
    T = ROOT + f"classic/meshy/textures/{name}/"; os.makedirs(T, exist_ok=True)
    if zutaten:      # what the game mixes itself: the same marks, each in a channel of its own
        k_ = lambda *m: is_(*m) * 1.; many = lambda *q: 1 - np.prod([1 - np.clip(v, 0, 1) for v in q], 0)
        tone = t * np.where(bare > 0, 1.25, 1.) / .46 + paint * ss(.55, 1, up) * ss(.45, .95, cloud) * .18
        muck = many(body * joint * .66, paint * halo * .22, body * grob * .46, body * rinn * .50, bare * ss(.62, .98, even(N(1.7, 31))) * .12)
        muck = many(muck, body * sooty * .8); still = 1 - .7 * gelb; dust = still * many(body * ss(.45, 1., low + .5 * (cloud - .5)) * ss(.2, .8, n2 * .5 + n3 * .5) * .26, body * ss(.35, .8, up) * (1 - ss(.45, .92, Ao2)) * ss(.2, .7, n2) * .45)
        gone = .65 + (fl - .970) * 7.3; field = np.maximum(F, np.where(gone > .55, gone, 0) * open_); field = np.maximum(field, np.where(scr > .5, .66, 0)); field = np.where(steel > 0, np.minimum(field, .55), field) * (paint + bare + steel)
        shade = (1 - .86 * seam) * (.70 + .30 * ss(.05, .95, g(z["ao"])))
        if os.path.exists(out + "weit.npy"): shade = shade * (far + (1 - far) * .43)
        fixed = np.zeros((n, 3), np.float32)
        for k, (b_, _, _) in Tn.items(): fixed[I == IDS[k]] = b_
        for k in ("hole", "lamp", "glass", "screen"): fixed[I == IDS[k]] = {**LOOK, "lamp": ((.40, .13, .01), .3, 0)}[k][0]
        if "farbe" in z.files: q = I == IDS["glass"]; fixed[q] = z["farbe"][ok][q]
        tone = np.where(is_("hole", "lamp", "glass", "screen"), 0, tone); shade = np.where(bar, shade * .24, shade)
        Z.write(T, s, ok, fill, (k_("red"), k_("yellow"), k_("black", "gun")), tone, shade, muck, dust, field, fixed, col)
        Nm = fill(z["n"].astype(np.float32), ok); metal = np.where(bright > .5, 0, metal); rough = np.clip(rough - .06 * bright, floor, 1)      # what the wear does to these the shader adds
    def save(q, m, colour, ext="jpg"):
        o = np.ones((s, s, 4), np.float32); o[..., :3] = np.clip(q, 0, 1); j = bpy.data.images.new(m, s, s); j.colorspace_settings.name = "sRGB" if colour else "Non-Color"; j.pixels.foreach_set(o.ravel()); j.filepath_raw = T + m + "." + ext; j.file_format = "JPEG" if ext == "jpg" else "PNG"; j.save(quality=93)
    save(fill(full(col), ok), "albedo", True); save(Nm, "normal", False); save(fill(full(np.stack([ss(0, 1, Ao), rough, metal], -1)), ok), "orm", False)
    if is_("lamp", "screen").any(): save(full(np.where(is_("lamp")[:, None], np.array(glow, np.float32) * (.75 + .25 * Ao[:, None]), np.where(is_("screen")[:, None], np.array((.05, .80, .10), np.float32), 0)).astype(np.float32)), "emission", True, "png")
    elif os.path.exists(T + "emission.png"): os.remove(T + "emission.png")      # one left from an earlier shape would glow on
    r = is_("red"); r = r if r.any() else I >= 0; L = col[r].mean(1); print("RESULT lack", name, "red 5/50/95", np.percentile(col[r], [5, 50, 95], 0).round(2).tolist(), "chipped", round(float((bright[paint > 0] > .5).mean()), 3), "spread", round(float(L.std() / L.mean()), 2))


if __name__ == "__main__":
    fam, piece = sys.argv[sys.argv.index("--") + 1:][:2]; H = "C:/Projekte/machines/renders/hd-parts/"; q = json.load(open(H + fam + "/bau.json", encoding="utf8"))["teile"][piece]; fertig = q.get("fertig", False)
    lack(q["textur"], H + fam + "/" + piece + "/bau", unit=q.get("klein", 1.2), gross=q.get("gross", 3.), russ=q.get("russ", ()), tones={k: tuple(None if c is None else tuple(c) for c in v) for k, v in q.get("toene", {}).items()}, wear=q.get("abrieb", 1.), dirt=q.get("schmutz", 1.), seed=q.get("saat", 0), zutaten=not fertig)
