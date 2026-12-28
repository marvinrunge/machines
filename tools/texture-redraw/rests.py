"""Draws the last textures the HD machines and buildings still took from the original anew (user 2026-12-26: "Ja dann los alles
umsetzen"): the eyes and their flare, the labs' screens and neon panels, the chimneys' hot mouths, the races' signs, the lightning.

    python tools/texture-redraw/rests.py [--only name,...]        (numpy; pictures are read through ffmpeg)

Everything keeps its place on the picture, since the models' texture coordinates stay. The results go to
classic/redraw/models/texture4 (HdTextures.AlbedoPath takes them in the HD look); classic/ is the player's own copy.
"""
import pathlib
import struct
import subprocess
import sys
import zlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = ROOT / "classic/hd/models/texture4"
OUT = ROOT / "classic/redraw/models/texture4"
FFMPEG = ROOT / "tools/film-upscale/bin/ffmpeg/ffmpeg.exe"


def read(name, size):
    raw = subprocess.run([str(FFMPEG), "-loglevel", "error", "-i", str(SOURCE / f"{name}.png"), "-vf", f"format=rgba,scale={size}:{size}:flags=lanczos",
                          "-f", "rawvideo", "-pix_fmt", "rgba", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(size, size, 4).astype(np.float32) / 255


def write(name, a):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    if a.ndim == 2:
        a = a[..., None]
    h, w, c = a.shape
    rows = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes()
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    file = (OUT if "/" not in name else OUT.parent) / f"{name}.png"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, {1: 0, 3: 2, 4: 6}[c], 0, 0, 0))
                                      + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(size, cells, seed, octaves=4):
    """Tiling value noise, 0 to 1."""
    out, amp, total = 0, 1., 0
    for k in range(octaves):
        n = cells * 2 ** k
        g = np.random.default_rng(seed * 97 + k).random((n, n), np.float32)
        p = np.arange(size, dtype=np.float32) * n / size
        i = p.astype(int); t = p - i; t = t * t * (3 - 2 * t); j = (i + 1) % n
        a = g[np.ix_(i, i)] * (1 - t) + g[np.ix_(i, j)] * t
        b = g[np.ix_(j, i)] * (1 - t) + g[np.ix_(j, j)] * t
        out = out + (a * (1 - t[:, None]) + b * t[:, None]) * amp
        total += amp; amp *= .55
    return out / total


def blur(a, r):
    """Three box blurs that wrap round, near enough to a Gaussian."""
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.concatenate([np.take(a, range(-r - 1, 0), ax), a, np.take(a, range(r), ax)], ax), ax, dtype=np.float64)
            n = a.shape[ax]
            a = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(n), ax)) / (2 * r + 1)).astype(np.float32)
    return a


def grid(size):
    v, u = np.mgrid[0:size, 0:size].astype(np.float32)
    return (u + .5) / size, (v + .5) / size


