p="carrier4/bau/modell.py"; t=open(p,encoding="utf8").read()
for a,b in [("G=(5.4905, 1.77, -2.08)","G=(4.65, 1.77, -2.08)"),('"F H E", "H E D G",','"F H E", "H E D", "H D G",'),('''F, P = face("H", "E", "D", "G"); k.plate(g(F), inset(P, .08), .07, "red", **red)''','''for q in (("H", "E", "D"), ("H", "D", "G")): F, P = face(*q); k.plate(g(F), inset(P, .06), .07, "red", **red)''')]:
    assert t.count(a)==1,a; t=t.replace(a,b)
open(p,"w",encoding="utf8",newline="\n").write(t)
