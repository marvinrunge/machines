"""The Commander 5's own finish: bare dark metal, half gloss paint, bright bolts, the original's warm yellow (measured), lamps dark until they glow.
The game reads every map's roughness about 1.7 times as high (ClassicAssets.MeshyRoughness), hence the low numbers."""
FINISH = dict(black=((.35, .337, .342), .29, .72, 1.5), rim=.9, floor=.21, wear=1.15, glow=(1., .43, .02), look={
    "red": ((.66, .150, .125), .35, .15), "yellow": ((.93, .655, .235), .37, .12), "stripe": ((.90, .66, .12), .39, .10), "steel": ((.62, .61, .59), .21, .85), "gun": ((.31, .30, .305), .29, .75), "lamp": ((.40, .13, .01), .3, 0)})
