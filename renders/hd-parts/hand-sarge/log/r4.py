D="C:/Projekte/machines/renders/hd-parts/hand-sarge/"
def ed(f,*prs):
    s=open(D+f,encoding="utf8").read()
    for a,b in prs:
        if s.count(a)!=1: print("COUNT",s.count(a),f,a[:70]); continue
        s=s.replace(a,b)
    open(D+f,"w",encoding="utf8").write(s)
ed("skit.py",("def embrasure(",'''def field(k, F, a, b, w, h, n, base, upright=True, box=False, frame="gun"):
    """an energy field: n glowing slits on dark ground, sunk in a frame; middle a b, half sizes w h, on a plate of thickness base; maps only, with box the frame stands in the game's mesh too"""
    t = .20 * min(w, h); kw = dict(low=False, wh=.007)
    if box: k.rect(F, a - w, a + w, b - h, b + h, base + .035, frame, h0=base - .04, high=False)
    k.rect(F, a - w + t * .5, a + w - t * .5, b - h + t * .5, b + h - t * .5, base + .004, "hole", h0=base - .03, **kw)
    for a0, a1, b0, b1 in ((-w, w, h - t, h), (-w, w, -h, -h + t), (-w, -w + t, -h, h), (w - t, w, -h, h)): k.rect(F, a + a0, a + a1, b + b0, b + b1, base + .045, frame, h0=base - .03, **kw)
    W, H = (w, h) if upright else (h, w); s = 2 * (W - t * 1.5) / n
    for i in range(n):
        c = -W + t * 1.5 + s * (i + .5); q = (c - s * .29, c + s * .29, -H + t * 1.9, H - t * 1.9); q = q if upright else q[2:] + q[:2]; k.rect(F, a + q[0], a + q[1], b + q[2], b + q[3], base + .016, "lamp", h0=base - .02, cut=s * .12, **kw)


def embrasure('''))
ed("sarge/modell.py",('    part(k, R[2], R[3], 2, .02, .56','    field(k, face(R[2], R[3], 1)[0], -.02, -.01, .30, .145, 4, .050)      # energy in the yellow corners\n    part(k, R[2], R[3], 2, .02, .56'))
ed("frueh/modell.py",('    part(k, R[2], R[3], 2, .02, .50','    field(k, face(at(R[2], R[3], .04), R[3], 1)[0], .0, -.02, .23, .135, 2, .045, upright=False)      # energy in the yellow corners\n    part(k, R[2], R[3], 2, .02, .50'))
ed("eisen/modell.py",('k.rect(F, -.40, .40, -.10, .10, .090, "yellow", h0=.03, cut=.04, wh=.012, low=False)','field(k, F, 0, 0, .42, .125, 5, .055)'),
 ('patch(k, F(J, 1, 1), .10','field(k, face(J[2], C[0], 1)[0], -.02, .0, .36, .16, 4, .090, box=True)      # energy beside the visor, on the right cheek\n    patch(k, F(J, 1, 1), .10'))
ed("eisenv/modell.py",('    part(k, J[2], C[0], 1, .54, .99','    field(k, face(J[2], C[0], 1)[0], .58, .0, .34, .15, 4, .060)      # energy in the yellow plate\n    part(k, J[2], C[0], 1, .54, .99'))
ed("setzen.py",('def machine(lv, body, hip, cover, guns=True, cover2=None):','def machine(lv, body, hip, cover, guns=True, cover2=None):\n    if not guns: body = [s for s in body if "flick" not in s]      # patches on one side would shade the mirrored other side as well'))
