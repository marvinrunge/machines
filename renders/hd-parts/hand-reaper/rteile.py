"""The Reaper family's own detail: a vent that costs the game's mesh one frame only."""


def vent(k, F, a0, a1, b0, b1, n, h=.06, mat="steel", w=.04):
    k.rect(F, a0 - w, a1 + w, b0 - w, b1 + w, h * .8, "gun", h0=-.02, cut=w * .8, wh=.012); k.rect(F, a0, a1, b0, b1, h * .84, "hole", h0=h * .4, low=False, wh=.003); p = (b1 - b0) / n
    for i in range(n):
        b = b0 + p * i; q = [F(a0 + .008, b + p * .14, h * 1.5), F(a1 - .008, b + p * .14, h * 1.5), F(a1 - .008, b + p * .74, h * .95), F(a0 + .008, b + p * .74, h * .95)]; m = F.n * h * .4; k.loft([[v - m for v in q], q], mat, wh=min(.012, p * .1), low=False)
