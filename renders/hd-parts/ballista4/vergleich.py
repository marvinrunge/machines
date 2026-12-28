import json,numpy as np,glob,os
C="C:/Projekte/machines/classic/"
def node(i,k,d="remake"):
    m=json.load(open(C+f"{d}/models/red/{i}.json")); return [n for n in m["rig"]["nodes"] if k in n["name"] and n["parts"]][0]["parts"]
def box(ps,f=lambda p:True):
    a=np.concatenate([np.array(p["positions"]).reshape(-1,3) for p in ps if f(p)]); return a.min(0),a.max(0),a
f=lambda p:"misshole" in str(p.get("texture"))
fin=lambda p:"mach_b" in str(p.get("texture")) and len(p["indices"])==24
for i in ("AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2","AGGRESSOR_3_BALLISTA_T_MULTI_LAUNCHER1","AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2","AGGRESSOR_5_KNIGHT_LRT_MULTI_LAUNCHER4_X3"):
    p=node(i,"mult"); lo,hi,a=box(p,lambda q:not fin(q) and q.get("texture")); print(i,"box l/w/h",(hi-lo).round(2)); 
    for side,s in(("rear",a[a[:,0]<lo[0]+.15]),("front",a[a[:,0]>hi[0]-.15])): print("   ",side,np.ptp(s,0).round(2))
for f in glob.glob(C+"remake/models/red/*.json"):
    m=json.load(open(f))
    if not m.get("rig"): continue
    for n in m["rig"]["nodes"]:
        if n["name"]=="l_trs" and any("co256" in str(p.get("texture")) for p in n["parts"]):
            lo,hi,a=box(n["parts"]); b=C+"built/models/red/"+os.path.basename(f)
            print(os.path.basename(f),"skirt",(hi-lo).round(2),"tri",sum(len(p["indices"])//3 for p in n["parts"]),"HD" if os.path.exists(b) else "-")
