import json,numpy as np
C="C:/Projekte/machines/classic/remake/models/red/CONSTRUCTOR_%d_BEHEMOTH.json"
for k in (4,5):
    m=json.load(open(C%k))
    for n in m["rig"]["nodes"]:
        if n["name"]=="hip":
            for p in n["parts"]: P=np.array(p["positions"]).reshape(-1,3); print(k,p["texture"][-13:],len(p["indices"])//3,P.min(0).round(2),P.max(0).round(2))
    print(sum(len(p["indices"])//3 for n in m["rig"]["nodes"] for p in n["parts"]))
b=json.load(open("C:/Projekte/machines/classic/built/models/red/CONSTRUCTOR_3_BUILDER.json"))
print(sum(len(p["indices"])//3 for n in b["rig"]["nodes"] if "arm" in n["name"] or "claw" in n["name"] for p in n["parts"]))
