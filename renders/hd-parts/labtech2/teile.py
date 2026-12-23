"""Are the arm, wrist and claw meshes of the three Technicians the same shapes at other scales? And what does 'research' move?"""
import json,numpy as np
C="C:/Projekte/machines/classic/remake/models/red/"
M={k:json.load(open(C+k+".json")) for k in("TECHNICIAN_2_LAB_TECH","TECHNICIAN_3_TECH_BOY","TECHNICIAN_5_BRAIN_BOX")}
def tri(m,n):
    n=[x for x in m["rig"]["nodes"] if x["name"]==n][0]; return np.concatenate([np.array(q["positions"]).reshape(-1,3)[q["indices"]] for q in n["parts"]])
ref=M["TECHNICIAN_3_TECH_BOY"]
for part in("arm","wrt","fin"):
    a=tri(ref,"l_"+part); print("ref l_"+part,len(a)//3,"min",a.min(0).round(3),"max",a.max(0).round(3))
    for k,m in M.items():
        for n in [x["name"] for x in m["rig"]["nodes"] if "_"+part in x["name"]]:
            b=tri(m,n)
            out=[]
            for mir in ((1,1,1),(-1,1,1),(1,-1,1),(1,1,-1)):
                f=a*mir; s=np.ptp(b,0)/np.ptp(f,0); 
                d=np.abs(np.sort((f*s).round(2),0)-np.sort(b.round(2),0)).max(0); out.append(d.round(2).tolist())
            print(" ",k[11:],n,"scale",(np.ptp(b,0)/np.ptp(a,0)).round(3),"min",b.min(0).round(2),"max",b.max(0).round(2),"dev",out)
for k,m in M.items():
    r=m["rig"]; print("==",k,"wheels",r.get("wheels"),"tracks",str(r.get("tracks"))[:200],"upper",r["upperBody"],"face",r["faceplate"],r["eye"])
    a=r["animations"]; a=a["research"] if isinstance(a,dict) else a
    print(json.dumps(a)[:1500])
