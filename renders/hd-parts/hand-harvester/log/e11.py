f = "rumpf/modell.py"; s = open(f, encoding="utf8").read()
for a, b in [("A = [O8(-1.50, f=.66), O8(-1.14, f=.96), O8(.40)]", "A = [O8(-1.38, f=.61), O8(-1.02, f=.95), O8(.40)]"), ("p = [(-1.02, 2.66, 2.08)", "p = [(-.90, 2.66, 2.08)")]: assert a in s, a; s = s.replace(a, b)
open(f, "w", encoding="utf8").write(s)
