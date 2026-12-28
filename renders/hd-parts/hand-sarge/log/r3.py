f="C:/Projekte/machines/renders/hd-parts/hand-sarge/eisen/modell.py"; s=open(f,encoding="utf8").read()
a=s.index("    if 0: y = 2.15"); b=s.index("\n",a)
s=s[:a]+'''K = B.Frame(p(1, 0, -.13).lerp(p(2, 0, -.13), .5), (-sw, 1, 0), (0, 0, 1), (-1, 0, 0))      # behind, ribs and a long rail
    for y in (.35, 1.75, 2.55, 3.05): k.rect(K, y - .06, y + .06, -.95, .60, .055, "gun", low=False, wh=.012)
    k.rect(K, 1.22, 3.18, -.08, .10, .070, "red", low=False, wh=.012)'''.replace("K = B","    K = B",1)+s[b:]
open(f,"w",encoding="utf8").write(s)
