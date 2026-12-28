"""licht_an.py [sheet ...]: switches lamps on in finished emission maps, by the pieces' own uvs (no bake needed; user 2026-12-24: more light from the real lamps). Colours sRGB; the shader takes g <= .9 r and b <= .9 g (linear) for a race's own lamp colour, so warm white keeps clear of it."""
import sys, os, numpy as np
sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/rad", "C:/Projekte/machines/renders/hd-parts/bau-teile", "C:/Projekte/machines/renders/hd-parts/innen"]
from pnglesen import lesen
import zutaten
I = "C:/Projekte/machines/renders/hd-parts/innen/"; T = "C:/Projekte/machines/classic/meshy/textures/"; KUEHL, WARM = np.array([.84, .95, 1.]), np.array([1., .972, .875])


def karte(npz, wahl, s=2048):
    """where the chosen triangles (corners 3x3, normal) lie on the sheet, and the place in the piece's space of every texel"""
    z = np.load(I + npz); p = z["p"].reshape(-1, 3, 3); n = z["n"].reshape(-1, 3, 3).mean(1); u = z["uv"].reshape(-1, 3, 2) * s; m = np.zeros((s, s), bool); O = np.zeros((s, s, 3), np.float32); c = 0
    for q, k, t in zip(p, n, u):
        if not wahl(q, k): continue
        c += 1; a, b = np.floor(t.min(0)).astype(int) - 1, np.ceil(t.max(0)).astype(int) + 1; X, Y = np.meshgrid(np.arange(max(a[0], 0), min(b[0], s)), np.arange(max(a[1], 0), min(b[1], s))); A = np.array([t[1] - t[0], t[2] - t[0]]).T
        if abs(np.linalg.det(A)) < 1e-9: continue
        w = (np.stack([X + .5, Y + .5], -1) - t[0]) @ np.linalg.inv(A).T; ok = (w.min(-1) > -.01) & (w.sum(-1) < 1.01); m[Y[ok], X[ok]] = True; O[Y[ok], X[ok]] = q[0] + w[ok] @ (q[1:] - q[0])
    print("RESULT", npz, "triangles", c, "texels", int(m.sum())); return m, O


def srgb(hell, farbe): return farbe * (hell / ((farbe ** 2.2) @ np.array([.2126, .7152, .0722]))) ** (1 / 2.2)      # the colour at this linear luminance


def an(e, m, farbe, hell, schwelle=.02):
    """the texels in m that glow a little already shine with linear luminance hell"""
    v = e.max(-1); w = m & (v > schwelle); v = np.where(w, v / np.percentile(v[w], 95), 0).clip(0, 1); e[w] = (srgb(hell, farbe).clip(0, 1) * v[..., None])[w]; print("RESULT lit texels", int(w.sum()))


def kit():
    f = T + "interior-kit-hand/emission.png"; e = lesen(f)[..., :3].copy(); m, _ = karte("kit/alles/bau/decke_b.npz", lambda q, n: n[2] < -.9); an(e, m, KUEHL, .5)
    m, O = karte("kit/alles/bau/kuppel.npz", lambda q, n: q[:, 2].max() < -.2 and q[:, 2].min() < -.45); r = np.hypot(O[..., 0], O[..., 1]); z_ = O[..., 2]; e[m] = np.where((z_ < -.495)[..., None], srgb(.6, KUEHL), srgb(.018, KUEHL))[m].clip(0, 1); zutaten.png(f, e[::-1])


def lampen():
    f = T + "interior-lamps-hand/emission.png"; e = lesen(f)[..., :3].copy(); s = len(e)
    for g, c in (("leuchte_k", KUEHL), ("leuchte_w", WARM)): m, _ = karte(f"leuchten/alles/bau/{g}.npz", lambda q, n: np.ptp(q[:, 0]) < 1e-4 and abs(q[:, 0].mean() - .09) < .02, s); an(e, m, c, .6)
    zutaten.png(f, e[::-1])


def labor():
    """civilian lab 1: the light slots in the ceiling, those in the side walls weaker; the cream plates of the back slope and the step's edge as dark as their neighbours"""
    d = T + "hardware-lab-1-civilian-interior-hand/"; f = d + "emission.png"; e = lesen(f)[..., :3].copy(); m, O = karte("lab-1-civilian/raum/bau/vorn.npz", lambda q, n: n[2] < -.95); an(e, m & (O[..., 0] > 2.7) & (O[..., 0] < 5.4), KUEHL, .6)
    m, O = karte("lab-1-civilian/raum/bau/vorn.npz", lambda q, n: abs(n[1]) > .95); an(e, m & (O[..., 0] > 2.3) & (O[..., 0] < 6.0), KUEHL, .30); zutaten.png(f, e[::-1])
    a, P = karte("lab-1-civilian/raum/bau/schraege.npz", lambda q, n: True); a &= (np.abs(P[..., 1]) > 2.2) & (np.abs(P[..., 1]) < 5.0); b, _ = karte("lab-1-civilian/raum/bau/vorn.npz", lambda q, n: n[0] < -.6 and -.7 < n[2] < -.2 and q[:, 2].min() > 6.1); m = a | b
    c, P = karte("lab-1-civilian/raum/bau/schraege.npz", lambda q, n: True); c &= np.abs(P[..., 1]) < 2.1; L = lesen(d + "lack.png").copy(); print("RESULT shade slope", L[a].mean(0), "edge", L[b].mean(0), "neighbours", L[c].mean(0)); M = lesen(d + "maske.png"); print("RESULT mask", M[a].mean(0), M[b].mean(0), M[c].mean(0))
    if "zeig" not in sys.argv: L = lesen(I + "lichtprobe/lab1/lack.png").copy(); L[m, 1] *= .55; zutaten.png(d + "lack.png", L[::-1])


def himmel():
    """civilian lab 3: the skylight's panes"""
    f = T + "hardware-lab-3-interior-hand/emission.png"; e = lesen(f)[..., :3].copy(); m, O = karte("lab-3-civilian/raum/bau/kern.npz", lambda q, n: n[2] < -.95 and q[:, 2].min() > 10); v = e[m].max(-1); print("RESULT before", np.percentile(v, [5, 25, 50, 75, 95]).round(3)); an(e, m, KUEHL, .35); zutaten.png(f, e[::-1])


for g in sys.argv[1:]:
    if g in ("kit", "lampen", "labor", "himmel"): globals()[g]()
