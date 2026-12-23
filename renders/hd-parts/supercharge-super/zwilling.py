# The Commander 5 with supercharge from its finished twin with two pulse cannons: every node but the right arm's weapon.
import json, copy
R="C:/Projekte/machines/classic/"
a="ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2"; b="ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_SUPERCHARGE_SUPER"
src=json.load(open(R+f"built/models/red/{a}.json")); dst=json.load(open(R+f"remake/models/red/{b}.json")); n0,n1=src["rig"]["nodes"],dst["rig"]["nodes"]
par=lambda ns,n: ns[n["parent"]]["name"] if n["parent"]>=0 else None
for n in n1:
    if n["name"]=="r_gun": continue
    q=[m for m in n0 if m["name"]==n["name"] and par(n0,m)==par(n1,n)]; assert len(q)==1,(n["name"],len(q))
    d=max(abs(x-y) for x,y in zip(q[0]["transform"],n["transform"]))
    if d>1e-3: print(n["name"],"place differs",round(d,3))
    for key in q[0]:
        if key in("parts","spinners") or key not in n:
            if key not in n: print(n["name"],"also",key)
            n[key]=copy.deepcopy(q[0][key])
dst["spinners"]=copy.deepcopy(src["spinners"])
print([k for k in src if k not in dst],[k for k in src["rig"] if k not in dst["rig"]])
json.dump(dst,open(R+f"built/models/red/{b}.json","w"))
