import json,sys,numpy as np
np.set_printoptions(suppress=True)
for f in sys.argv[1:]:
    m=json.load(open(f)); N=m["rig"]["nodes"]; W=[]
    for i,n in enumerate(N):
        t=np.array(n["transform"],float); M=np.eye(4); M[:3,0],M[:3,1],M[:3,2],M[:3,3]=t[:3],t[3:6],t[6:9],t[9:]; W.append(W[n["parent"]]@M if n["parent"]>=0 else M)
        if n["name"] in("l1s","l1t","r2s","l1sb"):
            P=np.concatenate([np.array(p["positions"]).reshape(-1,3) for p in n["parts"]]); Q=P@W[i][:3,:3].T+W[i][:3,3]; k=Q[:,2].argmin(); print(n["name"],"tip",P[k].round(3),"world",Q[k].round(2),"xaxis",W[i][:3,0].round(2),"zaxis",W[i][:3,2].round(2)); 
            if "PLASMA" in f and n["name"] in("l1s","l1t") and len(P)<60: print(np.unique(P.round(2),axis=0).tolist())
