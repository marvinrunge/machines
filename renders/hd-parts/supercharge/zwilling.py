# The supercharge loadouts from their finished twins with two pulse rifles: every node but the right arm's weapon.
import json, copy
R="C:/Projekte/machines/classic/"
for k in (2, 3):
    a=f"ADMINISTRATOR_{k}_OVERSEER_LR_PULSE_RIFLE_X2"; b=f"ADMINISTRATOR_{k}_OVERSEER_L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED"
    src=json.load(open(R+f"built/models/red/{a}.json")); dst=json.load(open(R+f"remake/models/red/{b}.json")); n0,n1=src["rig"]["nodes"],dst["rig"]["nodes"]
    par=lambda ns,n: ns[n["parent"]]["name"] if n["parent"]>=0 else None
    for n in n1:
        if n["name"]=="r_gun": continue
        q=[m for m in n0 if m["name"]==n["name"] and par(n0,m)==par(n1,n)]; assert len(q)==1,(n["name"],len(q))
        d=max(abs(x-y) for x,y in zip(q[0]["transform"],n["transform"]))
        if d>1e-3: print(k,n["name"],"place differs",round(d,3))
        extra=[key for key in q[0] if key not in n]
        n["parts"]=copy.deepcopy(q[0]["parts"]); n["spinners"]=copy.deepcopy(q[0]["spinners"])
        for key in extra: n[key]=copy.deepcopy(q[0][key]); print(k,n["name"],"also",key)
    dst["spinners"]=copy.deepcopy(src["spinners"])
    print([key for key in src if key not in dst],[key for key in src["rig"] if key not in dst["rig"]])
    json.dump(dst,open(R+f"built/models/red/{b}.json","w"))
# The Overseer 2's right shoulder ends behind the supercharge instead of cutting through it (the original does).
import numpy as np
p=R+"built/models/red/ADMINISTRATOR_2_OVERSEER_L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED.json"; m=json.load(open(p))
body=next(n for n in m["rig"]["nodes"] if n["name"]=="body")
for q in body["parts"]:
    P=np.array(q["positions"]).reshape(-1,3); far=np.clip(P[:,1]-.95,0,None)
    P[:,1]-=far*.75*np.clip((1.4-P[:,2])/.25,0,1); q["positions"]=[round(float(v),5) for v in P.reshape(-1)]
json.dump(m,open(p,"w"))
