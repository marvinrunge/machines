f = "C:/Projekte/machines/renders/hd-parts/hand-harvester/rumpf/modell.py"; s = open(f, encoding="utf8").read()
for a, b in [
    ("(-.95, 1.02, -.15), (-1.55, .55, -.02)", "(-.85, 1.00, -.06), (-1.25, .55, .08)"), ("(-1.70, 1.76, .48), (-2.75, 1.10, .64)", "(-1.60, 1.62, .74), (-2.62, 1.02, 1.02)"),
    ("(-2.05, 2.14, 1.26), (-3.25, 1.42, 1.44)", "(-2.05, 2.12, 1.34), (-3.25, 1.42, 1.56)"),
    ("o8(.71, -1.80, .76, .26, zt)]; k.loft(r, \"black\"", "o8(.71, -1.80, .76, .26, zt)]; r[0] = [V((p.x, math.copysign(.80 + .22 * (zt(p.x) - .06 - p.z), p.y), p.z)) if i in (2, 3, 6, 7) else p for i, p in enumerate(r[0])]; k.loft(r, \"black\"")]:      # the long sides flat, so that the slits lie on them
    if a not in s: raise SystemExit("not found: " + a)
    s = s.replace(a, b)
open(f, "w", encoding="utf8").write(s)
