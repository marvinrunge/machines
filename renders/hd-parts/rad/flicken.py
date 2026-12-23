import re
def ed(p,L):
    t=open(p,encoding="utf8").read()
    for a,b in L: assert t.count(a)==1,(p,t.count(a),a); t=t.replace(a,b)
    open(p,"w",encoding="utf8",newline="\n").write(t)
ed("rad/baukasten.py",[
 ('"yellow": ((.86, .50, .05), .60, 0)','"yellow": ((.86, .59, .07), .60, 0)'),('"gun": ((.19, .185, .19), .52, .6)','"gun": ((.235, .23, .235), .52, .6)'),
 ('dark = q & ((P @ d[:3].astype(np.float32)) / d[3] % 1 < .5)','along = P @ d[:3].astype(np.float32) if d[0] else np.arctan2(P[..., 1], P[..., 0]) * d[1] + P[..., 2] * d[2]; dark = q & (along / d[3] % 1 < .5)'),
 ('n1, n2, n3 = noise(1.3, 1), noise(6, 2), noise(26, 3)','mid = ss(.05, .9, np.abs(P[..., 1])) * .7 + .3; n1, n2, n3 = noise(1.3, 1), noise(6, 2), noise(26, 3)'),
 ('(.74, .17, .12), .35)','(.74, .17, .12), .35 * mid)'),('(.16, .075, .05), .40 * dirt)','(.16, .075, .05), .40 * dirt * mid)'),('(.17, .105, .07), .45 * dirt)','(.17, .105, .07), .38 * dirt * mid)'),
 ('chip = coat * edge * ss(.50, .58, n3 * .45 + n2 * .55)','chip = coat * edge * ss(.43, .52, n3 * .45 + n2 * .55)')])
ed("carrier1/bau/modell.py",[('k.run(int(A[0]))','k.run(int(A[0]), ext=.07, dist=.13, edge=.026)')])
ed("carrier2/bau/modell.py",[('ext=.08, dist=.18, ao=.6, edge=.03','ext=.13, dist=.24, ao=.6, edge=.045')])
ed("carrier3/bau/modell.py",[('((.7, .7, .8), .34)','((0, 2.0, .8), .3491)'),('ext=.045, dist=.10, ao=.35, edge=.018','ext=.065, dist=.12, ao=.35, edge=.026')])
ed("rad/rad.py",[('bk.cage_extrusion = .022','bk.cage_extrusion = .030')])
