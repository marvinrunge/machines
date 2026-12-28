f = "wrumpf/modell.py"; s = open(f, encoding="utf8").read()
for a, b in [(".80 + (-1.0 - x) * .85, n)", ".80 + min(.44, (-1.0 - x) * 1.6), n)"), ("(-1.20, .70), (-1.27, .70), (-1.32, .64), (-1.37, .76), (-1.62, .76)", "(-1.20, .66), (-1.27, .66), (-1.32, .62), (-1.37, .68), (-1.62, .68)")]: assert a in s, a; s = s.replace(a, b)
open(f, "w", encoding="utf8").write(s)
