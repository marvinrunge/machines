def sub(f, L):
    s = open(f, encoding="utf8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(f, "w", encoding="utf8").write(s)
sub("rumpf/modell.py", [
 ('RG(1.30, 1.36, .88, .82, 1.72, 1.22, 2.08, .98), RG(2.25, 1.24, .92, .74, 1.74, 1.22, 2.08, 1.02), RG(2.98, .88, .84, .50, 1.50, 1.02, 1.74, .92), RG(3.64, .34, .60, .12, .88, .76, 1.08, .62)]',
  'RG(1.30, 1.36, .94, .78, 1.84, 1.24, 2.12, 1.06), RG(2.25, 1.24, 1.02, .70, 1.94, 1.26, 2.16, 1.16), RG(2.98, .90, 1.04, .46, 1.80, 1.10, 1.86, 1.12), RG(3.62, .36, .90, .08, 1.32, .82, 1.16, .88)]'),
 ('.95, 3.92), .055, "yellow", inset=.008, wh=.014, low=False)', '.95, 3.92), .075, "yellow", inset=.008, wh=.014)'),
 ('B.Frame((0, 0, 3.64)', 'B.Frame((0, 0, 3.62)'),
 ('(.90, .74, .26, .10)), (2.50, .15, (.98, .76, .24, .02)), (3.02, .10, (.94, .74, .26, .06))', '(.86, .72, .28, .14)), (2.50, .15, (.95, .76, .24, .05)), (3.02, .10, (.92, .74, .26, .08))'),
 ('(.95, .76, .24, .05)), (3.44, .27, (1.02, .78, .22, -.02)), (4.16, .13, (.86, .74, .26, .14))', '(.92, .75, .25, .08)), (3.44, .27, (.98, .77, .23, .02)), (4.16, .13, (.84, .72, .28, .16))'),
 ('-.24, .24, -.30, .24, 5, h=.045', '-.24, .24, -.34, .12, 4, h=.045'),
 ('q = P(2, .45, 4.45); n = fr(2, .45, 4.45).n; p = [(-1.12, 2.80, 1.98), (-2.55, 3.10, 2.75), q + n * 1.35 + V((-.15, .25, .55)), q - n * .10]; h_ = hose(k, p, .205, .268, 11, "gun", n=9)',
  'q = P(2, .45, 4.40); n = fr(2, .45, 4.40).n; p = [(-1.02, 2.66, 2.08), (-1.95, 3.15, 3.35), q + n * 1.30 + V((-.10, .25, .45)), q - n * .10]; h_ = hose(k, p, .212, .250, 24, "gun")'),
 ('((0., .05, .335), (.94, 1., .335))', '((0., .06, .330), (.94, 1., .330))'),
 ('from tteile import rimmed, hose', 'from tteile import rimmed\nsys.path.insert(0, W + "hand-harvester"); from hteile import hose'),
])
sub("bein/modell.py", [('(.80, .70), (1, .40)], 6, s)', '(.80, .70), (1, .40)], 6, s, .070, ylow=True)'),
 ('shell(k, b, 2, (5, 0, 1), .050, "yellow", .10, .55, inset=.012, wh=.014, low=False)', 'shell(k, b, 2, (5, 0, 1), .050, "yellow", .12, .58, inset=.012, wh=.014)')])
sub("wrumpf/modell.py", [('sys.path.insert(0, W + "hand-thresher"); from tteile import hose\n', ''), ('from hteile import Hull', 'from hteile import Hull, hose'), ('h_ = hose(k, p, .088, .118, 11, "gun", n=8)', 'h_ = hose(k, p, .098, .118, 20, "gun", n=8, m=9)')])
sub("hteile.py", [('rim=.10, h=.070, low=True):', 'rim=.10, h=.085, low=True, ylow=False):'), ('y_, "yellow", wh=.008, low=False)', 'y_, "yellow", wh=.008, low=ylow)'), ('y_ + .055, "black"', 'y_ + .030, "black"'), ('(X(f - q), -.02), (X(f + q), -.02)', '(X(f - q), .02), (X(f + q), .02)'),
 ('"""What the legs', '"""What the legs')])
s = open("hteile.py", encoding="utf8").read(); s = s.replace('from mathutils import Vector as V\n', 'import math, sys\nfrom mathutils import Vector as V\n').replace('from turm_teile import at, wrap\n', 'from turm_teile import at, wrap, W\nsys.path.insert(0, W + "hand-thresher"); from tteile import curve3\n') + '''

def hose(k, p, r0, r1, ribs, mat, n=10, m=14, nh=28):
    """a finely ribbed hose along the curve p (four points): a smooth tube in the game's mesh, the ribs in its maps"""
    M = 200; Q = [curve3(p, i / M) for i in range(M + 1)]; S = [0.]
    for a, b in zip(Q, Q[1:]): S.append(S[-1] + (b - a).length)
    def at_(f): d = f * S[-1]; i = min(max(next((i for i, s in enumerate(S) if s >= d), M), 1), M); return Q[i - 1].lerp(Q[i], (d - S[i - 1]) / (S[i] - S[i - 1])), (Q[i] - Q[i - 1]).normalized()
    side = ((V(p[3]) - V(p[0])).cross(V(p[1]) - V(p[0]))).normalized()
    def rings(L, n):
        o = []
        for f, r in L: c, d = at_(f); u = (side - d * side.dot(d)).normalized(); w = d.cross(u); o.append([c + (u * math.cos(2 * math.pi * (i + .5) / n) + w * math.sin(2 * math.pi * (i + .5) / n)) * r for i in range(n)])
        return o
    kw = dict(cap0=False, cap1=False); k.loft(rings([(i / m, r1) for i in range(m + 1)], n), mat, high=False, **kw)
    k.loft(rings([((q + v) / ribs, r) for q in range(ribs) for v, r in ((.0, r0), (.12, r0), (.26, r1), (.74, r1), (.88, r0))] + [(1, r0)], nh), mat, low=False, wh=.003, soft=lambda a, b: True, **kw); return at_
'''
open("hteile.py", "w", encoding="utf8").write(s)
