"""One-off: the trial's flaps in two parts (dark metal above, warning stripes below), light bands in the dark metal, stray lamp spot gone."""
R = "C:/Projekte/machines/renders/hd-parts/"
rd = lambda f: open(R + f, encoding="utf8").read()
def wr(f, t): open(R + f, "w", encoding="utf8", newline="\n").write(t)
def one(t, a, b): assert t.count(a) == 1, (t.count(a), a[:100]); return t.replace(a, b)
t = rd("rad/teile.py")
if "def flap2" not in t: wr("rad/teile.py", t.rstrip("\n") + '''


def flap2(k, a, b, c, d, th=.06, cut=.50):
    """flap in two parts: inner edge a-b, outer edge d-c; above a dark plate with bolts, a step, below it the striped one"""
    a, b, c, d = (Vector(p) for p in (a, b, c, d)); n = ((b - a).cross(d - a)).normalized() * th / 2; e = (a - d + b - c).normalized() * .06; e0, e1 = a.lerp(d, cut), b.lerp(c, cut)
    def slab(p, h, mat, **kw): k.loft([[q - n * h for q in p], [q + n * h for q in p]], mat, **kw)
    def inner(p, i): m = sum(p, Vector()) / 4; return [q + (m - q).normalized() * i for q in p]
    slab([a + e, b + e, e1, e0], 1.25, "black", wh=.016); g = (d - a).normalized() * .035; g1 = (c - b).normalized() * .035; slab([e0, e1, e1 + g1, e0 + g], .7, "gun", wh=.004); low = [e0 + g, e1 + g1, c, d]; slab(low, .85, "steel", wh=.016); slab(inner(low, .045), 1.15, "stripe", wh=.008, low=False)
    q = inner([a + e, b + e, e1, e0], .13)
    for p in q:
        for s in (1, -1): k.tube(p + n * s * 1.1, p + n * s * 1.95, .030, "steel", n=6, r2=.026, low=False, wh=.005)
''')
f = "c5duese/bau/modell.py"; t = rd(f); t = one(t, "T.hazard(k, *q, th=.06, share=.86)", "T.flap2(k, *q)"); t = one(t, "k.stripe = ((1, 1, 1), .27)", "k.stripe = ((1, 1, 1), .36)")
t = one(t, "T.grille(k, Fr, 1.53, -.56,", "T.grille(k, Fr, 1.53, -.59,"); t = one(t, "-.235, -.165, .10, \"lamp\"", "-.215, -.145, .10, \"lamp\""); wr(f, t)
t = rd("rad/baukasten.py")
t = one(t, "mix(sheen, np.array(black[0]) * 1.5, .45);", "mix(sheen, np.array(black[0]) * 1.5, .45); band = g * ss(.45, .98, np.sin((P @ np.array([.8, .45, 1.5], np.float32)) * 2.1 + n1 * 2.4)) * (.6 + .4 * noise(7, 13, (1, 1, .12))) * (1 - cav); mix(band, np.array(black[0]) * 1.95, .60);")
wr("rad/baukasten.py", t)
