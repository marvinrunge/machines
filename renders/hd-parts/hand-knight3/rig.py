import json,sys,numpy as np
for ID in ("AGGRESSOR_3_KNIGHT_LR_HEAVY_BOLTER2_X2","AGGRESSOR_3_KNIGHT_LR_PLASMA_CANNON1_X2"):
    for d in sys.argv[1:] or ("models","built/models"):
        m=json.load(open(f"classic/{d}/red/{ID}.json")); print("##",d,ID,{k:len(str(v)) for k,v in m["rig"].items()},"spinners",str(m.get("spinners"))[:200])
        for i,n in enumerate(m["rig"]["nodes"]):
            P=[np.array(p["positions"]).reshape(-1,3) for p in n["parts"]]; t=sum(len(p["indices"])//3 for p in n["parts"]); x={k for k in n}-{"name","parent","transform","parts"}
            if P: A=np.vstack(P); b=(A.min(0).round(2).tolist(),A.max(0).round(2).tolist())
            else: b=""
            print(i,n["name"],n["parent"],[round(v,2) for v in n["transform"]],t,b,{((p.get("maps") or {}).get("albedo") or p.get("texture") or "").split("/")[-2 if p.get("maps") else -1] for p in n["parts"]},{k:str(n[k])[:60] for k in x if n[k]})
