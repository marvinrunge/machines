"""Where the old generated piece of a machine stands in a borrower: affine map old donor node -> old borrower node (rows: x, y, z go), by equal textures and vertex order"""
import json,numpy as np
M="C:/Projekte/machines/classic/built/models/red/"
def P(f,node,tex,k=0,j=0):
    N=[n for n in json.load(open(M+f+".json"))["rig"]["nodes"] if n["name"]==node][k]; p=[p for p in N["parts"] if tex in (p.get("maps")or{}).get("albedo","")][j]; return np.array(p["positions"]).reshape(-1,3)[np.array(p["indices"])],np.array(p["uvs"]).reshape(-1,2)[np.array(p["indices"])]
def fit(a,b):
    (A,u),(B,v)=a,b
    if len(A)!=len(B): return print("  count",len(A)//3,len(B)//3)
    best=None
    key=lambda w,X:np.lexsort((*(X.T),*np.round(w,5).T))
    for name,(i,j) in {"order":(slice(None),slice(None)),"uv":(np.lexsort(np.round(u,4).T),np.lexsort(np.round(v,4).T))}.items():
        X=np.c_[A[i],np.ones(len(A))]; S,*_=np.linalg.lstsq(X,B[j],rcond=None); r=np.abs(X@S-B[j]); 
        if best is None or r.mean()<best[0]: best=(r.mean(),r.max(),name,S)
    print("  resid mean %.4f max %.4f %s\n"%best[:3],best[3].round(4).tolist(),"det",round(np.linalg.det(best[3][:3]),3)); return best[3]
if __name__=="__main__":
    B1="ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING"; e="administrator-1-boss-engine"; r="administrator-1-boss-rotor"
    for t,n,k in (("APC_4","r_wing",0),("APC_4","l_wing",0),("APC_5","l_turbine",0),("APC_5","r_wing",0),("APC_5","l_wing",0)):
        for d in ("r_wing","l_wing"): print(t,n,"<-",d); fit(P(B1,d,e),P(t,n,e))
    for t,n in (("APC_4","r_fan"),("APC_4","l_fan"),("APC_5","l_turb"),("APC_5","r_fan"),("APC_5","l_fan"),("GEO_LOCATOR_3","r_fan"),("GEO_LOCATOR_3","l_fan")): print(t,n); fit(P(B1,"r_fan",r),P(t,n,r))
    for n in ("r_hv","l_hv"): print("RC4",n); fit(P("AGGRESSOR_4_KNIGHT_LR_PLASMA_CANNON2_X2",n,"aggressor-4-knight-hv"),P("RESOURCE_CARRIER_4",n,"aggressor-4-knight-hv"))
    K="AGGRESSOR_4_KNIGHT_LR_PLASMA_CANNON2_X2"; print("flaps"); [fit(P(K,"flap_r_hv","hv-flaps"),P("RESOURCE_CARRIER_4","flap_r_hv","hv-flaps",k)) for k in (0,2)]
    print("fixed flaps"); [fit(P(K,"flap_r_hv","hv-flaps"),P("RESOURCE_CARRIER_4","hip","hv-flaps",0,j)) for j in range(8)]
    for n in ("r_trs","l_trs"): print("TECH",n); fit(P("AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2",n,"grunt-skirts"),P("TECHNICIAN_3_TECH_BOY",n,"grunt-skirts"))
    for t in ("GEO_LOCATOR_2","RESOURCE_CARRIER_2","RESOURCE_CARRIER_5"): print(t); fit(P("CONSTRUCTOR_1_DOZER","r_trs","co256"),P(t,"r_trs","co256"))
    print("gatling"); fit(P("AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2","gun","gatling"),P("MISSILE_EMPLACEMENT_2_TURRET_LR_AUTO_CANNON_X2","gun","gatling"))
    print("mult5"); fit(P("ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2","mult5.cdf","launcher"),P("MISSILE_EMPLACEMENT_3_SENTRY_LR_MULTI_LAUNCHER5_X2","mult5.cdf","launcher"))
    for a in ("r_gun","recoil"): print("pulse",a); fit(P("ADMINISTRATOR_3_OVERSEER_LR_PULSE_RIFLE_X2",a,"pulse"),P("MISSILE_EMPLACEMENT_3_TURRET_LR_PULSE_RIFLE_X2",a,"pulse"))
    T="MISSILE_EMPLACEMENT_"
    for k in (0,1):
        print("bolter"); fit(P("AGGRESSOR_1_GRUNT_R_BOLTER","bltr.cdf","bolter"),P(T+"2_TURRET_LR_BOLTER_X2","gun","bolter",k))
        print("plasma"); fit(P("AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2","recoil","plasma"),P(T+"2_TURRET_LR_PLASMA_RIFLE_X2","gun","plasma",k))
        for j,n in enumerate(("r_gun","recoil")): print("hbolter",n,k); fit(P("AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2",("l" if k and not j else "r")+"_gun" if not j else n,"r_gun",k if j else 0),P(T+"2_TURRET_LR_HEAVY_BOLTER1_X2","gun","r_gun",k,j))
    print("electric"); fit(P("AGGRESSOR_1_GRUNT_R_ELECTRIC_CHARGE","r_gun","elektro"),P(T+"1_TURRET_T_ELECTRIC_CHARGE","gun","elektro"))
