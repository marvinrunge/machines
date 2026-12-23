"""One-off: the kit learns folded plates (Kit.skin) and worn bare metal (paint black=), the Commander 5 trial gets fewer, larger plates."""
R = "C:/Projekte/machines/renders/hd-parts/"
rd = lambda f: open(R + f, encoding="utf8").read()
def wr(f, t): open(R + f, "w", encoding="utf8", newline="\n").write(t)
def one(t, a, b): assert t.count(a) == 1, (t.count(a), a[:100]); return t.replace(a, b)
def span(t, a, b, new): assert t.count(a) == 1 and t.count(b) == 1, (a, t.count(a), b, t.count(b)); return t[:t.index(a)] + new + t[t.index(b):]

# ---------------- the kit
t = rd("rad/baukasten.py")
t = one(t, "    def rect(s, fr,", '''    def skin(s, faces, h, mat, inset=.022, h0=-.02, out=None, **kw):
        """one plate folded over several joined faces (3D outlines that share their corners): even thickness h, drawn in by inset along its rim"""
        V, F = [], []
        for f in faces:
            q = []
            for p in f:
                p = Vector(p); i = next((i for i, v in enumerate(V) if (v - p).length < 2e-3), len(V))
                if i == len(V): V.append(p)
                q.append(i)
            F.append(q)
        Ns = []
        for q in F:
            c = sum((V[i] for i in q), Vector()) / len(q); n = Vector()
            for a, b in zip(q, q[1:] + q[:1]): n += (V[a] - c).cross(V[b] - c)
            if n.dot(Vector(out) if out else c - s.mid) < 0: q.reverse(); n = -n
            Ns.append(n.normalized())
        E = {(a, b): k for k, q in enumerate(F) for a, b in zip(q, q[1:] + q[:1])}; rim = [e for e in E if (e[1], e[0]) not in E]; lo, hi = [], []
        for i, v in enumerate(V):
            G = [np.array(Ns[k]) for k, q in enumerate(F) if i in q]; I = [np.array(Ns[E[e]].cross(V[e[1]] - V[e[0]]).normalized()) for e in rim if i in e]
            off = lambda d: Vector(np.linalg.lstsq(np.array(G + I), np.array([d] * len(G) + [inset] * len(I)), rcond=.12)[0]); lo.append(v + off(h0)); hi.append(v + off(h))
        n = len(V); k = len(F); s.solid(lo + hi, [tuple(i + n for i in q) for q in F] + [tuple(reversed(q)) for q in F] + [(a, b, b + n, a + n) for a, b in rim], mat, hide=range(k, 2 * k), **kw)

    def rect(s, fr,''')
t = one(t, "def paint(name, out, wear=1., dirt=1., seed=0):", 'def paint(name, out, wear=1., dirt=1., seed=0, black=None):\n    """black: (colour, roughness, metal, wear) of bare worn metal in place of the black paint"""')
t = one(t, '    fr = os.path.exists(out + "fremd.npz")\n    if fr:', '    if black: q = I == IDS["black"]; col[q] = black[0]; rough[q] = black[1]; metal[q] = black[2]\n    fr = os.path.exists(out + "fremd.npz")\n    if fr:')
t = one(t, "want = np.array(LOOK[n_][0], np.float32)", 'want = np.array(black[0] if black and n_ == "black" else LOOK[n_][0], np.float32)')
t = one(t, '    mix(is_("steel", "gun") * edge,', '''    if black:      # rubbed bright along the edges and in broad patches, scratches, brown where water stands
        g = is_("black") * 1.; rub = g * ss(.50, .72, n1 * .55 + n2 * .45) * (1 - cav); mix(rub, np.array(black[0]) * 1.75, .55 * black[3]); scr = g * ss(.66, .70, noise(5, 9, (1, 1, 14)) * .6 + n3 * .4); mix(scr, (.50, .49, .47), .55 * black[3])
        ed_ = g * ss(.015, .09, Ed) * ss(.30, .50, n2 * .6 + n3 * .4); mix(ed_, (.56, .55, .53), .85 * black[3]); mix(g * ss(.60, .78, st * .6 + cav * .5), (.20, .11, .07), .5); rough = np.where(g > 0, np.clip(rough - .10 * rub - .08 * ed_, .3, 1), rough); metal = np.where(g > 0, np.clip(metal + .2 * ed_, 0, .85), metal)
    mix(is_("steel", "gun") * edge,''')
