"""Muzzle of each exchanged weapon, old | new, in the mount's space (r_gun, or gun on the small towers): front plane x and the middle of the rim (y, z), against the firing point"""
import numpy as np
from geo import *
T="MISSILE_EMPLACEMENT_"; PTS={"1_TURRET_T_ELECTRIC_CHARGE":("gun","grunt-elec grunt-2-el",[1.61,0,0],1.424,(-.1813,.0147,.2662)),"1_TURRET_T_FLAME_THROWER1":("gun","flame",[1.81,0,0],1,0),"2_TURRET_LR_AUTO_CANNON_X2":("r_gun","",[2.22,0,.36],1,0),
"2_TURRET_LR_BOLTER_X2":("r_gun","",[.98,0,0],1.0607,(.6583,-.0011,.0323)),"2_TURRET_LR_HEAVY_BOLTER1_X2":("r_gun","",[1.3,0,.14],.7642,(.3643,-.0046,.0429)),"2_TURRET_LR_PLASMA_RIFLE_X2":("r_gun","",[1.69,0,0],.9188,(.3853,0,0)),
"3_TURRET_LR_PULSE_RIFLE_X2":("r_gun","",[1.6,0,0],1,0),"3_SENTRY_LR_MULTI_LAUNCHER5_X2":("r_gun","",[1.08,.02,0],1,0)}
def pts(m,mount):
    N=m["rig"]["nodes"]; i=[n["name"] for n in N].index(mount); o=[]
    def w(i,off):
        for p in N[i]["parts"]:
            if "emplacement" not in p["maps"]["albedo"]: o.append(arr(p,"positions",3)+off)
        [w(j,off+np.array(n["transform"][9:])) for j,n in enumerate(N) if n["parent"]==i]
    w(i,np.zeros(3)); return np.concatenate(o)
for k,(mount,_,L,s,t) in PTS.items():
    r=[]
    for d in (B,Z):
        P=pts(load(d+T+k+".json"),mount)
        if "FLAME" in k: P=P[np.linalg.norm(P[:,1:]-[0,-.03],axis=1)<.45]; P=P[P[:,2]>-.47]
        x=P[:,0].max(); q=P[P[:,0]>x-.03]; r.append(np.array([x,*(q[:,1:].min(0)+q[:,1:].max(0))/2]))
    f=np.array(L)*s+t; print(f"{k:32} old {r[0].round(3)} new {r[1].round(3)}  new-old {(r[1]-r[0]).round(3)}  firing point (original's, carried along) {f.round(3)}  new-firing point {(r[1]-f).round(3)}")
