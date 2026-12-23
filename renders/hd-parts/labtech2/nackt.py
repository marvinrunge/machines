"""nackt.json per Technician: arms, eye box, wheels or tracks, emblem plates and ground shadow emptied. And the shared arm set (from the Tech Boy) as three loose pieces."""
import json,re,numpy as np
C="C:/Projekte/machines/classic/remake/models/red/"; W="C:/Projekte/machines/renders/hd-parts/"
def world(m):
    ns=m["rig"]["nodes"]; T=[]
    for n in ns:
        t=np.array(n["transform"],float).reshape(4,3); R,o=t[:3].T,t[3]
        if n["parent"]>=0: Rp,op=T[n["parent"]]; R,o=Rp@R,Rp@o+op
        T.append((R,o))
    return T
def empty(p,c): 
    q=dict(p); q["positions"]=np.tile(c,3).round(4).tolist(); q["normals"]=[0,0,1]*3; q["uvs"]=[0]*6; q["indices"]=[0,1,2]; q["ao"]=[1]*3; return q
def strip(m,keep,centre):
    T=world(m); m["sprites"]=[]; m["spinners"]=[]
    for i,n in enumerate(m["rig"]["nodes"]):
        n["spinners"]=[]; n["sprites"]=[]; R,o=T[i]; c=R.T@(centre-o)
        n["parts"]=[p if keep(n["name"],p["texture"]) else empty(p,c) for p in n["parts"]]
    m["parts"]=[empty(p,centre) for p in m["parts"]]
    return m
if __name__=="__main__":
  for d,i in(("labtech2","TECHNICIAN_2_LAB_TECH"),("techboy3","TECHNICIAN_3_TECH_BOY"),("brainbox5","TECHNICIAN_5_BRAIN_BOX")):
      m=json.load(open(C+i+".json"))
      m=strip(m,lambda n,t:not re.search(r"_arm|_wrt|_fin|fplat|_w\d|_tr[xs]|cdf",n) and not re.search("bal4l1|logo1",t),np.array([0,0,1.5]))
      json.dump(m,open(W+d+"/nackt.json","w"),separators=(",",":"))
  m=json.load(open(C+"TECHNICIAN_3_TECH_BOY.json")); P={n["name"]:n["parts"] for n in m["rig"]["nodes"]}; new=[]
  m=strip(m,lambda n,t:False,np.array([0,0,1.2]))
  for name,z in(("r_arm",2.0),("r_wrt",1.15),("r_fin",.4)):  # each lies lengthwise along x, one above the other
      A=np.concatenate([np.array(p["positions"]).reshape(-1,3) for p in P[name]]); mid=(A.min(0)+A.max(0))/2
      for p in P[name]:
          q=json.loads(json.dumps(p)); f=lambda v:np.stack([v[:,1],-v[:,0],v[:,2]],1)
          q["positions"]=(f(np.array(p["positions"]).reshape(-1,3)-mid)+[0,0,z]).round(5).ravel().tolist(); q["normals"]=f(np.array(p["normals"]).reshape(-1,3)).ravel().tolist(); new.append(q)
  m["rig"]["nodes"][0]["parts"]=new; json.dump(m,open(W+"techboy3/arme.json","w"),separators=(",",":"))
  