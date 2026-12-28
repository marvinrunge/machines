"""the hull as a broad low wedge (drawing A)"""
import shutil, os
D = "C:/Projekte/machines/renders/hd-parts/hand-harvester/"
for q in ("rumpf", "bein"):
    if not os.path.exists(D + f"log/{q}-v1.py"): shutil.copy(D + q + "/modell.py", D + f"log/{q}-v1.py")
f = D + "rumpf/modell.py"; s = open(D + "log/rumpf-v1.py", encoding="utf8").read()


def rep(a, b):
    global s
    if a not in s: raise SystemExit("not found: " + a[:80])
    s = s.replace(a, b)


a = s.index("def RG("); b = s.index("def P(j, u, v)")
s = s[:a] + '''def RG(F, S, T, Q): return [V(p) for p in (F, S, T, Q)] + [V((x, -y, z)) for x, y, z in (Q, T, S, F)]


# rings of eight corners from below to the roof, each corner with its own height: a wedge, low in front, reaching far back over the pelvis
# sides: 0 front right, 1 right, 2 back right, 3 back, 4 back left, 5 left, 6 front left, 7 front
ZR = lambda x: 2.42 - .085 * (x - .3)      # the roof
R = [RG((.85, .50, -.20), (.35, 1.02, -.20), (-.95, 1.02, -.15), (-1.55, .55, -.02)), RG((1.22, .80, .32), (.75, 1.72, .40), (-1.70, 1.76, .48), (-2.75, 1.10, .64)), RG((1.30, 1.05, 1.02), (.85, 2.10, 1.12), (-2.05, 2.14, 1.26), (-3.25, 1.42, 1.44)),
     RG((1.12, 1.12, 1.58), (.62, 2.16, 1.86), (-2.05, 2.18, 2.06), (-3.20, 1.46, 2.16)), RG((.30, 1.00, ZR(.30)), (.08, 1.55, ZR(.08)), (-1.85, 1.62, ZR(-1.85)), (-2.72, 1.18, ZR(-2.72)))]
MID = V((-.8, 0, 1.2))


''' + s[b:]
rep("for i in range(1, 5) if v0", "for i in range(1, 4) if v0")
a = s.index("def hull(k):"); b = s.index("    # the brow: two raised scales")
s = s[:a] + '''def hull(k):
    k.group("rumpf", mirror=True); k.loft(R, "black", wh=.035); k.mid = MID; X = (1, -1); roof = lambda x, y: V((x, y, ZR(x)))
    for j, q in ((0, 0), (6, 1)):      # the front corners: one big folded plate from the chin to the shoulder, a yellow edge along the dark channel beside the brow
        m = (lambda a, b: (a, b)) if not q else (lambda a, b: (1 - b, 1 - a)); s = -1 if q else 1; one = lambda u: m(u, u)[0]
        k.skin(sheet(j, *m(.23, .97), .90, 2.94), .075, "red", inset=.012, wh=.024, fold=1.2); k.skin(sheet(j, *m(.085, .20), 1.0, 2.94), .075, "yellow", inset=.008, wh=.014)
        F = fr(j, one(.46), 2.42)      # two windows one over the other, as on the picture
        for z in (.125, -.155): vent(k, F, -.16, .16, z - .095, z + .095, 2, h=.105, mat="gun", w=.04)
        F = fr(j, one(.50), 1.45); k.rect(F, -.26, .26, -.12, .12, .104, "gun", h0=.03, cut=.05, low=False, wh=.012); k.rect(F, -.20, .20, -.07, .07, .112, "hole", h0=.05, cut=.03, low=False, wh=.004)
        for u, v in ((.32, 1.14), (.88, 1.14), (.32, 1.90), (.32, 2.84), (.86, 2.84)): k.bolts(fr(j, one(u), v), [(0, 0)], r=.040, h=.108)
        k.skin(sheet(j, *m(.08, .95), 3.08, 3.94), .055, "gun", inset=.012, wh=.016); F = fr(j, one(.50), 3.44)      # above it the dark shoulder with its row of slots
        for i in range(4):
            x = -.29 + i * .19; g = s * .06; k.plate(F, [(x - .055, -.20), (x + .045, -.20), (x + .045 + g, .20), (x - .055 + g, .20)], .076, "steel", h0=.03, wh=.008, low=False); k.plate(F, [(x - .036, -.172), (x + .026, -.172), (x + .026 + g, .172), (x - .036 + g, .172)], .082, "hole", h0=.05, low=False, wh=.003)
        k.skin(sheet(j, *m(.10, .92), .10, .80), .040, "gun", inset=.02, wh=.016, low=False)
    for j, s in ((1, 1), (5, -1)):      # the flanks; u from the front to the back on both sides
        m = (lambda a, b: (a, b)) if s > 0 else (lambda a, b: (1 - b, 1 - a)); one = lambda u: m(u, u)[0]
        def over(u0, u1):      # from the shoulder up and round the roof's edge to the raised spine
            q = sheet(j, *m(u0, u1), 3.07, 4); a, b = P(j, m(u0, u1)[0], 4), P(j, m(u0, u1)[1], 4); return q + [[a, b, roof(b.x, s * .86), roof(a.x, s * .86)]]
        k.skin(over(.03, .25), .055, "gun", inset=.012, wh=.016); k.skin(over(.28, .97), .075, "red", inset=.014, wh=.024, fold=1.4)
        F = fr(j, one(.14), 3.5); vent(k, F, -.15, .15, -.24, .24, 4, h=.082, mat="steel", w=.035)
        for u, v in ((.33, 3.18), (.92, 3.18), (.92, 3.86), (.33, 3.86)): k.bolts(fr(j, one(u), v), [(0, 0)], r=.040, h=.108)
        k.skin(sheet(j, *m(.05, .60), 2.06, 2.94), .045, "gun", inset=.012, wh=.016, low=False); k.skin(sheet(j, *m(.63, .97), 1.06, 2.94), .070, "red", inset=.012, wh=.022, fold=1.2); vent(k, fr(j, one(.80), 2.5), -.28, .28, -.15, .15, 3, h=.10, mat="gun", w=.045)
        for u, v in ((.67, 1.16), (.93, 1.16), (.67, 2.84), (.93, 2.84)): k.bolts(fr(j, one(u), v), [(0, 0)], r=.038, h=.104)
        k.skin(sheet(j, *m(.05, .60), 1.06, 1.94), .045, "gun", inset=.02, wh=.016, low=False); k.skin(sheet(j, .06, .94, .12, .92), .04, "gun", inset=.02, wh=.016, low=False)
    for j in (2, 4):      # back corners
        k.skin(sheet(j, .04, .96, 1.06, 2.94), .070, "red", inset=.014, wh=.022, fold=1.2); k.skin(sheet(j, .05, .95, 3.07, 3.94), .055, "gun", inset=.012, wh=.016)
        for u, v in ((.14, 1.16), (.86, 1.16), (.14, 2.84), (.86, 2.84)): k.bolts(fr(j, u, v), [(0, 0)], r=.038, h=.102)
        vent(k, fr(j, .5, 2.42), -.26, .26, -.13, .13, 3, h=.10, mat="gun", w=.045); k.skin(sheet(j, .10, .90, .12, .92), .04, "gun", inset=.02, wh=.016, low=False)
    # the back: a ribbed cooler, a yellow bar over it, a big red plate folded over the roof's edge
    k.skin(sheet(3, .05, .95, 1.06, 2.14), .050, "gun", inset=.012, wh=.018)
    for v in (1.16, 1.36, 1.56, 1.76): k.loft([[p + d for p in (P(3, .13, v), P(3, .87, v), P(3, .87, v + .12), P(3, .13, v + .12))] for d in (V((0, 0, 0)), V((-.13, 0, -.03)))], "steel", cap0=False, wh=.018)
    k.skin(sheet(3, .05, .95, 2.20, 2.40), .075, "yellow", inset=.010, wh=.014); a, b = P(3, .04, 4), P(3, .96, 4); k.skin(sheet(3, .04, .96, 2.47, 4) + [[a, b, roof(-2.06, b.y * .80), roof(-2.06, a.y * .80)]], .075, "red", inset=.014, wh=.022, fold=1.4); k.skin(sheet(3, .10, .90, .10, .92), .04, "gun", inset=.02, wh=.016, low=False)
    for u, v in ((.11, 2.62), (.89, 2.62), (.11, 3.80), (.89, 3.80)): k.bolts(fr(3, u, v), [(0, 0)], r=.040, h=.108)
    # the raised spine: a flat second storey of armour from the brow to the back; it carries the low ring of the top weapon
    zt = lambda x: 2.93 - .05 * x; o8 = lambda x0, x1, y, c, z: [V((x, w, z(x))) for x, w in ((x0, -y + c), (x0, y - c), (x0 - c, y), (x1 + c, y), (x1, y - c), (x1, -y + c), (x1 + c, -y), (x0 - c, -y))]
    r = [o8(.80, -2.02, .84, .30, lambda x: min(ZR(x) - .05, 2.42 - .85 * (x - .3)) - .06), o8(.50, -1.84, .70, .26, lambda x: zt(x) - .06), o8(.45, -1.80, .66, .24, zt)]; k.loft(r, "black", cap0=False, wh=.030); k.mid = V((-.7, 0, 2.3))
    t = r[2]; c = lambda p, f: V((-.675, 0, zt(-.675))).lerp(p, f); k.panel([c(p, .985) for p in t], "red", inset=.012, h=.060, wh=.024, out=(0, 0, 1))
    F = B.Frame((-1.30, 0, zt(-1.30)), (0, 1, 0), (-1, 0, .05), (0, 0, 1)); vent(k, F, -.34, .34, -.16, .20, 4, h=.090, mat="gun", w=.05); k.bolts(F, [(s_ * .50, z) for s_ in X for z in (-.12, .34)], r=.036, h=.090); k.bolts(B.Frame((.25, 0, zt(.25)), (0, 1, 0), (-1, 0, .05), (0, 0, 1)), [(-.33, 0), (.33, 0)], r=.036, h=.09)
    for i in range(8):
        i1 = (i + 1) % 8; L = (r[0][i1] - r[0][i]).length
        if L > 1.4 and abs(r[0][i].y) > .8 and abs(r[0][i1].y) > .8:      # its long sides: slits in a dark field
            q = lambda f, g: r[0][i].lerp(r[0][i1], f).lerp(r[1][i].lerp(r[1][i1], f), g); G = B.Frame(q(.5, .55), (r[0][i1] - r[0][i]).normalized(), (q(.5, 1) - q(.5, 0)).normalized(), (0, r[0][i].y, .3)); h2 = (q(.5, 1) - q(.5, 0)).length / 2
            k.rect(G, -L / 2 + .10, L / 2 - .10, -h2 * .70, h2 * .74, .035, "gun", wh=.014, low=False)
            for x in (-.75, -.45, -.15, .15, .45, .75): k.rect(G, x - .10, x + .10, -h2 * .48, h2 * .52, .048, "steel", h0=.02, wh=.008, low=False); k.rect(G, x - .075, x + .075, -h2 * .36, h2 * .40, .054, "hole", h0=.03, wh=.003, low=False)
    # the ring of the top weapon: a low cone, a collar, the closed seat at the height the rig asks for
    C = lambda r_, z, n: [V((r_ * math.cos(2 * math.pi * i / n), r_ * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
    k.loft([C(.60, 2.88, 14), C(.57, 3.12, 14), C(.44, 3.24, 14)], "gun", cap0=False, high=False); k.loft([C(.60, 2.88, 42), C(.60, 3.05, 42), C(.56, 3.09, 42), C(.56, 3.13, 42), C(.44, 3.24, 42)], "gun", cap0=False, low=False, wh=.014)
    k.loft([C(.37, 3.20, 12), C(.37, 3.66, 12), C(.33, 3.70, 12)], "steel", cap0=False, high=False); k.loft([C(.37, 3.20, 36), C(.37, 3.34, 36), C(.34, 3.37, 36), C(.34, 3.45, 36), C(.37, 3.48, 36), C(.37, 3.66, 36), C(.34, 3.695, 36)], "steel", cap0=False, low=False, wh=.010)
    F = B.Frame((0, 0, 3.62), (1, 0, 0), (0, 1, 0), (0, 0, 1)); disc(k, F, 0, 0, .24, .088, "gun", n=30, low=False, wh=.006); k.bolts(F, [(.15 * math.cos(t_), .15 * math.sin(t_)) for t_ in (.8, 2.37, 3.94, 5.5)], r=.026, h=.104)
    k.mid = MID
''' + s[b:]
rep("- V((-.6, 0, 1.6))).normalized()", "- V((-.6, 0, .5))).normalized()")
rep("(2.02, .10, (.86, .72, .28, .14)), (2.50, .15, (.95, .76, .24, .05)), (3.02, .10, (.92, .74, .26, .08))", "(2.16, .09, (.86, .72, .28, .14)), (2.55, .15, (.95, .76, .24, .05)), (3.00, .10, (.92, .74, .26, .08))")
rep("(2.86, .27, (.92, .75, .25, .08)), (3.44, .27, (.98, .77, .23, .02)), (4.16, .13, (.84, .72, .28, .16))", "(2.80, .25, (.92, .75, .25, .08)), (3.16, .26, (.98, .77, .23, .02)), (3.74, .15, (.86, .73, .27, .14))")
rep("c(.93, .20, 16)", "c(.93, -.10, 16)"); rep("c(.93, -.24, 48), c(.93, .20, 48)", "c(.93, -.24, 48), c(.93, -.10, 48)"); rep("(-.12, .06, 1), (.16, .10, 1))", "(-.20, .06, 1), (-.06, .10, 1))")
rep("q = P(2, .45, 4.40); n = fr(2, .45, 4.40).n; p = [(-.90, 2.66, 2.08), (-1.95, 3.15, 3.35), q + n * 1.30 + V((-.10, .25, .45)), q - n * .10]", "q = P(1, .66, 3.50); n = fr(1, .66, 3.50).n; p = [(-.90, 2.72, 2.08), (-2.20, 3.35, 3.55), q + n * 1.25 + V((-.55, .10, .75)), q - n * .10]")
rep("a deep faceted hull (rings of eight corners) under few big plates", "a broad low wedge (rings of eight corners) under few big plates, a raised spine with the low ring of the top weapon")
open(f, "w", encoding="utf8").write(s)
s = open(D + "log/bein-v1.py", encoding="utf8").read(); rep('k.group("shin", mirror=True)', 'k.group("shin")      # unwrapped whole: no mirrored stains on its broad plates'); open(D + "bein/modell.py", "w", encoding="utf8").write(s)
