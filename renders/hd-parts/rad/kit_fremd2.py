p="C:/Projekte/machines/renders/hd-parts/rad/baukasten.py"; s=open(p).read()
a=s.index("        ks, inv = np.unique(key[own]"); b=s.index("        q = np.clip(V + add[inv]")
s=s[:a]+'''        ks, inv = np.unique(key[own], return_inverse=True); V = M[own]; seen = Ao[own] > .55; order = np.argsort(inv, kind="stable"); cut = np.searchsorted(inv[order], np.arange(len(ks) + 1)); off = 0; red_ = V[(I[own] == IDS["red"]) & seen]; red_ = np.median(red_, 0) if len(red_) else np.array(LOOK["red"][0])
        for i, kk in enumerate(ks):      # red keeps the service's own shades, moved to our red; a red piece it gave another colour, and all metal, take only its light and dark
            n_ = next(n for n, j in IDS.items() if j == kk // 200); want = np.array(LOOK[n_][0], np.float32); j = order[cut[i]:cut[i + 1]]; v = V[j]; o_ = seen[j]; med = np.median(v[o_] if o_.sum() > 50 else v, 0); far = n_ == "red" and np.abs(med - red_).max() > .15; off += far
            if n_ == "red" and not far: V[j] = v + (want - red_) * .8 + (red_ - med) * .5
            else: L_ = v.mean(-1); V[j] = want * np.clip(L_ / max(.03, med.mean()), .45, 1.5)[:, None] + np.clip(L_ - med.mean() * 1.5, 0, .35)[:, None] * .9
'''+s[b:].replace("q = np.clip(V + add[inv], .01, 1); lum = q.mean(-1, keepdims=True); ","q = np.clip(V, .01, .95); ",1)
open(p,"w").write(s)