wr("rad/baukasten.py", t)
BLACK = "B.paint(NAME, OUT, black=((.20, .197, .20), .46, .62, 1.))"

# ---------------- hull
f = "c5rumpf/bau/modell.py"; t = rd(f); wr("c5rumpf/bau/modell-1.py", t); t = one(one(t, 'NAME = "administrator-5-commander-hand"', 'NAME = "administrator-5-commander-hand-2"'), "B.paint(NAME, OUT)", BLACK)
t = span(t, "        # cheek: a plate", "        for i in range(4): k.plate(FB", '''        # cheek and flank: one plate folded round the corner, on it one flame from the eye outwards; above it brow and shoulder in one
        fa = lambda L: [FA(s * a, b) for a, b in L]; fb = lambda L: [FB(s * a, b) for a, b in L]; J = lambda z: (.66 + .3909 * (z + 1.1), z)
        k.skin([fa([(.17, .27), (.28, -.04), (.50, -.40), J(-.40), J(.39), (.92, .45), (.45, .40)]), fb([J(-.40), (1.30, -.47), (1.83, -.04), (1.83, .27), J(.39)])], .045, one, inset=.012, out=(1, 0, 0), wh=.018)
        k.skin([fa([(.20, .34), (.45, .42), (.92, .47), J(.41), J(.93), (1.34, .96)]), fb([J(.41), (1.83, .29), (1.83, .92), (1.55, 1.04), J(.93)])], .075, "red", inset=.012, out=(1, 0, 0), wh=.022)
        T.grille(k, FA, s * .62, .0, .36, bars=5, h=.17, sx=.52)
        k.skin([fa([J(.20), (1.00, .30), (.84, .37), (.97, .21), (1.02, .05), J(-.06)]), fb([J(.20), (1.36, .25), (1.72, .16), (1.50, .10), (1.42, -.04), (1.60, -.16), (1.38, -.18), (1.30, -.36), (1.20, -.22), J(-.06)])], .062, two, inset=0, h0=0, out=(1, 0, 0), low=False, wh=.006)
        k.bolts(FA, q([(.84, -.32)]), r=.022, h=.085); k.bolts(FB, q([(1.72, .36), (1.58, .94), (1.72, .02), (1.30, -.40)]), r=.022, h=.085)
''')
t = span(t, "        # back of the shoulder", "        # the mouth's", '''        # the shoulder's whole top is one folded plate; dark ones below and beside the head; the back is one plate from side to side
        k.skin([[m(p, s) for p in c] for c in ((R0, F4, F3), (R0, F3, R1), (Tq, F4, R0))], .045, "red", inset=.022, wh=.022)
        k.panel([m(p, s) for p in (N, F4, Tq)], "black", inset=.02, h=.03, wh=.015); k.skin([[m(p, s) for p in (R1, F2, F3)], [m(p, s) for p in (R2, R1, F2, F1)]], .03, "black", inset=.025, wh=.015)
        Q = plane(m(R1, s), m(R2, s), m(R0, s), (-1, 0, 0)); T.grille(k, Q, s * .66, -.02, .36, bars=5, h=.17, sx=.52); k.bolts(Q, q([(.82, .52), (1.45, .14), (1.45, -.50), (2.1, -.26), (.40, -.37)]), r=.024, h=.08)
''')
t = one(t, "    box = lambda x, w0", '    k.plate(Q, [(-.82, .67), (.82, .67), (2.38, -.26), (1.45, -.64), (1.02, -.48), (-1.02, -.48), (-1.45, -.64), (-2.38, -.26)], .05, "red", wh=.022)\n    box = lambda x, w0')
t = one(t, '    k.panel([b, m(b, -1), m(d, -1), d], "red", inset=.05, h=.04, bolts=.022, wh=.02); W =', '    e = (-1.22, .12, .26); k.skin([[b, m(b, -1), m(d, -1), d], [b, d, e], [m(p, -1) for p in (b, d, e)]], .04, "red", inset=.022, wh=.022); W =')
t = one(t, '    for s in (1, -1): k.panel([m(p, s) for p in (b, d, (-1.22, .12, .26))], "red", inset=.06, h=.04, bolts=.02, wh=.02)\n', "")
t = span(t, "    for w, mid in", "    for s in (1, -1):\n        # the black buttress", '''    k.mid = Vector((0, 0, .8))
    for w, mid in ((lambda v: v, "yellow"), (bk, "red")):      # the band over the crown and each side of the helmet: one folded plate each
        F = plane(w(B1), w(m(B1, -1)), w(C1), w((1, 0, 0))); lo_ = lambda y: F(y, -.02); ap, top = w((.74, 0, 1.42)), (0, 0, 1.89); C_, A_ = [w(m(C1, s)) for s in (1, -1)], [m(A1, s) for s in (1, -1)]
        k.skin([[lo_(.36), C_[0], ap, C_[1], lo_(-.36)], [ap, C_[0], A_[0], top], [ap, C_[1], A_[1], top]], .055, mid, inset=.012, wh=.022); k.bolts(F, [(a, b) for a in (-.29, .29) for b in (.08, 1.14)], r=.022, h=.085)
        for s in (1, -1): k.skin([[lo_(s * .36), w(m(B1, s)), w(m(C1, s))], [w(m(p, s)) for p in (C1, S, A1)], [w(m(p, s)) for p in (B1, C1, S)]], .045, "red", inset=.012, wh=.02); k.bolts(F, [(s * .70, .10)], r=.022, h=.075)
''')
wr(f, t)

