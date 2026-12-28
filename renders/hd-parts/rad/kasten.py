"""eye box sizes of the finished HD machines and of those still to come"""
import json,glob,os,numpy as np
R="C:/Projekte/machines/classic/"
def box(f):
    n=next((n for n in json.load(open(f))["rig"]["nodes"] if n["name"]=="fplat"),None)
    if not n or not n["parts"]: return None
    P=[(p,np.array(p["positions"]).reshape(-1,3)) for p in n["parts"]]
    q=[v for p,v in P if "antenna" not in str(p.get("maps"))and not p.get("fins")]
    v=np.concatenate(q); return (v.max(0)-v.min(0)).round(2).tolist(), [(len(v)//3,os.path.basename(os.path.dirname((p.get("maps") or {}).get("albedo","")) or p["texture"])) for p,v in P]
for f in sorted(glob.glob(R+"built/models/red/*.json")): print("HD",os.path.basename(f)[:46],box(f))
for i in range(1,6): print("C",i,box(R+f"remake/models/red/RESOURCE_CARRIER_{i}.json"))
