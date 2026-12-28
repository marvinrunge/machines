"""The ingredients the game mixes a machine's paint from (docs/HD-FARBEN-PLAN.md, game/scripts/LackShader.cs), instead of one painted
picture a race. lack.py calls write() with what it reckoned at age 1:
  lack.png   R tone (0 dark, .5 the coat's own colour, 1 light)   G shade (joints and baked shadow)   B dirt   A wear field / 1.3
  maske.png  R main colour   G second colour   B metal   A dust          what is left of R+G+B: a fixed colour
  fest.png   the fixed colours (stripes, steel, rubber, lamps), small, spread past their borders
mix() is the shader's sum in numpy: the check that both say the same."""
import struct, zlib, numpy as np
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
REACH = 1.3
DIRT, DUST, FLAKE, BARE = (np.array(c, np.float32) for c in ((.150, .092, .060), (.300, .225, .131), (.600, .575, .565), (.670, .660, .650)))
# dark, base, light of main colour, second colour and metal: the races' presets, the same numbers as LackShader.Presets
RED = (((.435, .070, .080), (.665, .150, .120), (.800, .245, .150)), ((.640, .365, .110), (.900, .610, .200), (.960, .740, .330)), ((.165, .158, .162), (.300, .295, .300), (.425, .430, .445)))


def png(path, q):
    """rows from the bottom up, 0..1, any number of channels; straight alpha, which Blender's own writer would not keep"""
    q = (np.clip(q[::-1], 0, 1) * 255 + .5).astype(np.uint8); h, w, c = q.shape; f = q.reshape(h, -1); f = np.concatenate([f[:1], f[1:] - f[:-1]]); raw = np.concatenate([np.full((h, 1), 2, np.uint8), f], 1).tobytes()
    k = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + k(b"IHDR", struct.pack(">2I5B", w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0)) + k(b"IDAT", zlib.compress(raw, 6)) + k(b"IEND", b""))


def mix(lack, maske, fest, tones=RED, age=1.):
    a = (lack[:, :1] * 2 - 1) * (.4 + .6 * age); ramp = lambda t: np.where(a > 0, t[1] + (t[2] - t[1]) * a, t[1] + (t[0] - t[1]) * -a); T = np.array(tones, np.float32); R, G, B = maske[:, :1], maske[:, 1:2], maske[:, 2:3]; F = np.clip(1 - R - G - B, 0, 1)
    c = ramp(T[0]) * R + ramp(T[1]) * G + ramp(T[2]) * B + fest * (1 + .28 * np.maximum(a, 0) - .42 * np.maximum(-a, 0)) * F
    d = lack[:, 2:3]; c = c + (DIRT - c) * d * (.25 + .75 * age); c = c + (DUST - c) * maske[:, 3:4] * age
    w = lack[:, 3:4] * REACH - .62 * (1 - age); worn, chip = ss(.34, .62, w), ss(.625, .675, w); ring = ss(.57, .625, w) * (1 - chip)
    paint = c + (c * .42 + np.array((.31, .267, .260)) - c) * .62 * worn; paint = paint + (paint * .45 + DIRT * .1 - paint) * .5 * ring; paint = paint + (FLAKE * (.8 + .3 * lack[:, :1]) - paint) * .93 * chip
    bare = c + (.495 - c) * .60 * ss(.40, .72, w); bare = bare + (BARE * (.8 + .3 * lack[:, :1]) - bare) * .85 * chip
    return np.clip((paint * (1 - B) + bare * B) * lack[:, 1:2], 0, 1)


def write(T, s, ok, fill, mats, tone, shade, dirt, dust, wear, fixed, check):
    """mats: main, second, metal as 0/1; fixed: colour of the rest; check: the painted colour to compare with"""
    full = lambda q: (lambda o: (o.__setitem__(ok, q), o)[1])(np.zeros((s, s) + q.shape[1:], np.float32)); st = lambda *q: np.stack(q, -1).astype(np.float32); f3 = lambda q: fill(full(q), ok)
    L = st(np.clip(tone * .5 + .5, 0, 1), np.clip(shade, 0, 1), np.clip(dirt, 0, 1), np.clip(wear / REACH, 0, 1)); M = st(*mats, np.clip(dust, 0, 1)); rest = 1 - M[:, :3].sum(1)
    for q, m in ((L, "lack"), (M, "maske")): png(T + m + ".png", np.concatenate([f3(q[:, :3]), f3(np.repeat(q[:, 3:], 3, 1))[..., :1]], -1))
    # the fixed colours small: mean over the texels that have one, then spread
    k = s // 512; w = full(rest); c = full(fixed * rest[:, None]); w = w.reshape(512, k, 512, k).mean((1, 3)); c = c.reshape(512, k, 512, k, 3).mean((1, 3)); has = w > .01; c = np.where(has[..., None], c / np.maximum(w, .01)[..., None], 0).astype(np.float32)
    if has.any():
        for _ in range(24):
            n = [np.roll(has, d, x) for x in (0, 1) for d in (-1, 1)]; v = [np.roll(c, d, x) for x in (0, 1) for d in (-1, 1)]; z = sum(n); new = ~has & (z > 0); c[new] = (sum(q * m[..., None] for q, m in zip(v, n))[new] / z[new][:, None]); has = has | new
    png(T + "fest.png", c); e = np.abs(mix(L, M, fixed) - check).mean(1); print("RESULT zutaten", T.split("/")[-2], "off the painted picture: mean", round(float(e.mean()), 3), "95 %", round(float(np.percentile(e, 95)), 3), "bright", round(float(mix(L, M, fixed).mean()), 3), "painted", round(float(check.mean()), 3))
