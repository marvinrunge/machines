import json,glob,numpy as np,os
for f in ["classic/remake/models/red/AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7.json"]+sorted(glob.glob("classic/built/models/red/*.json")):
    m=json.load(open(f,encoding="utf8"))
    for n in m["rig"]["nodes"]:
        if n["name"]!="fplat": continue
        o=[]
        for q in n["parts"]:
            P=np.array(q["positions"]).reshape(-1,3); o.append((len(q["indices"])//3,np.ptp(P,0).round(2).tolist(),(q.get("texture") or str((q.get("maps")or{}).get("albedo"))).split("/")[-2 if q.get("maps") else -1],"LIT" if sum(q.get("emissive",[0])[:3])>0 else ""))
        print(os.path.basename(f)[:34],len(m.get("sprites",[])),len(n.get("spinners",[])),o)
