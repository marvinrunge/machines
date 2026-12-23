"""The weapons' light has its own colour: rewrites emission.png and the lamps in fest.png after every lack step (lack.py knows amber only)."""
import sys, zlib, struct, numpy as np
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-alle/werk/rad"); import zutaten as Z
H = "C:/Projekte/machines/renders/hd-parts/hand-overseer/"; X = "C:/Projekte/machines/renders/hd-parts/hand-alle/stufe/"; ss = Z.ss


def read(f):
    """a picture written by zutaten.png"""
    b = open(f, "rb").read(); i = 8; d = b""
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]; t = b[i + 4:i + 8]; c = b[i + 8:i + 8 + n]; i += 12 + n
        if t == b"IHDR": w, h, _, ct = struct.unpack(">2I2B", c[:10])
        if t == b"IDAT": d += c
    ch = {2: 3, 6: 4}[ct]; r = np.frombuffer(zlib.decompress(d), np.uint8).reshape(h, 1 + w * ch); assert (r[:, 0] == 2).all(), "other filter"
    return ((np.cumsum(r[:, 1:].astype(np.uint32), 0) & 255) / 255.).reshape(h, w, ch)[::-1].copy()


def go(t, tex, colour, dark):
    z = np.load(H + t + "/bau/karten.npz"); I = z["id"]; P = z["p"].astype(np.float32); s = I.shape[0]; L = I == 6; e = np.zeros((s, s, 3), np.float32); e[L] = colour(P[L]) * (.70 + .30 * z["ao"][L].astype(np.float32))[:, None]
    for _ in range(4):      # a little past the border, for the smaller levels
        h = e.max(-1) > 0; n = sum(np.roll(e, d, a) for a in (0, 1) for d in (1, -1)); c = sum(np.roll(h, d, a) * 1 for a in (0, 1) for d in (1, -1)); g = ~h & (c > 0) & (I < 0); e[g] = n[g] / c[g][:, None]
    Z.png(X + tex + "/emission.png", e); f = read(X + tex + "/fest.png"); o = (np.abs(f - (.40, .13, .01)).max(-1) < .06) | (np.abs(f - np.array(dark)).max(-1) < .01); f[o] = dark; Z.png(X + tex + "/fest.png", f); print(tex, "lamp", round(float(L.mean()), 3), "fest", int(o.sum()))


def puls(p):
    """blue; white in the middle of the groove, in the barrel's lower windows and in the heart of the mouth"""
    x, y, z = p.T; b, w = np.array((.13, .42, 1.)), np.array((.80, .93, 1.)); m = 1 - ss(.012, .040, np.abs(z)); groove = (np.abs(z) < .0465) & ((x < .1) | (np.abs(x - 1.14) < .004) | (np.abs(y) > .16)); rec = ~groove; m = np.where(rec, np.where(z < 0, .80, .06), m)
    mouth = rec & (x > 1.96); m = np.where(mouth, 1 - ss(.05, .24, np.sqrt((y * 1.7) ** 2 + z ** 2)) * .85, m); return b + (w - b) * m[:, None]


def gruen(p):
    r = np.sqrt(p[:, 1] ** 2 + p[:, 2] ** 2); m = np.where((r < .14) & (p[:, 0] > .98), 1 - ss(.02, .12, r), .0); a, w = np.array((.20, 1., .06)), np.array((.80, 1., .62)); return a + (w - a) * m[:, None]


go("puls", "administrator-2-overseer-pulse-hand", puls, (.03, .10, .28)); go("super", "administrator-2-overseer-supercharge-hand", gruen, (.05, .22, .03))
