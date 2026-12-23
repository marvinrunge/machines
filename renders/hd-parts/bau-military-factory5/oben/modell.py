"""Military Factory 5, a tower's upper part with its head and the pipes on its sides (nodes Chim01, Chim02). The hot funnel in its mouth stays the original's part (chimhot1)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-factory5"); from masse import *


def build(k):
    k.stripe = ((1, .001, 1), .62); k.group("oben", mirror=True); T.faces(k, 0, lo=TEIL); T.faces(k, 1); T.faces(k, 2)
    for i in range(UNTEN, N): T.course(k, i * KH + .10, (i + 1) * KH - .10, *ENDEN[i], dents=BEULEN.get(i, ()))
    T.course(k, T.zs + .14, T.zw - .06, -6.7, -6.4, low=.22, up=.30, mark="stripe", bolts=False); m = T.zw + 3.6; T.course(k, T.zw + .08, m - .10, -6.1, -6.5); T.course(k, m + .10, T.zt - .62, -6.2, -6.7)
    T.side(k, 0, (-7.8, -7.45), lo=TEIL, rows=()); T.side(k, 1, (-6.9, -6.6), bolts=0); T.side(k, 2, (-6.6, -6.75), rows=(m + .4,)); T.pipes(k, 8.0, 17.6, x=(-5.0, -4.3), r=.22)
    T.front(k, 0, lo=TEIL, rows=()); T.front(k, 1, bolts=0); F, H = T.front(k, 2, rows=(m + .4,))
    for s in (1, -1): a0, a1 = sorted((s * .5, s * 1.6)); lamp_strip(k, F, a0, a1, H - 1.95, H - 1.6, h=.25)
    T.mouth(k)


main("military-factory-5-tower-high-hand", FO + "oben", build)
