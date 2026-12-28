import bpy,numpy as np,glob
T="C:/Projekte/machines/renders/hd-parts/hand-alle/stufe/"
for n in ("aggressor-4-knight-hv","skirts-co256","aggressor-3-ballista-hull","constructor-5-behemoth-hull","administrator-5-commander-fplat","aggressor-3-grunt-hull","resource-carrier-2-hull","resource-carrier-4-hull"):
    f=[g for g in glob.glob(T+n+"/albedo.*") if not g.endswith((".dds",".import"))]
    if not f: print(n,"-"); continue
    i=bpy.data.images.load(f[0]); a=np.array(i.pixels[:]).reshape(-1,4)[::7,:3]; m=a.max(1); q=(a[:,0]==m)&(m>.35)&((m-a.min(1))/m>.5)&(a[:,1]<a[:,0]*.45)
    print("RESULT",n,round(q.mean(),2),np.percentile(a[q],[25,50,75],axis=0).round(2).tolist())
