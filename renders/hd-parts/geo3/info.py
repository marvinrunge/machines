import json,sys,numpy as np
C="C:/Projekte/machines/classic/"
def info(p):
    m=json.load(open(p)); N=m["rig"]["nodes"]; print("==",p.split("/")[-1],"rig keys",list(m["rig"]),"tri",sum(len(q["indices"])//3 for q in m["parts"]),"spr",len(m["sprites"]),"spin",len(m["spinners"]))
    W=[]
    for i,n in enumerate(N):
        T=np.array(n["transform"]); R=T[:9].reshape(3,3).T; t=T[9:12]; pa=n.get("parent",-1)
        if isinstance(pa,str): pa=[x["name"] for x in N].index(pa)
        if pa is not None and pa>=0: R0,t0=W[pa]; R,tw=R0@R,R0@t+t0
        else: tw=t
        W.append((R,tw))
        P=[np.array(q["positions"]).reshape(-1,3) for q in n["parts"]]; tri=sum(len(q["indices"])//3 for q in n["parts"])
        s=""
        if P:
            Q=np.concatenate(P); s=f"lo {Q.min(0).round(2)} hi {Q.max(0).round(2)} size {np.ptp(Q,0).round(2)}"
        print(i,n["name"],"p",pa,"piv",T[9:12].round(2),"world",tw.round(2),"rot" if abs(T[:9]-np.eye(3).ravel()).max()>.01 else "","tri",tri,s,"spr",len(n.get("sprites") or []),"spin",len(n.get("spinners") or []),sorted({q["texture"].split("/")[-1] for q in n["parts"]}))
if __name__=="__main__":
    for a in sys.argv[1:]: info(C+a)
