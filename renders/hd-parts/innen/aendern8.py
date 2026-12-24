I = "C:/Projekte/machines/renders/hd-parts/innen/"
f = I + "kit/alles/modell.py"; s = open(f, encoding="utf8").read()
neu = '''def schmelze(k):
    """the smelters' furnace: its wall at x = 0 (7 wide, 7.4 high), the mouth, the hexagon collar, the hood wheel over it, the two pale props; and the ribbed wall beside it, 3.6 wide"""
    k.group("ofen", mirror=True); F = WALL; a, u, o = 1.12, 2.22, 4.09; r = lambda y0, y1, z0, z1: [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]; W = 3.52; flat = lambda G, q, mat="black", share=1.: leib(k, [G(y, z) for y, z in q], G.n, mat, share=share); mouth = Frame((-1.3, 0, 0), (0, 1, 0), UP, (1, 0, 0))
    flat(F, r(-.1, W, -.03, u)); flat(F, r(-.1, W, o, 7.42)); flat(F, r(a, W, u, o)); flat(mouth, r(-.1, a, u, o), "hole")
    for q, n in (([(0, a, u), (-1.3, a, u), (-1.3, a, o), (0, a, o)], (0, -1, 0)), ([(0, -.1, u), (0, a, u), (-1.3, a, u), (-1.3, -.1, u)], UP), ([(0, -.1, o), (0, a, o), (-1.3, a, o), (-1.3, -.1, o)], DOWN)): leib(k, [V(p) for p in q], n, "gun", share=.8)
    for i in range(4): z = u + .23 + i * .45; k.rect(mouth, -.98, .98, z - .13, z + .16, .06, "lamp", cut=.06, low=False, wh=.03, h0=.0)      # the glow behind the bars
    sechs = lambda x, z, r, t=0.: [V((x, r * math.sin(math.tau * (i + t) / 6), z + r * math.cos(math.tau * (i + t) / 6))) for i in range(6)]
    k.loft([sechs(0, 3.16, 2.03), sechs(.50, 3.16, 1.96), sechs(.59, 3.16, 1.86), sechs(.59, 3.16, 1.36), sechs(.02, 3.16, 1.26)], "gun", cap0=False, cap1=False, wh=.04)      # the collar
    X = Frame((.59, 0, 3.16), (0, 1, 0), UP, (1, 0, 0))
    for i in range(6): w = math.tau * (i + .5) / 6; bolt(k, X, 1.40 * math.sin(w), 1.40 * math.cos(w), .07, 0)
    k.loft([sechs(.50, 5.14, 1.98, .5), sechs(1.13, 5.14, 1.98, .5), sechs(1.22, 5.14, 1.86, .5), sechs(1.22, 5.14, .92, .5), sechs(.96, 5.14, .84, .5)], "gun", cap0=True, cap1=False, wh=.04); k.loft([sechs(.8, 5.14, .85, .5), sechs(.97, 5.14, .85, .5)], "black", cap0=False, hide=range(6), wh=.01)      # the wheel
    X = Frame((1.22, 0, 5.14), (0, 1, 0), UP, (1, 0, 0))
    for i in range(6): w = math.tau * i / 6; c, s = math.sin(w), math.cos(w); G = Frame(X(1.38 * c, 1.38 * s), (0, s, -c), (0, c, s), (1, 0, 0)); k.rect(G, -.42, .42, -.20, .20, .035, "gun", cut=.08, **FERN); k.rect(G, -.30, .30, -.05, .05, .045, "hole", low=False, wh=.01)
    for i in range(5): b = -.5 + i * .25; k.rect(Frame((.97, 0, 5.14), (0, 1, 0), UP, (1, 0, 0)), -.62 + abs(b) * .3, .62 - abs(b) * .3, b - .07, b + .06, .06, "steel", low=False, wh=.02)
    for y0, y1, z0, z1 in ((-1.55, 1.55, .3, 1.15), (1.65, 3.4, .3, 2.05), (2.12, 3.4, 2.2, 4.1), (2.12, 3.4, 4.2, 7.3), (-2.0, 2.0, 6.75, 7.32)): k.rect(F, y0, y1, z0, z1, .06, "gun", cut=.10, low=False, wh=.03); bolt(k, F, y1 - .22, z1 - .22, .05, .06); bolt(k, F, y1 - .22, z0 + .22, .05, .06)
    for z in (4.55, 5.15, 5.75, 6.35): k.rect(F, 2.45, 3.1, z, z + .28, .10, "gun", cut=.06, low=False, wh=.02)
    k.rect(F, 1.95, 3.35, 2.75, 3.55, .10, "steel", cut=.08, low=False, wh=.02); k.rect(F, 2.1, 3.2, 2.9, 3.4, .12, "black", cut=.05, low=False, wh=.02)
    k.fine = .8; k.tube((.46, 1.05, -1.72), (.46, 1.05, 8.72), .24, "steel", n=6, cap0=False, cap1=False, wh=.03)      # a prop
    for z in (.35, 2.4, 5.0, 7.0): k.tube((.46, 1.05, z - .09), (.46, 1.05, z + .09), .27, "gun", n=6, low=False, wh=.02)
    k.fine = 1.; k.group("rippwand"); flat(F, r(-1.8, 1.8, -.03, 7.42), "gun"); k.rect(F, -1.8, 1.8, -.03, .30, .10, "gun", h0=-.02, hide=(1, 3), wh=.03); k.rect(F, -1.8, 1.8, 7.05, 7.42, .10, "gun", h0=-.02, hide=(1, 3), wh=.03)
    for i in range(7): y = -1.5 + i * .5; k.tube((.02, y, .5), (.02, y, 6.85), .15, "gun" if i % 3 else "black", n=16, low=False, wh=.02); i % 2 and k.rect(F, y - .22, y + .22, 2.6 + .5 * (i % 4), 3.0 + .5 * (i % 4), .20, "gun", cut=.05, low=False, wh=.02)


def build(k):'''
assert s.count("def build(k):") == 1; s = s.replace("def build(k):", neu).replace("tor_und_schilder(k)\n\n\nmain", "tor_und_schilder(k); schmelze(k)\n\n\nmain"); assert s.count("schmelze(k)") == 2; open(f, "w", encoding="utf8").write(s)

