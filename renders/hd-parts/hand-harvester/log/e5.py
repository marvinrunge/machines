def sub(f, L):
    s = open(f, encoding="utf8").read()
    for a, b in L: assert s.count(a) >= 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(f, "w", encoding="utf8").write(s)
s = open("pose.py", encoding="utf8").read(); a = 'LEG = {l[k] for l in legs for k in "ts"}'; b = 'LEG = {i for i, n in enumerate(N) if n["name"][0] in "lr" and n["name"][1:3] in ("1t", "1s", "2t", "2s")}'
if a in s: s = s.replace(a, b)
elif "LEG = " not in s: s = s.replace("def tree(L, i)", b + "\ndef tree(L, i)", 1)
open("pose.py", "w", encoding="utf8").write(s)
sub("rumpf/modell.py", [("import hose", "import hose, rost"), ('[(a * .62, b * .62) for a, b in q], .050, "gun", wh=.012, low=False); T.slats(k, B.Frame(o + F.n * .04, F.u, F.v, F.n), -.24, .24, -.34, .12, 4, h=.045, mat="steel", low=False)',
  '[(a * .70, b * .70) for a, b in q], .060, "gun", wh=.014); rost(k, B.Frame(o + F.n * .058, F.u, F.v, F.n), -.27, .27, -.30, .26, 5, h=.040)')])
