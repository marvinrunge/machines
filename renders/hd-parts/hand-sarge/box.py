import json,sys
import numpy as np
R="C:/Projekte/machines/"
for n in (4,5):
    I=f"AGGRESSOR_{n}_GRUNT_LR_HEAVY_BOLTER1_X2"
    for f in (R+f"classic/wired/models/red/{I}.json",R+f"renders/hd-parts/probe-hand/{I}.json",R+f"renders/hd-parts/probe-hand/{I}_VORSTUFE.json"):
        m=json.load(open(f,encoding="utf8")); P=np.concatenate([np.array(p["positions"]).reshape(-1,3) for p in m["parts"]]); print(n,P.min(0).round(2),P.max(0).round(2),[(q["name"],q["parent"],tuple(np.round(q["transform"],3)))==(r["name"],r["parent"],tuple(np.round(r["transform"],3))) for q,r in zip(m["rig"]["nodes"],B)].count(False) if "probe" in f else "present"); B=m["rig"]["nodes"] if "classic/wired" in f else B