f = I + "zimmer.py"; s = open(f, encoding="utf8").read(); s += '''

def facette(k, pts, out, rows=(0, 1), cols=(-99, 99), mats="extra", body="black", share=1., h=.06, bolts=.07, gap=.07, low=False):
    """a flat piece of a vault: corners pts (the first two its foot), plates in the maps; rows: shares of its height, cols: places along its foot from the foot's middle"""
    q = [V(p) for p in pts]; n = (q[1] - q[0]).cross(q[2] - q[0]).normalized(); n = n if n.dot(V(out)) > 0 else -n; leib(k, q, n, body, share=share); u = (q[1] - q[0]).normalized(); v = n.cross(u); v = v if v.dot(q[2] - q[0]) > 0 else -v
    G = Frame((q[0] + q[1]) / 2, u, v, n); poly = [((p - G.o).dot(u), (p - G.o).dot(v)) for p in q]; b1 = max(p[1] for p in poly); f = k.fine; k.fine = share; platten(k, G, poly, list(cols), [b1 * r for r in rows], mats, h=h, bolts=bolts, gap=gap, low=low); k.fine = f; return G


def grat(k, pts, out, w=.18, h=.16, mat="gun", rund=False):
    """a rib along a line of points, standing out towards out (one vector, or one for each point)"""
    P_ = [V(p) for p in pts]; R = []
    for i, p in enumerate(P_):
        d = ((P_[i + 1] if i + 1 < len(P_) else p) - (P_[i - 1] if i else p)).normalized(); o = V(out[i] if isinstance(out[0], (tuple, list, V)) else out); o = (o - d * o.dot(d)).normalized(); s = d.cross(o); R.append([p - s * w - o * .06, p - s * w * .7 + o * h, p + s * w * .7 + o * h, p + s * w - o * .06])
    k.loft(R, mat, cap0=False, cap1=False, hide=[4 * i + 3 for i in range(len(R) - 1)], wh=.03)
'''; open(f, "w", encoding="utf8").write(s)

f = I + "setz.py"; s = open(f, encoding="utf8").read(); a = "scale=(1, 1, 1), schnitt=(), neig=0.):"; assert a in s; s = s.replace(a, "scale=(1, 1, 1), schnitt=(), neig=0., matrix=None):").replace("tilted about y first\"\"\"", "tilted about y first; matrix: 3x3, takes the piece's own space to the room's, instead of all others but at\"\"\"")
a = '    for c in schnitt: z = schneiden(z, *c)\n    L.append'; assert a in s; s = s.replace(a, '    if matrix is not None: z = np.load(ORT[piece] + group + ".npz"); A = np.array(matrix, float); n = z["n"] @ np.linalg.inv(A); z = {"p": z["p"] @ A.T + np.array(at, float), "n": n / np.linalg.norm(n, axis=1, keepdims=True), "uv": z["uv"]}\n' + a); open(f, "w", encoding="utf8").write(s)
