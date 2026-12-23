"""Armoured boxes under weapon mounts on the other machines, in the Sarge's box's look (user 2026-12-23: "bei kleineren Waffen gerne einen extra Kasten, sonst schweben die so"), and the closed cores of the two heavy bolters. anbau.py puts them on. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-sarge")
from skit import *


def ring(x, y, c, z): return [V((a, b, z)) for a, b in ((x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c), (-x + c, -y), (x - c, -y), (x, -y + c))]


def side(k, F, w, z0, z1, mat, slots=0, low=True):
    """a bolted plate on a box's side, with slots in it"""
    k.plate(F, [(-w, z0), (w, z0), (w, z1), (-w, z1)], .035, mat, taper=.010, wh=.012, low=low); k.bolts(F, [(s * (w - .06), z0 + .06) for s in (-1, 1)] + [(s * (w - .06), z1 - .06) for s in (-1, 1)], r=.028, h=.052)
    for i in range(slots): x = (i - (slots - 1) / 2) * .15; k.plate(F, [(x - .034, z0 + .07), (x + .034, z0 + .07), (x + .034, z1 - .07), (x - .034, z1 - .07)], .040, "hole", h0=.02, low=False, wh=.004)


def box(k, x, y, z0, z1, c=.14, top=.07, up=True, plates=True, slots=5, red="red", yellow="yellow", cap=True):
    """an eight-cornered box about the origin; up: the closed end is the upper one"""
    k.mid = V((0, 0, (z0 + z1) / 2)); e, m = (z1, z1 - top) if up else (z0, z0 + top); r = [ring(x, y, c, z0 if up else z1), ring(x, y, c, m), ring(x - top, y - top, c - top * .3, e)]; k.loft(r, "gun", cap0=False, cap1=cap, wh=.02, fold=0)
    lo, hi = sorted((r[0][0].z, m)); lo, hi = lo + .05, hi - .035
    for s in (-1, 1):
        side(k, B.Frame((0, s * y, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)), x - c - .03, lo, hi, red, slots, low=plates); side(k, B.Frame((s * x, 0, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0)), y - c - .03, lo, hi, yellow, 0, low=False)


def lid(k, z, x, y):
    """what shows of the box's top without a weapon: a steel plate, a yellow ring, a closed lock"""
    F = B.Frame((0, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.plate(F, [(-x + .1, -y), (x - .1, -y), (x, -y + .1), (x, y - .1), (x - .1, y), (-x + .1, y), (-x, y - .1), (-x, -y + .1)], .022, "steel", low=False, wh=.012); r = min(x, y) * .62
    hoop(k, F, 0, 0, r * .86, r, .040, "yellow", h0=0, n=48, low=False, wh=.005); disc(k, F, 0, 0, r * .80, .055, "gun", h0=0, n=48, low=False, wh=.012); k.rect(B.Frame(F(0, 0, .055), F.u, F.v, F.n), -r * .45, r * .45, -.045, .045, .012, "hole", h0=-.01, low=False, wh=.005)
    k.bolts(F, [(a * (x - .13), b * (y - .13)) for a in (-1, 1) for b in (-1, 1)], r=.045, h=.055)


def core(k, x0, x1, y, z0, z1):
    """a heavy bolter's breech block between its foot and its barrel; at home it is hidden in the shoulder's drum"""
    X, Z = (x0 + x1) / 2, (z0 + z1) / 2; k.mid = V((X, 0, Z)); c = .09; g = lambda a, i: [V((a, q, Z + w)) for q, w in ((y - i, z1 - Z - c - i), (y - c - i, z1 - Z - i), (-y + c + i, z1 - Z - i), (-y + i, z1 - Z - c - i), (-y + i, z0 - Z + c + i), (-y + c + i, z0 - Z + i), (y - c - i, z0 - Z + i), (y - i, z0 - Z + c + i))]
    k.loft([g(x0, 0), g(x1, 0)], "gun", wh=.02, fold=0); w, h = (x1 - x0) / 2, (z1 - z0) / 2
    for s in (-1, 1):
        F = B.Frame((X, s * y, Z), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.plate(F, [(-w + .07, -h + c + .02), (w - .07, -h + c + .02), (w - .07, h - c - .02), (-w + .07, h - c - .02)], .028, "steel", taper=.010, low=False, wh=.012); k.bolts(F, [(a * (w - .13), b * (h - c - .08)) for a in (-1, 1) for b in (-1, 1)], r=.026, h=.045)
        for i in range(4): a = (i - 1.5) * w * .32; k.plate(F, [(a - .03, -h * .42), (a + .03, -h * .42), (a + .03, h * .42), (a - .03, h * .42)], .033, "hole", h0=.01, low=False, wh=.004)


def build(k):
    k.group("harvester"); box(k, .86, .56, -.36, .12, up=False, slots=7)      # under a shoulder housing; zero is the housing's underside
    k.group("thresher"); box(k, .74, .43, -.32, .12, c=.12, up=False, slots=6)
    k.group("sockel"); box(k, 1.0, .80, -.40, 0, c=.26, slots=8); F = B.Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.bolts(F, [(a * .78, b * .52) for a in (-1, 1) for b in (-1, 1)], r=.05, h=.04)      # round the Harvester's top seat
    k.group("gorilla"); box(k, .62, .58, .10, .46, c=.18, slots=4, plates=False); lid(k, .46, .48, .44)      # on the collar, in the raised mount's axes
    k.group("kern1"); core(k, -.24, .66, .20, -.60, .36)
    k.group("kern2"); core(k, -.80, .93, .30, -.42, .50)


main("wired-kasten-hand", "hand-sarge/kaesten", build, edge=.028, ao=.32)
