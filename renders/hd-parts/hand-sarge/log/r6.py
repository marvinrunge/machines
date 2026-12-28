f="C:/Projekte/machines/renders/hd-parts/hand-sarge/eisen/modell.py"; s=open(f,encoding="utf8").read()
a=s.index("    K = B.Frame(p(1, 0, -.13)"); b=s.index("\n\n\ndef build",a)
s=s[:a]+'''    for i in (1, 2):      # behind, on either side of the kink: ribs, on the upper half a long rail
        a, b = p(i, 1.65, -.13), p(i + 1, 1.65, -.13); L = (b - a).length / 2; K = B.Frame((a + b) / 2, V((-sw, 1, 0)).normalized(), (b - a).normalized(), (-1, 0, 0))
        for y in (1.75, 2.45, 3.05): c = (y - 1.65) * 1.07; k.rect(K, c - .07, c + .07, -L + .02, L - .02, .050, "gun", low=False, wh=.012)
        if i == 1: k.rect(K, -.40, 1.62, -.10, .10, .072, "red", low=False, wh=.012)'''+s[b:]
open(f,"w",encoding="utf8").write(s)
