import json,numpy as np,sys
D="C:/Projekte/machines/classic/remake/models/red/"
sys.argv=["x","GEO_LOCATOR_3","-","engine"]; exec(open("C:/Projekte/machines/renders/hd-parts/geo3/nackt.py").read().split("keep = {}")[0])
def cam(f):
    n=[n for n in json.load(open(D+f))["rig"]["nodes"] if n["name"]=="head"][0]
    return [np.array(p["positions"]).reshape(-1,3) for p in pick(n,lambda t,a,b,p:t==90)]
a=cam("SPY_LOCATOR_3.json")[0]
for b in cam("SPY_LOCATOR_5.json"):
    print("centre",b.mean(0).round(2))
    for name,q in (("same",a),("mirrored",a*[1,-1,1])):
        A,B=q-q.mean(0),b-b.mean(0); U,S,V=np.linalg.svd(A.T@B); X=np.diag([1,1,np.sign(np.linalg.det(U@V))]); k=(S*np.diag(X)).sum()/(A**2).sum(); print(name,"scale",k.round(3),"rms",np.sqrt(((A@U@X@V*k-B)**2).sum(1).mean()).round(3))
R=np.array(json.load(open("C:/Projekte/machines/renders/hd-parts/spy3/kamera-achse.json"))); print("size",np.ptp(a@R.T,0).round(2),"centre",a.mean(0).round(2))
# the triangle order differs between the files, so compare the sorted distances from the centre instead
u=lambda q:np.unique(q.round(3),axis=0)
r=lambda q:np.sort(np.linalg.norm(u(q)-u(q).mean(0),axis=1))
for b in cam("SPY_LOCATOR_5.json"): x,y=r(a),r(b); print("points",len(x),len(y),"size ratio",(y[-1]/x[-1]).round(3),*(["worst difference",np.abs(y-x*(y@x)/(x@x)).max().round(3)] if len(x)==len(y) else []))
