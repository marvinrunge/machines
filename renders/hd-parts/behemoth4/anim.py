import json,numpy as np
C="C:/Projekte/machines/classic/"
for f in ["remake/models/red/CONSTRUCTOR_4_BEHEMOTH","remake/models/red/CONSTRUCTOR_5_BEHEMOTH","built/models/red/CONSTRUCTOR_3_BUILDER"]:
    m=json.load(open(C+f+".json")); r=m["rig"]; print("==",f,"wheels",json.dumps(r.get("wheels"))[:300],"upper",r["upperBody"],"face",r["faceplate"],r["eye"])
    a=r["animations"]
    for k,v in a.items():
        print(k,type(v), (v.keys() if isinstance(v,dict) else len(v)), json.dumps(v)[:700])
h=lambda f,n:[x for x in json.load(open(C+f+".json"))["rig"]["nodes"] if x["name"]==n][0]
def tri(n):
    return np.concatenate([np.array(q["positions"]).reshape(-1,3)[q["indices"]] for q in n["parts"]])
a=h("remake/models/red/CONSTRUCTOR_4_BEHEMOTH","r_arm02");b=h("remake/models/red/CONSTRUCTOR_5_BEHEMOTH","l_arm02")
for x in("r_arm02","l_arm02"): t=tri(h("remake/models/red/CONSTRUCTOR_4_BEHEMOTH",x)); u=tri(h("remake/models/red/CONSTRUCTOR_5_BEHEMOTH",x)); print(x,np.ptp(u,0)/np.ptp(t,0), t.min(0),u.min(0)/1.33)
for g in ("built/models/red/AGGRESSOR_1_GRUNT_R_BOLTER","built/models/red/AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2","built/models/red/AGGRESSOR_4_KNIGHT_LR_PLASMA_CANNON2_X2"):
    for n in json.load(open(C+g+".json"))["rig"]["nodes"]:
        if "_w" in n["name"]: t=tri(n); print(g[17:],n["name"],np.ptp(t,0).round(2),len(t)//3,{q["texture"] for q in n["parts"]})
