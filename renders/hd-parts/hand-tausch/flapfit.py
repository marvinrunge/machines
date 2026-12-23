"""The carrier's eight fixed exhaust flaps: affine map from the flap's own space (its hung ones) to the hull; nearest-point fit from many starts"""
import numpy as np
from passt import P
def near(A,B): d=((A[:,None]-B[None])**2).sum(-1); return d.argmin(1),np.sqrt(d.min(1))
def solve(A,B):
    a=np.unique(A.round(4),axis=0); b=np.unique(B.round(4),axis=0); ca,cb=a.mean(0),b.mean(0); best=(9,)
    ea,eb=(np.linalg.svd(x-x.mean(0),full_matrices=False) for x in (a,b))
    for s in np.array(np.meshgrid([1,-1],[1,-1],[1,-1])).T.reshape(-1,3):
        S=ea[2].T@np.diag(s*eb[1]/ea[1])@eb[2]; t=cb-ca@S
        for _ in range(40):
            i,r=near(a@S+t,b); X,*_=np.linalg.lstsq(np.c_[a,np.ones(len(a))],b[i],rcond=None); S,t=X[:3],X[3]
        r=max(near(a@S+t,b)[1].max(),near(b,a@S+t)[1].max())
        if r<best[0]: best=(r,S,t)
    return best
a,_=P("RESOURCE_CARRIER_4","flap_r_hv","hv-flaps",2)
if __name__=="__main__":
    for j in range(8): r,S,t=solve(a,P("RESOURCE_CARRIER_4","hip","hv-flaps",0,j)[0]); print(j,"worst %.4f"%r,S.round(3).tolist(),t.round(3).tolist(),"len",np.linalg.norm(S,axis=1).round(3),"ortho",[round(float(S[i]@S[k]),3) for i,k in ((0,1),(0,2),(1,2))])
