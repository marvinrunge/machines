import json,numpy as np
ID="ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2"
for d in ("models","remake/models","built/models"):
    m=json.load(open(f"classic/{d}/red/{ID}.json")); ns=m["rig"]["nodes"]
    def world(i):
        n=ns[i]; T=np.array(n["transform"]).reshape(4,3)  # try rows
        return n,T
    print(d,len(ns))
    for i,n in enumerate(ns):
        if i in(7,8) or n["name"].startswith(("flap","r_hv","l_hv")):
            for p in n["parts"]:
                P=np.array(p["positions"]).reshape(-1,3); a=p.get("maps",{}).get("albedo") or p.get("texture") or ""
                print(i,n["name"],"par",n["parent"],np.round(n["transform"],2).tolist()[-3:] if i in (7,8) or i==11 else "",str(a)[-45:],len(P)//3,P.min(0).round(2),P.max(0).round(2),"size",np.ptp(P,0).round(2))
