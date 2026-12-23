D = "C:/Projekte/machines/renders/hd-parts/hand-overseer/"


def ed(f, *p):
    s = open(D + f, encoding="utf8").read()
    for a, b in p: assert s.count(a) == 1, (f, s.count(a), a[:80]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf8", newline="\n").write(s)


s = open(D + "gemein.py", encoding="utf8").read()
if "def flame" not in s: open(D + "gemein.py", "a", encoding="utf8", newline="\n").write('''

def flame(k, P, s, up, f=1., h=.060):
    """two yellow tongues on the red plate over the outline P (its first edge the inner one, from below upwards), growing out of the yellow field below"""
    c = sum(P, V((0, 0, 0))) / len(P); u = ((P[1] + P[2]) / 2 - (P[0] + P[3]) / 2).normalized(); n = (P[1] - P[0]).cross(P[3] - P[0]).normalized(); v = n.cross(u); v = v if v.z > 0 else -v; F = B.Frame(c, u, v, up)
    k.plate(F, [(a * f, b * f) for a, b in M.curve([(-.58, -.25), (-.56, .05), (-.24, .23), (-.34, -.02), (-.01, .09), (-.10, -.17), (.14, -.25), (-.20, -.25)], 6)], h, "yellow", h0=.02, low=False, wh=.004)
''')
ed("rumpf2/modell.py",
   ("V((.63, 1.81, .84))", "V((.63, 1.81, .92))"), ("V((-.15, 1.94, .75))", "V((-.15, 1.94, .90))"),
   ("        S([[b(.46, .30)", "        flame(k, [m(p, s) for p in (f(.64, .30), G.lerp(E, .16), E.lerp(G, .08), f(.64, .89))], s, (1, s * .34, 0))\n        S([[b(.46, .30)"),
   ('''            Q([[g(a0, b0, .10), g(a0, b0, .52), g(a1, b1, .52), g(a1, b1, .10)]], .045, "red", inset=.012, wh=.014); Q([[g(a0, b0, .56), b0, b1, g(a1, b1, .56)]], .030, "gun", inset=.012, wh=.012)
            Q([[g(a1, b1, .10), g(a1, b1, .95), g(a2, b1, .10)], [g(a2, b1, .10), g(a1, b1, .95), g(t, b1, .10)]], .040, "red", inset=.012, wh=.014)''',
    '''            a, c1, c2, c3, e = g(a0, b0, .06), g(a1, b1, .08), g(a2, b1, .08), g(t, b1, .10), g(a0, b1, .97); Q([[a, e, c1], [c1, e, c2], [c2, e, c3]], .045, "red", inset=.012, wh=.014)      # one red plate from the jaw to the crown, a dark one below
            Q([[g(a0, b0, .10), b0, b1]], .030, "gun", inset=.014, wh=.012)'''))
ed("rumpf3/modell.py",
   ("R = [H(.70, .52, 1.06, -.45), H(.86, .62, 1.46, .10), H(.88, .63, 1.50, .78), H(.78, .57, 1.00, 1.41)]; k.loft(R,", "R = [H(.70, .52, 1.12, -.45), H(.86, .64, 1.38, .10), H(.88, .66, 1.42, .78), H(.70, .56, 1.25, 1.41)]; R[3][2].z = R[3][5].z = 1.20; k.loft(R,"),
   ('''            k.skin([[g(c(2), c(3), .02), g(c(3), c(2), .02), g(c(3, 2), c(2, 2), .02), g(c(2, 2), c(3, 2), .02)], [g(c(2), c(3), .02), g(c(3), c(2), .02), g(y(2, .20), y(3, .20), .02)]], .055, "red", inset=.016, wh=.018)''',
    '''            q0, q1, q2 = g(c(2), c(3), .02), c(3), g(y(2, .22), y(3, .22), .02); e0, e1 = c(3, 2), g(c(2, 2), c(3, 2), .02); t0 = V((0, s * R[3][1].y, R[3][1].z)); k.skin([[q0, q1, e0, e1], [q0, q1, q2], [q1, t0, e0]], .055, "red", inset=.016, wh=.018)'''),
   ('''            k.skin([[g(c(0), c(1), .08)''', '''            if x > 0: flame(k, [c(1), c(1, 2), c(2, 2), c(2)], s, (1, s, 0), 1.18)
            k.skin([[g(c(0), c(1), .08)'''),
   ("(.86, 1.41, .15, .10, (.78, .62))", "(.86, 1.335, .19, .12, (.29, .95))"), ("(0, s * 1.48, .44)", "(0, s * 1.40, .44)"),
   ("((1.36, .98), (1.45, .98), (1.48, .93))], \"steel\"", "((1.36, .98), (1.45, .98), (1.48, .93))], \"gun\""),
   ("(x * .78, 1.41), (x, 0, .1)", "(x * .70, 1.41), (x, 0, .1)"),
   ('''        Q([[g(a0, b0, .08), g(a0, b0, .55), g(a1, b1, .08)], [g(a0, b0, .55), g(a1, b1, .55), g(a1, b1, .08)]], .045, "red", inset=.010, wh=.014); Q([[g(u, c0, .10), g(u, c0, .60), g(t, c1, .60), g(t, c1, .10)]], .045, "red", inset=.012, wh=.014)
        Q([[g(a0, b0, .60), b0, g(a1, b1, .60)], [b0, b1, g(a1, b1, .60)]], .030, "gun", inset=.010, wh=.012); Q([[g(u, c0, .65), c0, c1, g(t, c1, .65)]], .030, "gun", inset=.012, wh=.012); Q([[g(a1, b1, .10), g(b1, a1, .03), g(b1, t, .03)], [g(a1, b1, .10), g(b1, t, .03), g(t, b1, .10)]], .035, "gun", inset=.012, wh=.012)''',
    '''        Q([[g(a0, b0, .06), g(a0, b1, .97), g(a1, b1, .08)]], .045, "red", inset=.012, wh=.014); Q([[g(u, c0, .06), g(u, c1, .97), g(t, c1, .08)]], .045, "red", inset=.012, wh=.014)
        Q([[g(a0, b0, .10), b0, b1]], .030, "gun", inset=.014, wh=.012); Q([[g(u, c0, .10), c0, c1]], .030, "gun", inset=.014, wh=.012); Q([[g(a1, b1, .10), g(b1, a1, .03), g(b1, t, .03)], [g(a1, b1, .10), g(b1, t, .03), g(t, b1, .10)]], .035, "gun", inset=.012, wh=.012)'''))
s = open(D + "bein/modell.py", encoding="utf8").read().replace('"black", wl=.014, wh=.022', '"black", wh=.022').replace('"black", wl=.010, wh=.016', '"black", wh=.016').replace("n=12, cap0=False, cap1=False", "n=10, cap0=False, cap1=False").replace('.135, "gun", n=12', '.135, "gun", n=10')
s = s.replace('.062, "gun", n=16, wh=.010)', '.062, "gun", n=16, low=False, wh=.010)').replace('.058, "gun", cut=.04, wh=.010)', '.058, "gun", cut=.04, low=False, wh=.010)').replace('.052, "gun", wh=.010)', '.052, "gun", low=False, wh=.010)'); open(D + "bein/modell.py", "w", encoding="utf8", newline="\n").write(s)
ed("puls/modell.py",
   ("k.loft([q(.012, x), q(0, x + .014), q(0, x + w - .014), q(.012, x + w)]", "k.loft([q(0, x), q(0, x + w)]"),
   ("for i in range(7): x = .62 + i * .180; k.loft([Q(.80, x), Q(1.0, x), Q(1.05, x + .02), Q(1.05, x + .065), Q(1.0, x + .085), Q(.80, x + .085)]", "for i in range(7): x = .62 + i * .180; k.loft([Q(.80, x), Q(1.05, x), Q(1.05, x + .085), Q(.80, x + .085)]"),
   ("k.loft([Q(.80, 1.88), Q(1.10, 1.88), Q(1.16, 1.91), Q(1.16, 2.08), Q(1.08, 2.12), Q(.90, 2.12), Q(.84, 2.04)]", "k.loft([Q(.80, 1.90), Q(1.12, 1.90), Q(1.17, 1.93), Q(1.17, 1.975), Q(1.09, 1.985), Q(1.09, 2.005), Q(1.17, 2.015), Q(1.17, 2.07), Q(1.09, 2.12), Q(.90, 2.12), Q(.84, 2.04)]"))
ed("super/modell.py",
   ("k.loft([O(.85, x0), O(.97, x0), O(1.0, x0 + .015), O(1.0, x1 - .015), O(.97, x1), O(.85, x1)]", "k.loft([O(.85, x0), O(1.0, x0), O(1.0, x1), O(.85, x1)]"),
   ("((.845, .82), (.895, .70), (.945, .58)): k.loft([O(f - .1, x - .02), O(f, x), O(f - .015, x + .030), O(f - .1, x + .034)]", "((.845, .82), (.895, .70), (.945, .58)): k.loft([O(f, x), O(f - .015, x + .030), O(f - .1, x + .034)]"),
   ('O(.40 + e, x + .04)], "gun", cap0=False, cap1=False, wh=.008)', 'O(.40 + e, x + .04)], "gun", cap0=False, cap1=False, low=False, wh=.008)'),
   ('.185, .085, "gun", n=16, wh=.010)', '.185, .085, "gun", n=16, low=s > 0, wh=.010)'), ("ringx(q, x, n=12)", "ringx(q, x, n=10)"))
ed("licht.py", ("rec = (np.abs(y) < .1535) & (np.abs(z) < .26);", "groove = (np.abs(z) < .0465) & ((x < .1) | (np.abs(x - 1.14) < .004) | (np.abs(y) > .16)); rec = ~groove;"))
