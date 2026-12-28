"""Military Factory 3, the chimney tower (node Chim). The hot funnel in its mouth stays the original's part (chimhot1), the game makes it glow while the factory works."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-factory3"); from masse import *


def build(k):
    k.stripe = ((.001, 1, 1), .62); k.group("turm", mirror=True); T.faces(k, 0, 9.2, lo=3 * KH); T.faces(k, 1); T.faces(k, 2); [kurs(k, i) for i in range(3, 6)]
    T.course(k, T.zs + .14, T.zw - .06, -6.7, -6.4, low=.22, up=.30, mark="yellow", bolts=False); m = T.zw + 3.1; T.course(k, T.zw + .08, m - .10, -6.1, -6.5); T.course(k, m + .10, T.zt - .62, -6.2, -6.7)
    T.side(k, 0, (-7.9, -7.5), lo=3 * KH, rows=(11.2,)); T.side(k, 1, (-6.9, -6.6), bolts=0); T.side(k, 2, (-6.6, -6.75), rows=(m + .4,)); T.pipes(k, 8.6, 14.6)
    T.front(k, 0, lo=9.2, rows=(10.9,)); T.front(k, 1, bolts=0); F, H = T.front(k, 2, rows=(m + .4,))
    for s in (1, -1): a0, a1 = sorted((s * .5, s * 1.5)); lamp_strip(k, F, a0, a1, H - 1.75, H - 1.45, h=.25)
    T.mouth(k)


main("military-factory-3-tower-hand", "bau-military-factory3/turm", build)
