"""One-off: the game dulls every map's gloss, so the trial's maps go smoother; wide, broken bright edges; lamps orange; brow without its notch."""
R = "C:/Projekte/machines/renders/hd-parts/"
rd = lambda f: open(R + f, encoding="utf8").read()
def wr(f, t): open(R + f, "w", encoding="utf8", newline="\n").write(t)
def one(t, a, b): assert t.count(a) == 1, (t.count(a), a[:100]); return t.replace(a, b)
t = rd("rad/baukasten.py")
t = one(t, 'if kind == "id": bk.margin = 10', 'bk.margin = 2 if kind == "id" else 10      # a wide margin of ids would run into the neighbour\'s')
t = one(t, "        ed_ = g * ss(", '''        if rim: br = g * ss(.03, .16, Ed) * ss(.36, .56, n2 * .35 + n3 * .35 + n1 * .3); mix(br, (.72, .695, .68), .95); sheen = g * ss(.42, .80, noise(2.2, 12, (1, 1, .35))); mix(sheen, np.array(black[0]) * 1.5, .45); rough = np.where(br > .4, floor, rough)
        ed_ = g * ss(''')
t = one(t, '    mix(is_("steel", "gun") * edge,', '''    if rim: mix(is_("steel", "gun") * ss(.03, .16, Ed), (.80, .78, .75), .8); mix(coat * (~is_("black")) * ss(.05, .20, Ed) * ss(.42, .56, n2 * .3 + n3 * .4 + n1 * .3), (.62, .60, .58), .92)
    mix(is_("steel", "gun") * edge,''')
wr("rad/baukasten.py", t)
wr("rad/c5_farbe.py", '''"""The Commander 5's own finish: bare dark metal, half gloss paint, bright bolts, the original's warm yellow (measured), lamps dark until they glow.
The game reads every map's roughness about 1.7 times as high (ClassicAssets.MeshyRoughness), hence the low numbers."""
FINISH = dict(black=((.37, .355, .36), .12, .88, 1.5), rim=.9, floor=.08, wear=1.15, glow=(1., .43, .02), look={
    "red": ((.66, .150, .125), .24, .25), "yellow": ((.93, .655, .235), .26, .20), "stripe": ((.90, .66, .12), .30, .15), "steel": ((.66, .65, .63), .08, .92), "gun": ((.33, .32, .325), .14, .88), "lamp": ((.40, .13, .01), .3, 0)})
''')
f = "c5rumpf/bau/modell.py"; t = rd(f); t = one(t, "J(.41), J(.93), (1.34, .96)])", "J(.41), J(1.0)])"); t = one(t, "(1.83, .92), (1.55, 1.04), J(.93)])", "(1.83, .90), J(1.0)])"); t = one(t, "ao=.40, edge=.024", "ao=.40, edge=.045"); wr(f, t)
f = "c5duese/bau/modell.py"; t = rd(f); t = one(t, "ao=.42, edge=.028", "ao=.42, edge=.050"); wr(f, t)
t = rd("rad/c5_kern.py"); t = one(t, 'p["emissionEnergy"] = 3.2', 'p["emissionEnergy"] = 2.0'); wr("rad/c5_kern.py", t)
t = rd("rad/c5_lauf.sh"); t = one(t, '&& bash rad/modell.sh 2048 c5rumpf', '&& { bash rad/modell.sh 2048 c5rumpf & bash rad/modell.sh 2048 c5duese & wait; }')
t = one(t, 'git -C', '"$B" -b --factory-startup --python-exit-code 1 -P rad/nahbild.py -- $P/z-nah.png 1000 "0,.25,.55,.35;0,.58,.55,.42" $P/c5Hd-5-35_25.png $P/c5ZweiE-5-35_25.png 2>&1 | grep Error\ngit -C'); wr("rad/c5_lauf.sh", t)