def maps(name, colour, height, rough, metal, strength=3.):
    """The picture and its maps: the relief as HdTextures makes it (green points up the texture)."""
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    n = np.stack([-dx, dy, np.ones_like(dx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    write(name, colour); write(name + "_n", n * .5 + .5); write(name + "_r", rough); write(name + "_m", metal)


def wear(size, seed):
    """Scratches (thin, light) and grime (broad, dark), 0 to 1."""
    rng = np.random.default_rng(seed); u, v = grid(size); s = np.zeros((size, size), np.float32)
    for _ in range(46):
        x, y, a, l = rng.random(), rng.random(), rng.random() * np.pi, .03 + rng.random() ** 3 * .28
        c, d = np.cos(a), np.sin(a); along = (u - x) * c + (v - y) * d; off = np.abs((v - y) * c - (u - x) * d)
        s = np.maximum(s, ss(1.3 / size, .3 / size, off) * ss(l, l * .5, np.abs(along)) * (.3 + .7 * rng.random()))
    return s, ss(.5, .8, noise(size, 4, seed + 5))


# ---- the eyes: every white shape stays where it is, sharp, a lamp behind glass instead of a flat disc ------------------------
def eyes():
    size = 2048; a = read("mach_b", size)[..., :3]
    u, v = grid(size); area = (u < .5) & (v > .434) & (v < .874)
    grey = a.mean(-1); lit = blur(np.where(area, grey, 0), 3); shape = ss(.44, .56, lit)
    # How deep inside its shape a point lies: bright in the middle, a slightly darker ring and a thin bright rim.
    deep = np.minimum(blur(shape, 9) * 2 - 1, 1).clip(0); core = blur(shape, 26)
    ring = ss(.0, .45, deep) - ss(.55, 1., deep)
    # A fine honeycomb of the glass, only a shade.
    x, y = u * size / 11, v * size / 11 / .866; odd = np.floor(y) % 2 * .5
    cell = np.hypot((x + odd) % 1 - .5, (y % 1 - .5) * .866); glass = ss(.34, .5, cell)
    light = shape * (.80 + .20 * ss(.45, .95, core) + .10 * ring * 0 - .13 * glass * (1 - ss(.75, 1, core)))
    eye = np.stack([light, light, light], -1)
    # The two panels inside the area's upper right corner are no eyes.
    keep = area & ~((u > .125) & (v < .5))
    write("mach_b", np.where(keep[..., None], eye, a))
    for m in ("_n", "_r", "_m"):
        old = read("mach_b" + m, 1024)
        write("mach_b" + m, old[..., :3] if m == "_n" else old[..., 0])


def flare():
    size = 512; u, v = grid(size); x, y = (u - .5) * 2, (v - .5) * 2; r = np.hypot(x, y); an = np.arctan2(y, x)
    rng = np.random.default_rng(3); rays = np.zeros_like(r)
    for k in range(26):
        a, w, l = k / 26 * 2 * np.pi + rng.normal() * .09, .012 + rng.random() * .02, .35 + rng.random() ** 2 * .6
        d = np.abs((an - a + np.pi) % (2 * np.pi) - np.pi); rays += np.exp(-(d / w) ** 2 * .5) * np.exp(-r / l * 3.2) * .5
    glow = np.exp(-(r / .24) ** 2) * 1.1 + np.exp(-(r / .62) ** 2) * .42 + rays * .55 * ss(.06, .2, r)
    alpha = np.clip(glow, 0, 1) * ss(1., .72, r)
    write("flar2_bt", np.dstack([np.ones((size, size, 3), np.float32), alpha]))


# ---- the labs' screens: the black mask with its lines of text, and the green light that runs behind it -----------------------
def screens():
    size = 512; a = read("scrn2_bt", size)[..., 3]
    mask = ss(.42, .58, blur(a, 3)); u, v = grid(size)
    lines = .5 + .5 * np.sin(v * size / 4 * 2 * np.pi)
    glass = .015 + .03 * ss(.9, .2, v) * ss(.2, .9, u)
    write("scrn2_bt", np.dstack([glass * .5, glass, glass * .7, np.maximum(mask, .16 + .14 * lines)]))
    write("scrn2_bt_n", np.dstack([np.full((8, 8), .5), np.full((8, 8), .5), np.ones((8, 8))])); write("scrn2_bt_r", np.full((8, 8), .25)); write("scrn2_bt_m", np.zeros((8, 8)))
    # Runs sideways (a tenth of the picture a second), so it tiles: bands of brighter and darker green, a few bright cells.
    rng = np.random.default_rng(8); rows = 32; col = np.repeat(np.repeat(rng.random((rows, 16), np.float32), size // rows, 0), size // 16, 1)
    band = noise(size, 4, 9, 3); bright = .42 + .30 * band + .42 * ss(.80, .97, col)
    write("scrn1", np.dstack([bright * .18 + ss(.9, 1, col) * .35, bright, bright * .22]))
    write("scrn1_n", np.dstack([np.full((8, 8), .5), np.full((8, 8), .5), np.ones((8, 8))])); write("scrn1_r", np.full((8, 8), .4)); write("scrn1_m", np.zeros((8, 8)))


# ---- the chimneys' mouths: a grate over the fire (the model glows them itself while the factory works) -----------------------
def chimney():
    size = 512; u, v = grid(size); x, y = np.abs(u - .5) * 2, np.abs(v - .5) * 2; box = np.maximum(x, y); r = np.hypot(x, y)
    n = noise(size, 6, 2, 5); heat = np.clip(1.18 - r * .85 + (n - .5) * .9, 0, 1) * ss(.84, .74, box)
    fire = np.dstack([ss(0, .42, heat), ss(.22, .85, heat) * .86, ss(.62, 1.05, heat) * .72])
    soot = np.dstack([.13 + .06 * n, .105 + .05 * n, .10 + .045 * n]); lip = ss(.74, .78, box)
    warm = np.exp(-np.clip(box - .78, 0, 1) * 9)[..., None] * np.array([.55, .13, .03])
    colour = fire * (1 - lip[..., None]) + (soot + warm) * lip[..., None]
    bars = np.zeros_like(u)
    for k in range(1, 6):
        bars = np.maximum(bars, ss(.017, .013, np.abs(u - (.11 + .78 * k / 6))))
    bars = np.maximum(bars, ss(.022, .017, np.abs(v - .5))) * (1 - lip)
    iron = np.dstack([.20 + .5 * heat, .07 + .10 * heat, .045 + .02 * heat]) * (.75 + .4 * n)[..., None]
    colour = colour * (1 - bars[..., None]) + iron * bars[..., None]
    height = blur(np.maximum(lip, bars * .8), 2)
    maps("chimhot1", colour, height, .55 + .3 * n, np.maximum(lip, bars) * .5, 5)


# ---- painted signs: the races' emblems as enamelled steel plates with a screwed frame ----------------------------------------
def sign(k):
    size = 1024; name = f"logo{k}_b"; a = read(name, size)[..., :3]; u, v = grid(size)
    # Its shapes stay; the enlargement's soft edges are pulled tight.
    soft = blur(a, 2); a = np.clip(a + (a - blur(a, 5)) * .9, 0, 1) * .55 + np.clip(soft + (soft - blur(soft, 7)) * 1.2, 0, 1) * .45
    scratch, grime = wear(size, 20 + k); n = noise(size, 5, 40 + k, 6); edge = 1 - np.minimum.reduce([u, v, 1 - u, 1 - v]) / .5
    frame = ss(.945, .951, edge); chip = ss(.76, .80, noise(size, 22, 60 + k, 4) + .20 * ss(.80, .95, edge))
    steel = (.34 + .22 * n)[..., None] * np.array([1., .97, .93])
    colour = a * (.80 + .22 * n)[..., None] * (1 - .38 * grime * n)[..., None]
    colour = colour * (1 - .55 * ss(.86, .95, edge) * (1 - frame) * (.4 + n))[..., None]
    bare = np.clip(np.maximum(scratch * .65, chip * (1 - frame)), 0, 1)[..., None]; colour = colour * (1 - bare) + steel * bare
    frame3 = frame[..., None]; colour = colour * (1 - frame3) + (.20 + .16 * n + .30 * scratch)[..., None] * np.array([1., .97, .94]) * frame3
    height = frame * 1. - chip * .18 - scratch * .10; metal = np.maximum(frame * .75, bare[..., 0] * .8)
    for x in (.06, .94):
        for y in (.06, .94):
            d = np.hypot(u - x, v - y); head = ss(.021, .018, d); slot = head * ss(.0035, .0022, np.abs((u - x) * .8 + (v - y) * .6))
            colour = colour * (1 - .7 * ss(.034, .02, d) * (1 - head))[..., None]
            colour = colour * (1 - head[..., None]) + (.50 + .16 * n - .4 * slot)[..., None] * head[..., None]; metal = np.maximum(metal, head * .85)
            height = height * (1 - head) + (1.1 * np.sqrt(np.clip(1 - (d / .022) ** 2, 0, 1)) - .5 * slot) * head
    maps(name, colour, blur(height, 1), .36 + .28 * n + .2 * grime - .1 * metal, metal, 5)


# ---- the military labs' neon panel: tubes behind a red cage (the view pulses them), tiling ------------------------------------
def neon():
    size = 1024; u, v = grid(size); n = noise(size, 5, 71, 6); scratch, grime = wear(size, 72)
    rows = 4; y = (v * rows) % 1; tube = ss(.30, .27, np.abs(y - .5)); round_ = np.sqrt(np.clip(1 - (np.abs(y - .5) / .30) ** 2, 0, 1))
    clamp = ss(.030, .026, np.abs((u * 4) % 1 - .5) / 4)
    plate = np.array([.50, .055, .05]) * (.72 + .5 * n)[..., None]; plate = plate * (1 - .5 * grime * n)[..., None] * (1 - .6 * ss(.42, .30, np.abs(y - .5)) * (1 - tube))[..., None]
    bare = (scratch * .6)[..., None]; plate = plate * (1 - bare) + np.array([.46, .44, .43]) * bare
    glassy = np.array([.98, .30, .24]) * (.45 + .55 * round_ ** 2)[..., None] + np.array([.0, .45, .42]) * (round_ ** 14)[..., None]
    colour = plate * (1 - tube[..., None]) + glassy * tube[..., None]
    steel = (.24 + .14 * n)[..., None] * np.array([1., .97, .94]) * (.7 + .5 * round_[..., None]); hold = clamp * ss(.36, .33, np.abs(y - .5))
    colour = colour * (1 - hold[..., None]) + steel * hold[..., None]
    height = np.maximum(round_ * tube, hold * (round_ + .15)); metal = np.maximum(hold * .8, bare[..., 0] * (1 - tube))
    maps("mltoz1_b", colour, blur(height, 2), np.where(tube > .5, .22, .45 + .25 * n), metal * 1., 9)


# ---- frames round the labs' screens: black steel with the red rim it had ------------------------------------------------------
def casing(name, rim):
    size = 512; u, v = grid(size); n = noise(size, 5, 81, 6); scratch, grime = wear(size, 82); edge = np.minimum.reduce([u, v, 1 - u, 1 - v])
    dark = (.085 + .06 * n + .28 * scratch)[..., None] * np.array([1., .98, .97]); colour = dark; metal = .55 + .3 * scratch; height = np.zeros_like(u)
    if rim:
        red = ss(.040, .036, edge); paint = np.array([.60, .06, .05]) * (.65 + .55 * n)[..., None]; bare = scratch[..., None] * .7
        colour = dark * (1 - red[..., None]) + (paint * (1 - bare) + .45 * bare) * red[..., None]; metal = metal * (1 - red) + scratch * .7 * red; height = red * .8
        height = height - ss(.006, .002, np.abs(edge - .10)) * .5
        colour = colour * (1 - .7 * ss(.006, .002, np.abs(edge - .10)))[..., None]
    maps(name, colour, blur(height, 1), .38 + .3 * n + .15 * grime, metal, 5)


# ---- lightning round the bee bombs: a white core that branches, violet round it, tiling both ways ------------------------------
def lightning():
    size = 512; rng = np.random.default_rng(12); core = np.zeros((size, size), np.float32)

    def bolt(x, y, x1, y1, rough, power, wrap):
        k = 7; p = np.array([[x, y], [x1, y1]], np.float32); jag = rough
        for _ in range(k):
            mid = (p[:-1] + p[1:]) / 2 + rng.normal(0, 1, (len(p) - 1, 2)) * jag; q = np.empty((len(p) * 2 - 1, 2), np.float32); q[::2] = p; q[1::2] = mid; p = q; jag *= .54
        for a, b in zip(p[:-1], p[1:]):
            for t in np.linspace(0, 1, 9):
                c = (a + (b - a) * t) * size; i, j = int(c[1]) % size, int(c[0]) % size; core[i, j] = max(core[i, j], power)
        return p

    main = bolt(0, .27, 1, .27 + .0, .075, 1., True); second = bolt(0, .74, 1, .74, .06, .75, True)
    for p, w in ((main, .6), (second, .42)):
        for _ in range(6):
            s = p[rng.integers(8, len(p) - 8)]; bolt(*s, s[0] + rng.normal(0, .16), s[1] + rng.choice([-1, 1]) * (.10 + rng.random() * .16), .028, w * (.5 + .5 * rng.random()), False)
    thin, mid, far = blur(core, 1), blur(core, 5), blur(core, 18); thin, mid, far = thin / thin.max(), mid / mid.max(), far / far.max()
    white = np.clip(thin * 2.4, 0, 1); glow = np.clip(white + mid * .85 + far * .30, 0, 1)
    colour = np.array([.62, .22, .95]) * (1 - white[..., None]) + np.array([.95, .97, 1.]) * white[..., None]
    write("elec2_bt", np.dstack([colour, glow]))


# ---- the energy fields of home and joust: threads of current over a cold haze, denser along the old picture's band ------------
def field():
    size = 512; rng = np.random.default_rng(31); core = np.zeros((size, size), np.float32); u, v = grid(size)
    for k in range(34):
        a = rng.random() * 2 * np.pi; m = np.array([rng.random(), rng.random()]); d = np.array([np.cos(a), np.sin(a)]) * (.18 + .34 * rng.random())
        p = np.array([m - d, m + d]); jag = .10
        for _ in range(7):
            q = np.empty((len(p) * 2 - 1, 2)); q[::2] = p; q[1::2] = (p[:-1] + p[1:]) / 2 + rng.normal(0, 1, (len(p) - 1, 2)) * jag; p = q; jag *= .52
        t = np.linspace(0, len(p) - 1, 1600); i = np.minimum(t.astype(int), len(p) - 2); w = p[i] + (p[i + 1] - p[i]) * (t - i)[:, None]
        fade = np.sin(np.linspace(0, np.pi, 1600)) ** .5 * (.35 + .65 * rng.random()); c = (w * size).astype(int) % size
        np.maximum.at(core, (c[:, 1], c[:, 0]), fade)
    thin, mid, far = (blur(core, r) for r in (1, 5, 20)); thin, mid, far = thin / thin.max(), mid / mid.max(), far / far.max(); haze = noise(size, 4, 33, 5)
    white = np.clip(thin * 1.9, 0, 1); alpha = np.clip(white + mid * .7 + far * .28 * (.4 + haze) + ss(.5, .85, haze) * .16, 0, 1)
    tint = ss(.35, .7, noise(size, 3, 35, 3))[..., None]; cold = np.array([.10, .62, 1.]) * (1 - tint) + np.array([.52, .28, 1.]) * tint
    colour = cold * (1 - white[..., None]) + np.array([.90, .98, 1.]) * white[..., None]
    for planet in ("home", "joust"):
        write(f"planet/{planet}/texture4/lec00_bt", np.dstack([colour, alpha]))


# ---- the poison mist over 1o1's craters: soft banks instead of green worms ----------------------------------------------------
def fog():
    size = 512; a, b, c = noise(size, 3, 41, 6), noise(size, 5, 42, 5), noise(size, 9, 43, 4); bank = ss(.30, .72, a * .6 + b * .4)
    colour = np.array([.58, .74, .42]) * (1 - bank[..., None]) + np.array([.86, .97, .74]) * bank[..., None]
    write("planet/1o1/texture4/foggy_bt", np.dstack([colour * (.90 + .2 * c)[..., None], .30 + .70 * bank * (.75 + .4 * c)]))


JOBS = {"field": field, "fog": fog, "mach_b": eyes, "flar2_bt": flare, "scrn1": screens, "chimhot1": chimney, "mltoz1_b": neon, "elec2_bt": lightning,
        "chim1": lambda: casing("chim1", True), "beeds_b": lambda: casing("beeds_b", False), **{f"logo{k}_b": (lambda k=k: sign(k)) for k in (1, 2, 3, 4)}}

if __name__ == "__main__":
    only = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[1] == "--only" else list(JOBS)
    for name in only:
        JOBS[name](); print(name)
