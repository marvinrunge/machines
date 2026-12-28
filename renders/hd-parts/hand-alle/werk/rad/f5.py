p="rad/baukasten.py"; t=open(p,encoding="utf8").read()
def r(a,b):
    global t; assert t.count(a)==1,a; t=t.replace(a,b)
r('''def preview(name,''','''def fill(q, ok):
    """empty texels take the mean of their surroundings, near ones first: smaller texture levels then mix no black into the seams"""
    q = np.where(ok[..., None], q, 0).astype(np.float32); L = [(q, ok.astype(np.float32))]
    while L[-1][0].shape[0] > 1:
        c, w = L[-1]; n = c.shape[0] // 2; c2 = (c * w[..., None]).reshape(n, 2, n, 2, -1).sum((1, 3)); w2 = w.reshape(n, 2, n, 2).sum((1, 3)); L.append((c2 / np.maximum(w2, 1e-6)[..., None], (w2 > 0).astype(np.float32)))
    out = L[-1][0]
    for c, w in L[-2::-1]: up = out.repeat(2, 0).repeat(2, 1); out = c * w[..., None] + up * (1 - w[..., None])
    return out


def preview(name,''')
r('''    bare = I < 0; col[bare] = LOOK["black"][0]; Nm[bare] = (.5, .5, 1)
''','''    bare = I < 0; col = fill(col, ~bare); Nm = fill(Nm, ~bare); rm = fill(np.stack([ss(0, 1, Ao), rough, metal], -1), ~bare)
''')
r('save(np.stack([ss(0, 1, Ao), rough, metal], -1), "orm", False)','save(rm, "orm", False)')
open(p,"w",encoding="utf8",newline="\n").write(t)