# ---------------- hover box
f = "c5duese/bau/modell.py"; t = rd(f); wr("c5duese/bau/modell-1.py", t); t = one(one(t, 'commander-hand-hv"', 'commander-hand-2-hv"'), "B.paint(NAME, OUT)", BLACK)
t = span(t, "    # front: a big red plate", "    k.rect(Fr, 1.02, 2.02,", '''    # one red plate runs from the front round the outside to the back, one bar in the second colour all the way round the foot
    k.mid = Vector((0, 1.6, -1)); yo = lambda z: 2.252 - .198 * z; yi = lambda z: .8016 + .0396 * z; xo = lambda z: .691 - .2277 * z; c = lambda sx, y, z: (sx * xo(z), y(z), z); zt, zb = -.10, -1.68
    k.skin([[c(1, yi, zt), c(1, yo, zt), c(1, yo, zb), *[Fr(a, b) for a, b in ((1.98, zb), (1.74, -1.54), (1.74, -1.10), (1.50, -.90), (yi(-.90), -.90))]], [c(1, yo, zt), c(-1, yo, zt), c(-1, yo, zb), c(1, yo, zb)], [c(-1, yo, zt), c(-1, yi, zt), c(-1, yi, zb), c(-1, yo, zb)]], .055, "red", inset=.018, wh=.03)
    k.skin([[c(*p, -1.70), c(*q, -1.70), c(*q, -2.05), c(*p, -2.05)] for p, q in (((1, yi), (1, yo)), ((1, yo), (-1, yo)), ((-1, yo), (-1, yi)), ((-1, yi), (1, yi)))], .09, "yellow", inset=.018, wh=.028)
''')
t = one(one(t, "T.slats(k, Fr, .90, 1.62, -1.70, -1.00, 6,", "T.slats(k, Fr, .90, 1.62, -1.60, -1.00, 5,"), "for i in range(6): k.rect(Fr, .96, 1.06, -1.675 + i * .1167, -1.63 + i * .1167,", "for i in range(5): k.rect(Fr, .96, 1.06, -1.575 + i * .12, -1.53 + i * .12,")
t = span(t, "    # back: bars above", "    k.plate(Re, [(.98, -1.52)", "    # back: the flame; the fin stands on the plate\n")
t = span(t, "    # outside: a cap plate", "    T.lamp(k, Ou,", "")
t = one(t, "[(s * .70, -.16), (s * .74, -.16), (s * 1.02, -1.38), (s * .72, -1.38)]", "[(s * .69, -.14), (s * .71, -.14), (s * 1.05, -1.66), (s * .72, -1.66)]")
t = span(t, "    k.plate(In, [(-1.02, -1.44)", "    k.plate(Up,", "    k.bolts(In, [(-.98, -1.90), (.98, -1.90)], r=.028, h=.105)\n")
t = one(t, "[(-.60, 1.42), (.60, 1.42), (.60, 2.16), (-.60, 2.16)]", "[(-.65, 1.41), (.65, 1.41), (.65, 2.20), (-.65, 2.20)]").replace("inset=.06, h=.035", "inset=.025, h=.035").replace('"black", inset=.05', '"black", inset=.025')
wr(f, t)
