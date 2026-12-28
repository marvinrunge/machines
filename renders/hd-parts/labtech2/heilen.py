"""Hand repairs. Tech Boy: facet cracks inside the plates healed and the pods' glass rods replaced, both guided by the corrected blockout.
Lab Tech B: frame, tray corners and base lip that one view had in yellow back to the red of the other three."""
import sys; W="C:/Projekte/machines/renders/hd-parts/"; sys.path.insert(0,W+"labtech2")
import numpy as np
from glatt import load,save,box,glatt
grow=lambda m,r:box(m.astype(np.float32),r)>1e-4
shrink=lambda m,r:~grow(~m,r)
red=lambda c:(c[...,0]>.25)&(c[...,1]<c[...,0]*.62)&(c[...,2]<c[...,0]*.62)
orange=lambda c:(c[...,0]>.6)&(c[...,1]>c[...,0]*.34)&(c[...,1]<c[...,0]*.62)&(c[...,2]<c[...,1]*.8)
for v in "AB":
    G,O,N=(load(W+"techboy3/"+f) for f in (f"{v}-2.png",f"block-{v}-alt.png",f"block-{v}.png")); g,o,n=G[...,:3],O[...,:3],N[...,:3]
    inside=shrink(red(n)&~orange(n),7); crack=grow((np.abs(o-n).max(-1)>.035)&inside,8)&inside; ok=inside&~crack; fill=np.zeros_like(g); have=np.zeros(g.shape[:2],bool)
    for r in (10,18,34,60):
        w=box(ok.astype(np.float32),r); f=box(g*ok[...,None],r)/np.maximum(w,1e-6)[...,None]; t=crack&~have&(w>.08); fill[t]=f[t]; have|=t
    rng=np.random.default_rng(1); fill+=box(rng.normal(0,.03,g.shape[:2]+(1,)).astype(np.float32),1)
    a=box((crack&have).astype(np.float32),3)[...,None]*inside[...,None]; g[:]=g*(1-a)+np.where(have[...,None],fill,g)*a
    h=G.shape[0]; po=orange(o)|orange(n); pod=grow(grow(po,3)&(np.abs(o-n).max(-1)>.03)|po,5); a=box(pod.astype(np.float32),2)[...,None]; m=glatt(N)[...,:3]; g[:]=g*(1-a)+m*a
    print(v,"healed px",int((crack&have).sum()),"pod px",int(pod.sum())); save(np.clip(glatt(G),0,1),W+f"techboy3/{v}.png")
G=load(W+"labtech2/B-2.png"); c=G[...,:3]; k=2048/1932
def rot(x0,y0,x1,y1,no=()):
    s=(slice(int(y0*k),int(y1*k)),slice(int(x0*k),int(x1*k))); p=c[s]; hi=p.max(-1); m=(hi>.16)&(p[...,1]>p[...,0]*.42)&(p[...,2]<p[...,1]*.72)
    yy,xx=np.mgrid[s]
    for a,b,d,e in no: m&=~((xx>a*k)&(xx<d*k)&(yy>b*k)&(yy<e*k))
    m&=~((p[...,0]>.8)&(p[...,1]<p[...,0]*.55)); q=box(m.astype(np.float32),1)[...,None]; p[:]=p*(1-q)+np.stack([hi*.86,hi*.2,hi*.17],-1)*q
rot(240,140,378,405); rot(378,230,412,405); rot(645,85,728,290); rot(600,85,646,121); rot(245,285,330,390); rot(485,745,670,835); rot(278,1052,328,1215)
save(np.clip(G,0,1),W+"labtech2/B.png")
