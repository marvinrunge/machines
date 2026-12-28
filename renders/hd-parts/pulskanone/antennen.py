# The Commander 5's eye box takes the Overseer 3's solid HD antennas (same box width) in place of its two flat sprites.
import json, copy, numpy as np
R="C:/Projekte/machines/classic/built/models/red/"
src=json.load(open(R+"ADMINISTRATOR_3_OVERSEER_LR_PULSE_RIFLE_X2.json"))["rig"]["nodes"][23]["parts"]
fin=next(p for p in src if "antenna" in (p.get("maps") or {}).get("albedo",""))
for i in "ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2","ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_SUPERCHARGE_SUPER":
    m=json.load(open(R+i+".json")); n=next(x for x in m["rig"]["nodes"] if x["name"]=="fplat")
    n["parts"]=[p for p in n["parts"] if "antenna" not in (p.get("maps") or {}).get("albedo","")]
    p=copy.deepcopy(fin); P=np.array(p["positions"]).reshape(-1,3); z0=P[:,2].min(); k=1.35
    P[:,2]=.28+(P[:,2]-z0)*k; N=np.array(p["normals"]).reshape(-1,3); N[:,2]/=k; N/=np.linalg.norm(N,axis=1,keepdims=True)
    p["positions"]=P.round(6).ravel().tolist(); p["normals"]=N.round(6).ravel().tolist(); n["parts"].append(p); n["spinners"]=[]; m["spinners"]=[]
    json.dump(m,open(R+i+".json","w"),separators=(",",":")); print(i[27:],sum(len(q["positions"])//9 for x in m["rig"]["nodes"] for q in x["parts"]),"triangles")
