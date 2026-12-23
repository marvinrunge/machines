"""Which non-arm nodes of the Technicians are, up to scale (and mirroring), a node of some other machine? Which nodes does 'research' move?"""
import json,glob,os,numpy as np
C="C:/Projekte/machines/classic/remake/models/red/"
T=["TECHNICIAN_2_LAB_TECH","TECHNICIAN_3_TECH_BOY","TECHNICIAN_5_BRAIN_BOX"]
def cloud(n):
    if not n["parts"]: return None
    P=np.concatenate([np.array(q["positions"]).reshape(-1,3)[q["indices"]] for q in n["parts"]]); s=np.ptp(P,0)
    if (s<1e-3).any(): return None
    u=(P-P.min(0))/s; return len(P)//3,s,np.histogramdd(u,bins=6,range=[(0,1.0001)]*3)[0]/len(P)
A={os.path.basename(f)[:-5]:json.load(open(f))["rig"]["nodes"] for f in glob.glob(C+"*.json") if json.load(open(f)).get("rig")}
L=[(i,n["name"],c) for i,ns in A.items() for n in ns if (c:=cloud(n))]
fin=set(os.path.basename(f)[:-5] for f in glob.glob("C:/Projekte/machines/classic/built/models/red/*.json"))
for t in T:
    m=json.load(open(C+t+".json"))
    for n in m["rig"]["nodes"]:
        c=cloud(n)
        if not c or "_arm" in n["name"] or "_wrt" in n["name"] or n["name"]=="fplat" or "_w" in n["name"]: continue
        r=[]
        for i,k,d in L:
            if i==t: continue
            e=min(np.abs(c[2]-h).sum() for h in (d[2],d[2][:,::-1],d[2][::-1]))
            r.append((e,abs(d[0]-c[0]),i+("*" if i in fin else ""),k,(c[1]/d[1]).round(2).tolist()))
        r.sort(key=lambda x:x[0]); print(t[11:],n["name"],c[0],"tris"); [print("    %.2f dtri %d %s %s scale %s"%x) for x in r[:3]]
    a=m["rig"]["animations"]["research"]; nm=[n["name"] for n in m["rig"]["nodes"]]
    print("  research",a["duration"],"s:",[(nm[k["node"]],len(k["samples"]), "slides" if np.ptp(np.array(k["samples"])[:,9:],0).max()>.01 else "turns" if np.ptp(np.array(k["samples"])[:,:9],0).max()>.01 else "still") for k in a["tracks"]])
