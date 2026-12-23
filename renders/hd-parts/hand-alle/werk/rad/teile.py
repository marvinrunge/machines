"""Details several hand-modelled machines share (baukasten.py's Kit k, a Frame F with unit axes a, b)."""
import math
from mathutils import Vector
import baukasten as B


def hazard(k, a, b, c, d, th=.055, share=.52):
    """warning plate: inner edge a-b, outer edge d-c (a-d and b-c the sides); steel, its outer part striped on both faces"""
    a, b, c, d = (Vector(p) for p in (a, b, c, d)); a, b = a + (a - d).normalized() * .09, b + (b - c).normalized() * .09; n = ((b - a).cross(d - a) + (c - b).cross(a - b) * 0).normalized() * th / 2
    k.loft([[a - n, b - n, c - n, d - n], [a + n, b + n, c + n, d + n]], "steel", wh=.018); a1, b1 = d.lerp(a, share), c.lerp(b, share); m = n * 1.35; i = .03
    p = [a1.lerp(b1, i), b1.lerp(a1, i), c.lerp(d, i).lerp(b1, i), d.lerp(c, i).lerp(a1, i)]; k.loft([[q - m for q in p], [q + m for q in p]], "stripe", wh=.008, low=False)


def fan(k, F, a, b, r, h=.10, blades=12, n=20, sx=1.):
    """a round intake: steel ring, dark hole, spokes and hub; sx stretches it along b"""
    P = lambda q, h_: [F(a + math.cos(2 * math.pi * i / n) * q, b + math.sin(2 * math.pi * i / n) * q * sx, h_) for i in range(n)]
    k.loft([P(r, -.02), P(r, h * .7), P(r * .94, h), P(r * .80, h), P(r * .78, h * .35)], "steel", cap0=False, cap1=False, wh=.012); k.loft([P(r * .82, 0), P(r * .82, h * .36)], "hole", cap0=False, wh=.004)
    for i in range(blades):
        t = 2 * math.pi * i / blades; d = .10; q = [(math.cos(t - d) * r * .2, math.sin(t - d) * r * .2), (math.cos(t - d * .6) * r * .79, math.sin(t - d * .6) * r * .79), (math.cos(t + d * .6) * r * .79, math.sin(t + d * .6) * r * .79), (math.cos(t + d) * r * .2, math.sin(t + d) * r * .2)]
        k.plate(F, [(a + x, b + y * sx) for x, y in q], h * .75, "gun", h0=h * .3, low=False, wh=.01)
    k.loft([P(r * .26, 0), P(r * .24, h * .95)], "steel", cap0=False, low=False, wh=.02)


def grille(k, F, a, b, r, bars=6, h=.09, n=20, sx=1.):
    """a round intake with bars across"""
    P = lambda q, h_: [F(a + math.cos(2 * math.pi * i / n) * q, b + math.sin(2 * math.pi * i / n) * q * sx, h_) for i in range(n)]
    k.loft([P(r, -.02), P(r, h * .7), P(r * .95, h), P(r * .83, h), P(r * .81, h * .3)], "steel", cap0=False, cap1=False, wh=.012); k.loft([P(r * .85, 0), P(r * .85, h * .32)], "hole", cap0=False, wh=.004)
    for i in range(bars):
        y = (-1 + 2 * (i + .5) / bars) * .82; w = math.sqrt(max(0, .82 ** 2 - y * y)) * r; k.plate(F, [(a - w, b + (y - .065) * r * sx), (a + w, b + (y - .065) * r * sx), (a + w, b + (y + .075) * r * sx), (a - w, b + (y + .075) * r * sx)], h * .85, "steel", h0=0, low=False, wh=.012)


def slats(k, F, a0, a1, b0, b1, n, h=.12, mat="gun", field="hole", low=False, frame=None, w=.12):
    """a field of slats that lean; frame: material of a border around it"""
    k.rect(F, a0, a1, b0, b1, .03, field, h0=-.02, wh=.004); p = (b1 - b0) / n
    for i in range(n):
        b = b0 + p * i; q = [F(a0, b + p * .10, h), F(a1, b + p * .10, h), F(a1, b + p * .72, h * .35), F(a0, b + p * .72, h * .35)]; m = F.n * h * .35; k.loft([[v - m for v in q], q], mat, wh=min(.02, p * .1), low=low)
    if frame:
        for x0, x1, y0, y1 in ((a0 - w, a1 + w, b0 - w, b0), (a0 - w, a1 + w, b1, b1 + w), (a0 - w, a0, b0 - w, b1 + w), (a1, a1 + w, b0 - w, b1 + w)): k.rect(F, x0, x1, y0, y1, h * 1.25, frame, h0=-.02, taper=w * .15, wh=.02)


def lamp(k, F, a0, a1, b0, b1, h=.10, frame="gun", w=.09):
    if frame: k.rect(F, a0 - w, a1 + w, b0 - w, b1 + w, h * .7, frame, h0=-.02, cut=w * .7, wh=.02)
    k.rect(F, a0, a1, b0, b1, h, "lamp", h0=0, cut=min(a1 - a0, b1 - b0) * .15, wh=.02, low=not frame)


def flap2(k, a, b, c, d, th=.06, cut=.50):
    """flap in two parts: inner edge a-b, outer edge d-c; above a dark plate with bolts, a step, below it the striped one"""
    a, b, c, d = (Vector(p) for p in (a, b, c, d)); n = ((b - a).cross(d - a)).normalized() * th / 2; e = (a - d + b - c).normalized() * .06; e0, e1 = a.lerp(d, cut), b.lerp(c, cut)
    def slab(p, h, mat, **kw): k.loft([[q - n * h for q in p], [q + n * h for q in p]], mat, **kw)
    def inner(p, i): m = sum(p, Vector()) / 4; return [q + (m - q).normalized() * i for q in p]
    slab([a + e, b + e, e1, e0], 1.25, "black", wh=.016); g = (d - a).normalized() * .035; g1 = (c - b).normalized() * .035; slab([e0, e1, e1 + g1, e0 + g], .7, "gun", wh=.004); low = [e0 + g, e1 + g1, c, d]; slab(low, .85, "steel", wh=.016); slab(inner(low, .045), 1.15, "stripe", wh=.008, low=False)
    q = inner([a + e, b + e, e1, e0], .13)
    for p in q:
        for s in (1, -1): k.tube(p + n * s * 1.1, p + n * s * 1.95, .030, "steel", n=6, r2=.026, low=False, wh=.005)
