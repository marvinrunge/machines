"""One-off: the Commander 5 trial's colours laid out as on the original (user 2026-12-22)."""
R = "C:/Projekte/machines/renders/hd-parts/"
rd = lambda f: open(R + f, encoding="utf8").read()
def wr(f, t): open(R + f, "w", encoding="utf8", newline="\n").write(t)
def one(t, a, b): assert t.count(a) == 1, (t.count(a), a[:100]); return t.replace(a, b)
def span(t, a, b, new): assert t.count(a) == 1 and t.count(b) == 1, (a, t.count(a), b, t.count(b)); return t[:t.index(a)] + new + t[t.index(b):]
f = "c5rumpf/bau/modell.py"; t = rd(f)
# the machine's right half is the second colour all over, brow, shoulder and back as well
t = one(t, '(1.55, 1.04), J(.93)])], .075, "red"', '(1.55, 1.04), J(.93)])], .075, one'); t = one(t, '(Tq, F4, R0))], .045, "red"', '(Tq, F4, R0))], .045, one')
t = span(t, "    k.plate(Q, [(-.82, .67)", "    box = lambda x, w0", "")
t = one(t, "        Q = plane(m(R1, s), m(R2, s), m(R0, s), (-1, 0, 0)); T.grille", '''        Q = plane(m(R1, s), m(R2, s), m(R0, s), (-1, 0, 0)); k.plate(Q, q([(.02, .67), (.82, .67), (2.38, -.26), (1.45, -.64), (1.02, -.48), (.02, -.48)]), .05, one, wh=.022)
        k.plate(Q, q([(.98, .30), (1.34, .10), (1.44, -.16), (1.30, -.46), (1.24, -.20), (1.08, .02), (.80, .34)]), .066, two, h0=0, low=False, wh=.006); T.grille''')
# helmet: the band runs over front and back, beside it dark with a red strip
t = one(t, '(bk, "red")):      # the band', '(bk, "yellow")):      # the band')
t = one(t, '[w(m(p, s)) for p in (B1, C1, S)]], .045, "red", inset=.012, wh=.02)', '[w(m(p, s)) for p in (B1, C1, S)]], .04, "black", inset=.012, wh=.02); k.plate(F, [(s * .47, .10), (s * .66, .10), (s * .50, .84), (s * .43, .98)], .075, "red", wh=.018); k.panel([w(m(p, s)) for p in (B1, C1, S)], "red", inset=.15, h=.07, wh=.018)')
wr(f, t)
f = "c5duese/bau/modell.py"; t = rd(f)
t = span(t, "    k.skin([[c(1, yi, zt), c(1, yo, zt)", "    k.skin([[c(*p, -1.70)", '''    # front red with an oval grille over a dark swoosh, outside dark (the emblem's place) between red strips, back in the second colour
    k.plate(Fr, [(yi(-.1) + .03, zt), (yo(-.1) - .03, zt), (yo(-1.20) - .03, -1.20), (2.05, -.98), (1.74, -.87), (yi(-.87) + .03, -.87)], .06, "red", wh=.03); k.plate(Fr, [(yo(-1.65) - .03, -1.65), (1.84, -1.65), (1.84, -1.56), (2.10, -1.50), (yo(-1.40) - .03, -1.36)], .06, "red", wh=.022)
    k.plate(Ou, [(-xo(-.1) + .03, zt), (xo(-.1) - .03, zt), (xo(-1.66) - .03, -1.66), (-xo(-1.66) + .03, -1.66)], .04, "black", wh=.03)
    for s in (1, -1): k.plate(Ou, [(s * (xo(-.42) - .06), -.42), (s * (xo(-.42) - .19), -.42), (s * (xo(-1.60) - .22), -1.60), (s * (xo(-1.60) - .06), -1.60)], .07, "red", wh=.018)
    k.plate(Re, [(yi(-.1) + .03, zt), (yo(-.1) - .03, zt), (yo(-1.66) - .03, -1.66), (yi(-1.66) + .03, -1.66)], .05, "yellow", wh=.03)
''')
t = one(t, '.09, "yellow", inset=.018, wh=.028)', '.09, "black", inset=.018, wh=.028)')
t = span(t, "    k.rect(Fr, 1.02, 2.02,", "    T.slats(k, Fr,", '''    T.grille(k, Fr, 1.53, -.56, .50, bars=5, h=.15, sx=.46)
    for i in range(3): k.rect(Fr, 1.36 + i * .14, 1.45 + i * .14, -.235, -.165, .10, "lamp", h0=.02, wh=.01, low=False)
''')
t = one(t, 'T.slats(k, Fr, .90, 1.62, -1.60, -1.00, 5, h=.11, frame="gun", w=.07, low=True)', 'T.slats(k, Fr, .86, 1.70, -1.63, -.96, 6, h=.12, mat="yellow", low=True)')
t = span(t, "    for i in range(5): k.rect(Fr, .96,", "    k.bolts(Fr,", "")
i = t.index("    k.bolts(Fr,"); t = t[:i] + "    k.bolts(Fr, [(.95, -.22), (2.14, -.22), (.92, -.79), (2.32, -1.10), (2.45, -1.90), (.90, -1.90)], r=.028, h=.105)\n" + t[t.index("\n", i) + 1:]
# the flame turns red on the second colour
i = t.index("    k.plate(Re, [(.98, -1.52)"); j = t.index("k.bolts(Re,"); q = t[i:j].replace('"yellow"', '"@"').replace('"red"', '"yellow"').replace('"@"', '"red"'); t = t[:i] + q + t[j:]
wr(f, t)
