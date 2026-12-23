def sub(f, L):
    s = open(f, encoding="utf8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(f, "w", encoding="utf8").write(s)
sub("wbein/modell.py", [
 ('k.group("shin", mirror=True); L = Limb(SH); r = [L.ring(q[0]) for q in SH]; k.loft(r, "black", cap1=False, wh=.018, fold=1.4)',
  'k.group("shin", mirror=True); L = Limb(SH); r = [L.ring(q[0]) for q in SH]; k.loft(r, "black", cap1=False, wh=.018, fold=1.4, hide=[i * 6 + q for i in (1, 2, 3) for q in (0, 1, 5)])      # under the scales the game\'s mesh has nothing\n    k.mid = V((-1.2, 0, 0)); low = [L.ring(x) for x in (.36, .20, -.42, -1.70, -2.77)]; k.skin([[a[m], a[n], b[n], b[m]] for a, b in zip(low, low[1:]) for m, n in ((5, 0), (0, 1), (1, 2))], .040, "red", inset=0, high=False)'),
 ('        a, b = R_[0], R_[-1]; k.skin([[R_[q][m], R_[q][n], R_[q + 1][n], R_[q + 1][m]] for q in range(len(R_) - 1) for m, n in ((5, 0), (0, 1), (1, 2))], .040, "red", inset=0, high=False)\n', ''),
])
sub("wleib/modell.py", [('for t in (.62, .82)]', 'for t in (.70,)]'), ('(1.32, 1.57, 1.82, 2.05)', '(1.38, 1.65, 1.92)'),
 ('for x, f in ((-.10, 1.12), (.06, 1.16), (.16, 1.10), (.16, .98), (.02, .94))]', 'for x, f in (((-.10, 1.14), (.15, 1.14), (.15, .96)) if lo else ((-.10, 1.12), (.06, 1.16), (.16, 1.10), (.16, .98), (.02, .94)))]')])
