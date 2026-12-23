"""The weapons' light has its own colour: rewrites emission.png and the lamps in fest.png and albedo after every lack step (lack.py knows amber only)."""
import sys, os, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"; sys.path[:0] = [H + "hand-alle/werk/rad"]
import zutaten as Z
src = open(H + "hand-alle/werk/hand-overseer/licht.py", encoding="utf8").read(); ns = {}; exec(src[:src.index("def go(")], ns); read = ns["read"]      # its reader for the pictures zutaten.png writes
D = H + "hand-commander/"; X = "C:/Projekte/machines/renders/hd-parts/hand-alle/stufe/"; ss = Z.ss; mixc = lambda a, w, m: np.array(a) + (np.array(w) - np.array(a)) * m[:, None]


def go(t, tex, colour, dark):
    if not os.path.exists(X + tex + "/fest.png"): return print(tex, "not painted yet")
    z = np.load(D + t + "/bau/karten.npz"); I = z["id"]; P = z["p"].astype(np.float32); s = I.shape[0]; L = I == 6; e = np.zeros((s, s, 3), np.float32); e[L] = colour(P[L]) * (.60 + .40 * z["ao"][L].astype(np.float32))[:, None]
    for _ in range(4):      # a little past the border, for the smaller levels
        h = e.max(-1) > 0; n = sum(np.roll(e, d, a) for a in (0, 1) for d in (1, -1)); c = sum(np.roll(h, d, a) * 1 for a in (0, 1) for d in (1, -1)); g = ~h & (c > 0) & (I < 0); e[g] = n[g] / c[g][:, None]
    Z.png(X + tex + "/emission.png", e); f = read(X + tex + "/fest.png"); o = (np.abs(f - (.40, .13, .01)).max(-1) < .06) | (np.abs(f - np.array(dark)).max(-1) < .01); f[o] = dark; Z.png(X + tex + "/fest.png", f); print(tex, "lamp", round(float(L.mean()), 3), "fest", int(o.sum()))


def rot(p):
    """red; orange white in the spear and deep in the furnace"""
    r = np.sqrt(p[:, 1] ** 2 + p[:, 2] ** 2); spear = (r < .175) & (p[:, 0] > .17); m = np.where(spear, .25 + .65 * ss(.45, .95, p[:, 0]), .30 * (1 - ss(.2, .6, r)) * (p[:, 0] < .2)); w = 1 - .45 * ss(.45, .85, p[:, 0]) * ~spear
    return mixc((1., .085, .020), (1., .72, .42), m) * w[:, None]


def gruen(p):
    x, y, z = p.T; tip = x > 1.915; m = np.where(tip, .85 * (1 - ss(.02, .19, np.maximum(np.abs(y), np.abs(z)))), 0) + np.where((x > 1.25) & ~tip & (np.abs(y) < .21), .35 * (1 - ss(.0, .12, np.abs(np.abs(z) - .30))), 0); return mixc((.16, 1., .05), (.82, 1., .62), m)


def blau(p):
    """blue; white in the middle of the groove and in the heart of the mouth. The barrel's lamps lie 60 m further in x while baking only: karten.npz has node space or that shift taken off here"""
    x, y, z = p.T; x = np.where(x > 30, x - 60, x); groove = (np.abs(z) < .09) & ((np.abs(y) > .40) | (np.abs(x) > 1.0) & (x < 1.30)); m = np.where(groove, .9 * (1 - ss(.004, .045, np.abs(z))), .10)
    mouth = (x > 1.60) & (x < 1.80); a = np.sqrt((y / .30) ** 2 + (z / .62) ** 2); star = np.maximum(1 - ss(.05, .85, a), .8 * (1 - ss(.0, .05, np.abs(z))) * (1 - ss(.10, .40, np.abs(y)))); deck = np.abs(z) > .34; m = np.where(mouth, star, np.where(deck & (x < .5) & (x > 0) & (np.abs(y) > .42) & (np.abs(z) < .45), .45, m)); return mixc((.10, .40, 1.), (.85, .95, 1.), m)


go("verrat", "administrator-4-commander-treachery-hand", rot, (.26, .03, .015)); go("super", "administrator-5-commander-supercharge-hand", gruen, (.05, .22, .03)); go("puls", "administrator-5-commander-pulse-hand", blau, (.03, .10, .28))
