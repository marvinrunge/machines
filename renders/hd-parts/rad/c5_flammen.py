"""One-off: curved flames and lighter bare metal for the Commander 5 trial."""
R = "C:/Projekte/machines/renders/hd-parts/"
rd = lambda f: open(R + f, encoding="utf8").read()
def wr(f, t): open(R + f, "w", encoding="utf8", newline="\n").write(t)
def one(t, a, b): assert t.count(a) == 1, (t.count(a), a[:100]); return t.replace(a, b)
def line(t, a, new): assert t.count(a) == 1, a; i = t.index(a); return t[:i] + new + t[t.index("\n", i) + 1:]
t = rd("rad/teile_mehr.py")
if "def curve" not in t: wr("rad/teile_mehr.py", t.rstrip("\n") + '''


def curve(path, n=8):
    """closed outline of bent edges: path = [(corner), (control), (corner), (control)...]"""
    o = []
    for i in range(0, len(path), 2):
        a, c, b = path[i], path[i + 1], path[(i + 2) % len(path)]
        for k in range(n): t = k / n; o.append(tuple(a[j] * (1 - t) ** 2 + 2 * c[j] * t * (1 - t) + b[j] * t * t for j in (0, 1)))
    return o
''')
f = "c5rumpf/bau/modell.py"; t = rd(f)
t = line(t, "        k.skin([fa([J(.20)", '''        k.plate(FB, q(M.curve([(1.25, .345), (1.98, .12), (1.30, -.40), (1.60, .04)])), .062, two, h0=0, low=False, wh=.006); k.plate(FA, q(M.curve([(.80, .39), (1.24, .16), (.98, -.32), (1.09, .12)])), .062, two, h0=0, low=False, wh=.006)
''')
t = one(t, "[(.98, .30), (1.34, .10), (1.44, -.16), (1.30, -.46), (1.24, -.20), (1.08, .02), (.80, .34)]", "M.curve([(.88, .46), (1.78, .02), (1.20, -.52), (1.36, .06)])"); t = one(t, "(.20, .197, .20), .46, .62", "(.275, .27, .272), .46, .55"); wr(f, t)
f = "c5duese/bau/modell.py"; t = rd(f); t = one(t, "import baukasten as B, teile as T", "import baukasten as B, teile as T, teile_mehr as M")
t = line(t, "    k.plate(Re, [(.98, -1.52)", '''    k.plate(Re, M.curve([(1.02, -1.50), (.80, -1.10), (1.08, -.66), (1.08, -.98), (1.22, -1.04), (1.16, -.62), (1.50, -.26), (1.38, -.66), (1.50, -.90), (1.58, -.80), (1.62, -.62), (1.86, -1.24), (1.50, -1.54), (1.26, -1.64)]), .064, "red", h0=.02, wh=.006, low=False); k.plate(Re, M.curve([(1.16, -1.44), (1.04, -1.16), (1.36, -.92), (1.30, -1.12), (1.46, -1.40), (1.30, -1.54)]), .076, "yellow", h0=.03, wh=.006, low=False)
''')
i = t.index("    k.plate(Re, [(1.90, -1.50)"); j = t.index("k.bolts(Re,"); t = t[:i] + "    " + t[j:]; t = one(t, "(.20, .197, .20), .46, .62", "(.275, .27, .272), .46, .55"); wr(f, t)
