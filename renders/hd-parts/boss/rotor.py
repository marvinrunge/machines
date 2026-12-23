"""The Boss's lift fan, built by hand after rotor.png: twelve alike twisted blades round a domed hub, unit radius, x/y in the
disc and z up, painted straight from above with one evenly lit blade of the drawing. Writes rotor.npz (positions, normals,
uvs, one row a corner) and the texture folder. Run with Blender (-b -P)."""
import bpy, math, os, numpy as np
R="C:/Projekte/machines/"; W=R+"renders/hd-parts/boss/"; T=R+"classic/meshy/textures/administrator-1-boss-rotor/"; os.makedirs(T,exist_ok=True)
i=bpy.data.images.load(W+"rotor.png"); n=i.size[0]; a=np.empty(n*n*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(n,n,4)   # row 0 = bottom: v up
m=(a[...,:3].min(2)<.80)|(a[...,:3].max(2)-a[...,:3].min(2)>.12); ys,xs=np.where(m); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; rad=max(np.ptp(xs),np.ptp(ys))/2
print("RESULT centre",cx,cy,"radius",rad,"of",n)
def at(x,y): return a[np.clip(np.round(cy+y*rad).astype(int),0,n-1),np.clip(np.round(cx+x*rad).astype(int),0,n-1)]
def mask(x,y): return m[np.clip(np.round(cy+y*rad).astype(int),0,n-1),np.clip(np.round(cx+x*rad).astype(int),0,n-1)]
A=math.radians(30); c,s=math.cos(A),math.sin(A); t=np.linspace(-.24,.24,481); prof=[]
for r in (.37,.50,.66,.82,.965):
    x,y=r*c-t*s,r*s+t*c; k=mask(x,y); mid=240
    lo=mid
    while lo>0 and k[lo-1]: lo-=1
    hi=mid
    while hi<480 and k[hi+1]: hi+=1
    prof.append((r,t[lo]+.004,t[hi]-.004)); print("RESULT chord",r,round(t[lo],3),round(t[hi],3))
tw=lambda r: math.radians(42-26*(r-.3)/.7)
V=[];U=[]
def tri(p,q): V.extend(p); U.extend(q)
def uv(x,y): return ((cx+x*rad+.5)/n,(cy+y*rad+.5)/n)
TH=.016
def blade(phi):
    P=[];Q=[]
    for r,l,h in [(.30,*prof[0][1:])]+prof[1:]:
        f=tw(r); mm=(l+h)/2; row=[];ur=[]
        for tt,z in ((l,0),(mm,TH*1.6),(h,0),(mm,-TH*.6)):
            d=tt-mm*0; loc=(r,d*math.cos(f)-z*math.sin(f),d*math.sin(f)+z*math.cos(f)); row.append((loc[0]*math.cos(phi)-loc[1]*math.sin(phi),loc[0]*math.sin(phi)+loc[1]*math.cos(phi),loc[2]))
            rr=max(r,.36); ur.append(uv(rr*c-tt*s,rr*s+tt*c))
        P.append(row);Q.append(ur)
    for j in range(len(P)-1):
        for k in range(4):
            e=(k+1)%4; p=(P[j][k],P[j+1][k],P[j+1][e],P[j][e]); q=(Q[j][k],Q[j+1][k],Q[j+1][e],Q[j][e])
            tri((p[0],p[1],p[2]),(q[0],q[1],q[2])); tri((p[0],p[2],p[3]),(q[0],q[2],q[3]))
    e=P[-1];q=Q[-1]; tri((e[0],e[1],e[2]),(q[0],q[1],q[2])); tri((e[0],e[2],e[3]),(q[0],q[2],q[3]))
for k in range(12): blade(math.radians(30*k))
# hub: from the bottom skirt over the bolted rim to the dome (radius, height, radius in the picture)
ring=[(.30,-.13,.345),(.345,-.07,.345),(.345,.10,.34),(.325,.125,.32),(.225,.125,.225),(.20,.17,.20),(.12,.225,.12)]; S=16
g=[[(r*math.cos(b),r*math.sin(b),z) for b in np.arange(S)*2*math.pi/S] for r,z,_ in ring]; gu=[[uv(u*math.cos(b),u*math.sin(b)) for b in np.arange(S)*2*math.pi/S] for _,_,u in ring]
for j in range(len(ring)-1):
    for k in range(S):
        e=(k+1)%S; tri((g[j][k],g[j][e],g[j+1][e]),(gu[j][k],gu[j][e],gu[j+1][e])); tri((g[j][k],g[j+1][e],g[j+1][k]),(gu[j][k],gu[j+1][e],gu[j+1][k]))
for k in range(S): tri((g[-1][k],g[-1][(k+1)%S],(0,0,.24)),(gu[-1][k],gu[-1][(k+1)%S],uv(0,0)))
for k in range(S): tri((g[0][(k+1)%S],g[0][k],(0,0,-.13)),(gu[0][(k+1)%S],gu[0][k],uv(.3,.05)))
V=np.array(V);U=np.array(U); f=V.reshape(-1,3,3); N=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]); N/=np.linalg.norm(N,axis=1,keepdims=True)
# outward everywhere: blades by their section's middle, checked per triangle
C=f.mean(1); nb=12*(4*(len(prof)-1)*2+2); 
for q in range(len(f)):
    if q<nb:
        phi=math.radians(30*(q//(nb//12))); lx=C[q,0]*math.cos(phi)+C[q,1]*math.sin(phi); ly=-C[q,0]*math.sin(phi)+C[q,1]*math.cos(phi); ff=tw(lx); r0=np.clip(lx,.37,.965)
        mm=np.interp(r0,[p[0] for p in prof],[(p[1]+p[2])/2 for p in prof]); o=np.array([min(lx,.95),mm*math.cos(ff),mm*math.sin(ff)]); d=np.array([lx,ly,C[q,2]])-o; d=np.array([d[0]*math.cos(phi)-d[1]*math.sin(phi),d[0]*math.sin(phi)+d[1]*math.cos(phi),d[2]])
    else: d=C[q]-np.array([0,0,.03])
    if N[q]@d<0: N[q]*=-1; f[q]=f[q][[0,2,1]]; U.reshape(-1,3,2)[q]=U.reshape(-1,3,2)[q][[0,2,1]].copy()
np.savez(W+"rotor.npz",p=f.reshape(-1,3),n=np.repeat(N,3,0),uv=U); print("RESULT triangles",len(f))
# paint: the hub averaged over its six bolts, so that no light direction turns with it; white ground dark
y,x=np.mgrid[:n,:n]; X,Y=(x-cx)/rad,(y-cy)/rad; rr=np.hypot(X,Y); h=rr<.335; acc=np.zeros((h.sum(),3))
for k in range(6):
    b=k*math.pi/3; acc+=at(X[h]*math.cos(b)-Y[h]*math.sin(b),X[h]*math.sin(b)+Y[h]*math.cos(b))[:,:3]/6
o=a.copy(); o[h,:3]=acc; o[~m,:3]=(.05,.05,.05); o[...,3]=1
def save(q,name,size):
    j=bpy.data.images.new(name,q.shape[1],q.shape[0]); j.pixels.foreach_set(q.astype(np.float32).ravel()); j.scale(size,size); sc=bpy.context.scene; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=92; sc.view_settings.view_transform="Standard"; j.filepath_raw=T+name+".jpg"; j.file_format="JPEG"; j.save()
save(o,"albedo",1024)
one=lambda *q: np.tile(np.array(q,np.float32),(64,64,1))
save(one(1,.72,.35,1),"orm",64); save(one(.5,.5,1,1),"normal",64)
