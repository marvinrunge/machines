src = open("C:/Projekte/machines/renders/hd-parts/hand-commander7/log/p1.py", encoding="utf8").read(); exec(src[:src.index("\ns = open(D")])
go("rumpf/modell.py", [
    ('"gun", n=6, steps=11)', '"gun", n=8, steps=11)'),
    # the pylon's flank in red round its vent, a yellow plate on the shoulder's back, steel bands on the shaft
    ('T.slats(k, Sd, -.30, .34, -.34, .30, 4, h=.05, mat="steel", low=False)', 'k.plate(Sd, [(-.36, -.46), (.38, -.46), (.38, .52), (-.44, .30)], .035, "red", wh=.016, low=False); T.slats(k, up(Sd, .030), -.24, .26, -.34, .14, 4, h=.05, mat="steel", low=False)'),
    ('"black", wh=.02); k.mid = mid\n    for z0', '"black", wh=.02); k.mid = mid\n    Hb = B.Frame((-1.05, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.plate(Hb, q([(1.24, .06), (1.24, .66), (1.72, .74), (1.76, -.08)]), .035, "yellow", wh=.016, low=False)\n    for t in (.38, .66): a, b = V((-.05, s * 1.55, .58)), V((-.05, s * 2.36, .92)); k.tube(a.lerp(b, t), a.lerp(b, t + .10), .530, "steel", n=30, low=False, wh=.012)\n    for z0'),
    ('C(2.25, .40), C(2.25, .32), C(2.10, .30), C(.30, .44)', 'C(2.25, .46), C(2.25, .40), C(2.08, .37), C(.30, .44)'), ('C(1.62, .50)', 'C(1.62, .52)'), ('[C(2.08, .32), C(2.13, .32)]', '[C(2.06, .39), C(2.11, .39)]'),
])
