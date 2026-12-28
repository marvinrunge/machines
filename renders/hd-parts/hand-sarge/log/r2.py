D="C:/Projekte/machines/renders/hd-parts/hand-sarge/"
def ed(f,*prs):
    s=open(D+f,encoding="utf8").read()
    for a,b in prs:
        if a not in s: print("MISSING",f,a[:70]); continue
        s=s.replace(a,b)
    open(D+f,"w",encoding="utf8").write(s)
ed("skit.py",("def roofseat(",'''def embrasure(k, point=0.):
    """the housing Old Iron's eye box (front 2.756, half width .47, z .05 to .57) sits in: a sill below, jambs beside it, a hood above that leaves the antennas free. point: how far the sill runs out to a ridge"""
    U = B.Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)); W_ = .66
    slab(k, U, [(2.10, -W_), (2.76, -W_), (2.80 + point, 0), (2.76, W_), (2.10, W_)], -.07, .035, "steel", wh=.016); slab(k, U, [(2.05, -W_), (2.67, -W_), (2.67, -.43), (2.575, -.43), (2.575, .43), (2.67, .43), (2.67, W_), (2.05, W_)], .585, .69, "gun", wh=.016)
    for s in (1, -1): F = B.Frame((0, s * .50, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); slab(k, F, [(2.10, .0), (2.74, .0), (2.64, .62), (2.10, .62)], 0, W_ - .50, "red", wh=.016); k.bolts(B.Frame((2.70, s * .58, .31), (0, 1, 0), V((-.10, 0, .62)).normalized(), (1, 0, 0)), [(0, -.18), (0, .18)], r=.026, h=.02)


def roofseat('''),("r=.026, step=.062","r=.034, step=.085"))
ed("eisen/modell.py",("k.stripe = ((0, 1, 1), .30)","k.stripe = ((.001, 1, 1), .34)"),("    # the helmet: a thick brow","    embrasure(k)\n    # the helmet: a thick brow"),
 ('(1, 2), .070, "red", inset=.012, wh=.018)','(1,), .070, "red", inset=.012, wh=.018); wrap(k, at(C[0], C[1], .02), at(C[0], C[1], .98), (2,), .055, "gun", inset=.012, wh=.018)'),
 ('(1, 2), .055, "red", inset=.016, wh=.016)','(1, 2), .055, "gun", inset=.016, wh=.016)'),("steps=10, n=6)","steps=9, n=6)"),("    for y in (2.15,): k.loft","    if 0: y = 2.15; k.loft"),
 ("slab(k, F, [g(*p) for p in P], h0, h1, mat, wh=.012)","k.plate(F, [g(*p) for p in P], h1, mat, h0=h0, wh=.012)"))
ed("eisenv/modell.py",("    # the flanks: dark ribs","    embrasure(k, .16)\n    # the flanks: dark ribs"),('at(C[3], C[4], .97), (1,), .055, "red"','at(C[3], C[4], .97), (1,), .055, "gun"'))
