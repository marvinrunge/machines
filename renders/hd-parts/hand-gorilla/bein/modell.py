"""The Gorilla's pelvis and leg by hand, right side (y outwards, the left is its mirror): pelvis, thigh, the wedge foot with its arch in front, the toe with yellow chevrons. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-gorilla")
from gteile import *
from turm_teile import ring


def pelvis(k):
    k.group("pelvis", mirror=True); k.mid = V((0, 0, .2)); r = [ring(1.95, 1.02, corner=True), ring(1.80, .40, corner=True), ring(.95, -.55, corner=True), ring(.50, -.92, corner=True)]
    k.loft(r, "black", cap1=True, wh=.04, fold=1.4); wrap(k, at(r[0], r[1], .08), at(r[0], r[1], .98), [6, 7, 0, 1], .08, "gun", inset=.03, wh=.025, low=False)
    for sides in ([7, 0], [3, 4]): wrap(k, at(r[1], r[2], .06), at(r[1], r[2], .92), sides, .09, "red", inset=.04, wh=.03)
    g = lambda q, z: [V((math.cos(2 * math.pi * i / 16) * q, math.sin(2 * math.pi * i / 16) * q, z)) for i in range(16)]
    k.loft([g(1.55, .9), g(1.55, 1.12), g(1.42, 1.18), g(1.34, 1.18), g(1.34, 2.05)], "gun", cap0=False, wh=.02)      # the waist turns on this


def thigh(k):
    k.group("thigh"); k.mid = V((-.1, .9, -1.1)); r = [six(.62, .52, .32, -.36, -.56, -.36, .20, .70), six(-.10, 1.14, .66, -.74, -1.24, -.44, .50, 1.55), six(-1.10, 1.34, .72, -.92, -1.58, -.34, .90, 2.10), six(-2.12, .98, .50, -1.02, -1.46, .28, 1.36, 2.30), six(-2.82, .36, .08, -.86, -1.12, .72, 1.52, 2.10)]
    k.loft(r, "black", cap0=False, wh=.045, fold=1.4)
    wrap(k, at(r[0], r[1], .35), at(r[0], r[1], .97), [5, 0, 1, 2, 3], .06, "gun", inset=.03, wh=.028); wrap(k, at(r[1], r[2], .02), at(r[1], r[2], .94), [5, 0, 1, 2, 3], .10, "red", inset=.03, wh=.03)
    wrap(k, at(r[2], r[3], .46), at(r[2], r[3], .96), [5, 0, 1, 2, 3], .09, "red", inset=.03, wh=.028); wrap(k, at(r[2], r[3], .12), at(r[2], r[3], .36), range(6), .05, "gun", inset=0, wh=.02, low=False)
    G, w0, w1, h = face(r[1], r[2], 0); k.plate(G, [(-.30, -.26), (.30, -.26), (.20, .22), (-.20, .22)], .13, "gun", wh=.02); T.slats(k, G, -.17, .17, -.17, .13, 3, h=.17, mat="steel", low=False)
    G, w0, w1, h = face(r[1], r[2], 1); k.bolts(G, [(s * (w0 - .16), -h * .72) for s in (1, -1)] + [(s * (w1 - .16), h * .66) for s in (1, -1)], r=.055, h=.14)
    k.tube((0, -.72, 0), (0, .45, 0), .60, "steel", n=12, wh=.03)      # the hip, half in the pelvis


def octa(z, xf, xb, y0, y1, c): return [V((x, y, z)) for x, y in ((xf, y0 + c), (xf, y1 - c), (xf - c, y1), (xb + c, y1), (xb, y1 - c), (xb, y0 + c), (xb + c, y0), (xf - c, y0))]


def shin(k):
    k.group("shin"); k.mid = V((-.1, -.1, -1.8)); r = [octa(.16, .52, -.62, -.70, .74, .22), octa(-.34, .92, -1.0, -.92, .94, .26), octa(-3.16, 1.62, -1.84, -1.44, 1.22, .36), octa(-3.25, 1.62, -1.84, -1.44, 1.22, .36)]
    k.loft(r, "black", wh=.045, fold=0); t, b = at(r[1], r[2], .03), at(r[1], r[2], .955); f = lambda a, i, j, q: a[i].lerp(a[j], q); m = lambda q: at(t, b, q)
    # the two halves of the shell, each folded from the middle of the front round the side to the back; in front they leave the original's pointed arch for the toe
    ap = f(m(.38), 0, 1, .5)
    for i0, i1, side, ch, sb, chb in ((1, 0, (1, 2), (2, 3), 3, 4), (0, 1, (0, 7), (7, 6), 6, 5)):
        tm = f(t, 0, 1, .5); k.skin([[tm, t[i0], b[i0], f(b, i0, i1, .06), ap], [t[i0], t[side[1]], b[side[1]], b[i0]], [t[ch[0]], t[ch[1]], b[ch[1]], b[ch[0]]], [t[sb], t[chb], b[chb], b[sb]]], .12, "red", inset=.04, wh=.035)
    k.skin([[t[4], t[5], b[5], b[4]]], .10, "red", inset=.05, wh=.03)
    G, w0, w1, h = face(t, b, 4); vent(k, G, -.52, .52, -.62, .10, 5, h=.10, w=.09, low=False)
    a = at(r[0], r[1], .30), at(r[0], r[1], .92); wrap(k, *a, range(8), .06, "gun", inset=0, wh=.02, low=False)
    for i in (2, 6):
        G, w0, w1, h = face(t, b, i); s = 1 if i == 2 else -1; x = lambda q: q * (1 if G.u.x > 0 else -1)
        T.lamp(k, G, *sorted((x(-.10), x(.14))), -h * .46 - .34, -h * .46, h=.18, w=.07)
        lo, hi = sorted((x(.16), x(1.14))); k.rect(G, lo - .06, hi + .06, h - .82, h - .24, .16, "gun", cut=.08, h0=0, wh=.02, low=False); k.rect(G, lo, hi, h - .76, h - .30, .175, "stripe", h0=0, wh=.01, low=False)
        k.bolts(G, [(x(-1.20), h - .22), (x(-.42), -h + .22), (x(.42), -h + .22)], r=.06, h=.16)
    k.tube((0, -.66, 0), (0, .70, 0), .56, "steel", n=14, wh=.03)      # the knee


def toe(k):
    """the original's wedge: a ridge that falls to a blunt tip, on both slopes yellow chevrons that point forward"""
    k.group("toe", mirror=True); k.mid = V((.4, 0, .3)); S = lambda x, w, z1, w2, z2: [V((x, y, z)) for y, z in ((-w, .02), (w, .02), (w * .97, z1), (w2, z2), (-w2, z2), (-w * .97, z1))]
    r = [S(-.50, 1.12, .34, .20, 1.66), S(.10, 1.12, .32, .20, 1.50), S(1.78, .58, .16, .16, .30)]; k.loft(r, "black", cap0=False, wh=.035, fold=0); a, b = r[1], r[2]
    for s in (1, -1):
        p, q, u, w = (V((x.x, s * x.y, x.z)) for x in (a[2], a[3], b[3], b[2])); n = (q - p).cross(w - p).normalized(); n = np.array(n if n.z > 0 else -n); p, q, u, w = (np.array(x) for x in (p, q, u, w))
        def on(e, f): e, f = e[..., None], f[..., None]; o = (p * (1 - e) + w * e) * (1 - f) + (q * (1 - e) + u * e) * f; return o, np.broadcast_to(n, o.shape)      # the slope is twisted: ground and bars are both draped on it; e: towards the tip, f: up to the ridge
        L = np.linspace(0, 1, 13); sheet(k, lambda U, W: on(-.30 + 1.28 * U, .03 + .94 * W), [0, .5, 1], [0, .5, 1], .06, "black", h0=-.02, fine=(L, L), wh=.01)
        for i in range(5):
            e = -.20 + i * .205; sheet(k, lambda U, W: on(e + .110 * U + .17 * W, .10 + .82 * W), [0, 1], [0, 1], .085, "yellow", h0=0, low=False, fine=(L[::3], L), wh=.008)
    k.loft([[V((x, y, z)) for x, y in ((1.60, -.62), (1.90, -.50), (1.90, .50), (1.60, .62))] for z in (.02, .20)], "steel", wh=.025)


def build(k):
    k.stripe = ((1, 0, .8), .30); pelvis(k); thigh(k); shin(k); toe(k)


main("aggressor-5-ninja-leg-hand", "hand-gorilla/bein", build, edge=.050, ao=.45, ext=.17, dist=.36)
