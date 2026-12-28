D = "C:/Projekte/machines/renders/hd-parts/hand-thresher/"
s = open(D + "bein/modell.py", encoding="utf8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
def line(a, b): global s; i = s.index(a); s = s[:i] + b + s[s.index("\n", i) + 1:]
r(s[s.index('"""'):s.index('import sys')], '"""The Thresher\'s leg by hand after the Reaper\'s (hand-reaper/bein): half as thick again for its length, and its mark, two steel-rimmed shields on every shin (thresher-b.png). All four legs wear it.\nx runs back towards the hip in both, the shin\'s x along the leg, its z outwards. -- <size>"""\n')
r('from rteile import vent\n', 'from rteile import vent\nsys.path.insert(0, W + "hand-thresher"); from tteile import rimmed\n')
line("TH = [", 'TH = [(-.04, -.06, .12, .20, .14, .12, -.55), (-.90, -.12, .20, .34, .17, .16, -1.25), (-1.60, -.18, .36, .52, .18, .20, -1.46), (-1.92, -.20, .52, .68, .19, .20, -1.45), (-3.05, -.22, .76, .88, .20, .27, -1.20), (-3.25, -.28, .69, .80, .19, .26, -.98)]\n')
line("SH = [", 'SH = [(-.14, .54, .52, .64, .14, .24, -.06), (-.34, .62, .62, .74, .16, .28, -.28), (-1.37, .33, .50, .62, .16, .24, -.56), (-2.48, -.10, .28, .36, .12, .16, -.56)]\n')
# knuckle and fork grow together, still round
r("c + V((0, -.27, 0)), c + V((0, .27, 0)), .29,", "c + V((0, -.36, 0)), c + V((0, .36, 0)), .39,")
r("(.30 * math.cos(t), .30 * math.sin(t))", "(.40 * math.cos(t), .40 * math.sin(t))"); r('(-.14, .60), (-.50, .56), (-.52, -.02)]', '(-.10, .46), (-.52, .46), (-.60, -.06)]')
r("V((x, s * .285, z)) for x, z in o], [V((x, s * .435, z))", "V((x, s * .375, z)) for x, z in o], [V((x, s * .575, z))"); r("(0, s * .42, 0), (0, s * .485, 0), .155", "(0, s * .55, 0), (0, s * .635, 0), .21"); r("(0, s * .47, 0), (0, s * .50, 0), .08", "(0, s * .62, 0), (0, s * .65, 0), .11")
i = s.index("    # the outer face below the shield"); j = s.index("        ribs(k, L, -.46"); s = s[:i] + '    d = V((-1, 0, -.385)).normalized(); F = B.Frame((-1.45, 0, L.v(-1.45)[1]), (0, 1, 0), d, (.385, 0, 1)); k.plate(F, [(-.42, -.24), (.42, -.24), (.35, .22), (-.35, .22)], .040, "red", wh=.014, low=False)\n    for s in (1, -1):\n' + s[j:]
line("        F2 = L.frame(", "")
i = s.index("    # the claw: a dark"); j = s.index("def build(k)")
s = s[:i] + '''    # the claw: a dark worn point over the shin's end
    Z = lambda x, h, z0, z1, c: [V((x, y, z)) for y, z in ((-h + c, z1), (h - c, z1), (h, z1 - c), (h * .75, z0), (-h * .75, z0), (-h, z1 - c))]
    k.loft([Z(-2.40, .39, -.62, -.03, .12), Z(-3.26, .19, -.60, -.31, .06), Z(-3.39, .08, -.55, -.39, .02)], "gun", cap0=False, wh=.018)
    # the shields' mounts: blocks out of the shin
    for x0, x1, h, z0, z1 in ((-.52, -.14, .30, .45, .82), (-1.18, -.86, .30, .28, .66), (-1.98, -1.72, .20, .02, .36), (-2.42, -2.20, .17, -.18, .19)):
        k.loft([[V((x, y, z)) for x, y in ((x0 - e, -h - e), (x1 + e, -h - e), (x1 + e, h + e), (x0 - e, h + e))] for z, e in ((z0, .05), (z1, 0))], "gun", cap0=False, cap1=False, wh=.018)


def shields(k):
    """not mirrored: the warning stripes run through"""
    k.group("schild"); up = (0, 0, 1); k.stripe = ((.72, .69, 0), .33)
    z = lambda x, y, c, e, d: .75 + .20 * (x + 1.30) - d * max(0, abs(y) - c) / (e - c); q = lambda x, y: V((x, y, z(x, y, .46, .94, .25)))
    f = rimmed(k, [[q(.32, -.92), q(.66, -.48), q(.66, .48), q(.32, .92)], [q(-.98, -.80), q(-1.34, -.42), q(-1.34, .42), q(-.98, .80)]], up, rim=.130, h=.062, th=.17, wh=.024)
    bolt = lambda F: (disc(k, F, 0, 0, .078, .012, "steel", n=12, r1=.072, low=False, wh=.004), k.bolts(F, [(0, 0)], r=.054, h=.044))
    for a, b in ((.10, 1.12), (.10, 1.88), (.90, 1.14), (.90, 1.86), (.85, .34), (.85, 2.66)): bolt(f(a, b))
    z2 = lambda x, y: .475 + .37 * (x + 1.62) - .17 * max(0, abs(y) - .32) / .36; p = lambda x, y: V((x, y, z2(x, y)))
    g = rimmed(k, [[p(-1.70, -.70), p(-1.64, -.35), p(-1.64, .35), p(-1.70, .70)], [p(-2.30, -.59), p(-2.32, -.32), p(-2.32, .32), p(-2.30, .59)], [p(-2.54, -.53), p(-2.76, -.28), p(-2.76, .28), p(-2.54, .53)]], up, rim=.100, h=.052, th=.14, mats=["stripe", "red"], wh=.020)
    for a, b in ((.13, 1.1), (.13, 1.9), (.15, .30), (.15, 2.70), (1.62, 1.5), (1.45, .5), (1.45, 2.5)): F = g(a, b); disc(k, F, 0, 0, .056, .010, "steel", n=12, r1=.052, low=False, wh=.003); k.bolts(F, [(0, 0)], r=.040, h=.036)
    for x, h in ((.40, .50), (.12, .60), (-.64, .55)): m = z(x, 0, .46, .94, 0); k.box((x - .05, -h, m - .21), (x + .05, h, m - .15), "gun", low=False, wh=.012)      # ribs on the back of the big one


''' + s[j:].replace("shin(k)\n", "shin(k); shields(k)\n")
open(D + "bein/modell.py", "w", encoding="utf8", newline="\n").write(s)
s = open(D + "bau.sh", encoding="utf8").read(); i = s.index(' *) "$PY"'); s = s[:i] + ''' bau=*) "$PY" rad/einheit.py hand-thresher $w || exit 1; p=${w#*:}; [ "$p" = "$w" ] && p="rumpf bein"; for t in $p; do "$PY" rad/rein.py hand-thresher/$t || exit 1; done;;
 *) "$PY" rad/einheit.py hand-thresher $w || exit 1;;
esac; done
'''; r("bernstein.py follows every lack", "rein.py follows every bau"); open(D + "bau.sh", "w", encoding="utf8", newline="\n").write(s)
s = open(D + "setzen.py", encoding="utf8").read(); r('part(r("schulter"), BODY, glow=1.6), part(r("schulter"), BODY, flip=True, glow=1.6)][:1 + cages]', 'part(r("arm"), BODY), part(r("arm"), BODY, flip=True)][:1 + arms]'); r("cages=2", "arms=2"); r("(one cage, no guns)", "(one shoulder, no guns)")
r('n["parts"] = [part(b("thigh" if q[2] == "t" else "shin"), LEG)]', 'n["parts"] = [part(b(g), LEG) for g in (("thigh",) if q[2] == "t" else ("shin", "schild"))]'); open(D + "setzen.py", "w", encoding="utf8", newline="\n").write(s)
