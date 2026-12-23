f = "rumpf/modell.py"; s = open(f, encoding="utf8").read()
for a, b in [('range(8), .035, "red", inset=.02, wh=.016, low=False)', 'range(8), .050, "red", inset=.02, wh=.016)'),
 ("(.81, -.050), (.62, -.200))]", "(.81, -.050), (.67, -.080))]"),
 ("p0, p1 = O8(.60, -.150), O8(.98, -.340, lean=.10); k.loft([p0, p1,", "p0, p1 = O8(.69, -.135), O8(.98, -.340, lean=.10); k.loft([O8(.66, -.040), p0, p1,"),
 ('-.13, .13, .088, "gun", h0=.03, cut=.05', '-.13, .13, .104, "gun", h0=.03, cut=.05'), ('-.08, .08, .092, "hole", h0=.05', '-.08, .08, .112, "hole", h0=.05')]: assert s.count(a) == 1, a; s = s.replace(a, b)
open(f, "w", encoding="utf8").write(s)
