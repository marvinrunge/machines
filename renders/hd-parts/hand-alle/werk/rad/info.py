"""Which machines have wheels: nodes whose name is <l|r>_w..., with radius (z), half width (y) and triangles, Overhauled."""
import json, glob, os, numpy as np
for f in sorted(glob.glob("C:/Projekte/machines/classic/remake/models/red/*.json")):
    try: N = json.load(open(f))["rig"]["nodes"]
    except Exception: continue
    out = []
    for n in N:
        if n["name"][1:3] == "_w" and n["parts"]:
            p = np.concatenate([np.array(q["positions"]).reshape(-1, 3) for q in n["parts"]]); s = (p.max(0) - p.min(0)) / 2; c = (p.max(0) + p.min(0)) / 2
            out.append(f"{n['name']} r{s[2]:.3f}/{s[0]:.3f} hw{s[1]:.3f} c{c.round(2).tolist()} t{len(p)//3} {os.path.basename(str(n['parts'][0].get('texture') or list((n['parts'][0].get('maps') or {'':''}).values())[0]))}")
    if out: print(os.path.basename(f)); print("   " + "\n   ".join(out))
