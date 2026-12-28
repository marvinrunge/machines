R="C:/Projekte/machines/renders/hd-parts/"
def f(p, *ab):
    s=open(R+p).read()
    for a,b in ab: assert s.count(a)==1,(p,s.count(a),a); s=s.replace(a,b)
    open(R+p,"w").write(s)
f("techboy3/bau/modell.py", ('[(-.24, .0), (.24, .0), (.05, 1.02), (-.05, 1.02)], .035, "red", h0=-.09', '[(-.24, .0), (.24, .0), (.05, 1.02), (-.05, 1.02)], .085, "red", h0=-.09'), ("(.17, .07)], r=.018, h=.045)", "(.17, .07)], r=.018, h=.095)"))
f("kasten/bau/modell.py", ("((1, 1, 0), .19)", "((1, 1, .7), .19)"))
f("geo2/bau/modell.py", ("P[1:].mean(0) * .93 + P[0] * .07", "P[1:].mean(0) * .82 + P[0] * .18"))
f("geo3/bau/modell.py", ("[(.04, s * .50, .06), (-.22, s * .84, -.58)", "[(-.18, s * .50, .02), (-.28, s * .84, -.58)"))
f("rad/spaeher.py", ("clip=[((0, 0, 1), P[2].z + .055, P[1].z - .03)]", "clip=[((0, 0, 1), min(P[1].z, P[2].z) + .055, max(P[1].z, P[2].z) - .03)]"),
  ('"stripe", h=.032, inset=.0,', '"stripe", h=.032, inset=.0, low=False,'), ('"lamp", h=.030, inset=.0,', '"lamp", h=.030, inset=.0, low=False,'),
  ("(.04, .56, .0), (.07, .94, -.22), (.04, .55, -.08)]", "(.04, .56, .0), (.07, .90, -.20)]"), ('k = B.Kit(NAME, OUT); piv', 'k = B.Kit(NAME, OUT); k.stripe = ((0, 1, .6), .085); piv'))
