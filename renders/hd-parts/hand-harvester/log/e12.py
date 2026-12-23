def sub(f, L):
    s = open(f, encoding="utf8").read()
    for a, b in L: assert s.count(a) >= 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(f, "w", encoding="utf8").write(s)
sub("hteile.py", [("low=True, ylow=False):", "low=True, ylow=False, glow=0.):"),
 ("""+ [(X(1), .02)]), y_, "yellow", wh=.008, low=ylow)""", """+ [(X(1), .02)]), y_, "hole" if glow else "yellow", wh=.008, low=ylow)
    if glow:      # an energy field in place of the yellow paint: a dark ground, the light a little smaller on it, a slit in every gap between the ribs
        for i in range(n):
            f0, f1 = (i + .5 - glow / 2) / n, (i + .5 + glow / 2) / n; k.plate(F, L.flat(F, sy, [(X(f0), .10), (X(f1), .10), (X(f1), top(f1) - .07), (X(f0), top(f0) - .07)]), y_ + .012, "lamp", h0=y_ - .01, wh=.004, low=False)""")])
sub("bein/modell.py", [("6, s, .070, ylow=True)", "6, s, .070, ylow=True, glow=.52)")])
sub("wbein/modell.py", [("8, s, .030, rim=.11, h=.042, low=False)", "8, s, .030, rim=.11, h=.042, low=False, glow=.50)")])
sub("rumpf/modell.py", [('.106, "hole", h0=.06, cut=.02, low=False, wh=.004)', '.106, "hole", h0=.06, cut=.02, low=False, wh=.004); k.rect(F, -.33, .13, b - .020, b + .020, .112, "lamp", h0=.08, cut=.012, low=False, wh=.003)')])
sub("wrumpf/modell.py", [('.086, "yellow", h0=.04, low=False, wh=.006)', '.084, "hole", h0=.04, low=False, wh=.006); k.plate(F, [(-.095, -.044), (.092, -.044), (.106, .008), (.068, .044), (-.095, .044)], .089, "lamp", h0=.05, low=False, wh=.004)')])
s = open("setzen.py", encoding="utf8").read()
s = s.replace('part(r("arm"), BODY)', 'part(r("arm"), BODY, glow=G)').replace('part(r("arm"), BODY, flip=True)', 'part(r("arm"), BODY, flip=True, glow=G)').replace('part(r("rumpf"), BODY)', 'part(r("rumpf"), BODY, glow=G)').replace('"shin"), LEG)', '"shin"), LEG, glow=G)').replace('SIZE = {"h": 1.32, "w": 1.}', 'SIZE = {"h": 1.32, "w": 1.}; G = 1.6      # G: the light of the energy fields behind the ribs, in the shoulder slots, in the side windows'); open("setzen.py", "w", encoding="utf8").write(s)
