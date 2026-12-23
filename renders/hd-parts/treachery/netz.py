"""The Treachery weapon as a clean six-fold mesh: one sixth of block and muzzle built to Meshy's measures (its face
towards -y), Meshy's surface baked onto it, the glowing floor, the crystal and the stepped rear (which Meshy lost)
after the drawing, their metal taken from the baked steel bar and jaw. Six turns of that make treachery.glb.
Sector coordinates: x along the axis (front negative), z across the face, h outward from the axis."""
import bpy, math, sys
import numpy as np
W="C:/Projekte/machines/renders/hd-parts/treachery/"; PX=2048; STRIP=.25
T30=math.tan(math.radians(30)); F=[]   # (verts (x,z,h), tag, uv or None)
def face(vs,out,tag="bake",uv=None):
    a=np.array(vs,float); n=np.zeros(3)
    for i in range(1,len(a)-1): n+=np.cross(a[i]-a[0],a[i+1]-a[0])
    if np.dot(n,out)<0: a=a[::-1]; uv=uv[::-1] if uv is not None else None
    F.append((a,tag,uv,np.array(out,float)))
def box(poly,h0,h1):
    """a prism over an (x,z) outline"""
    c=np.mean(poly,0); face([(x,z,h1) for x,z in poly],(0,0,1))
    for p,q in zip(poly,poly[1:]+poly[:1]):
        m=(np.array(p)+q)/2-c; d=np.array(q)-p; n=np.array([d[1],-d[0]]); n=n if n@m>0 else -n
        face([(*p,h0),(*q,h0),(*q,h1),(*p,h1)],(*n,0))
rect=lambda x0,x1,z0,z1:[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
# strip patches (u0,u1 of the lower quarter): crystal, groove glow, lit inside
def st(u0,u1,a,b): return (u0+(u1-u0)*a, STRIP*(.04+.92*b))
glow=lambda h,z:st(.27,.45,min(1,h/.45),.5+z)
def inner(x,k): return st(.48,.72,min(1,max(0,(x+.585)/.5)),k)
# --- muzzle
f,xc,xs,xb,xi=-.585,-.545,-.19,-.035,-.085
for s in (1,-1):
    A=lambda x,d=0:(x,s*.045,.548-d); K=lambda x,d=0:(x,s*(.295-d*.5),.511-d*.866); Ai=lambda x:(x,s*.045,.449); Ki=lambda x:(x,s*.237,.4105)
    face([A(f,.025),K(f,.025),K(xc),A(xc)],(-1,0,1)); face([A(xc),K(xc),K(xb),A(xb)],(0,s*.3,1))
    face([Ai(f),Ki(f),K(f,.025),A(f,.025)],(-1,0,0))
    face([Ai(f),Ki(f),Ki(xi),Ai(xi)],(0,0,-1),"strip",[inner(f,0),inner(f,1),inner(xi,1),inner(xi,0)])
    face([Ai(f),A(f,.025),A(xc),A(xs),Ai(xs)],(0,-s,0),"strip",[inner(f,0),inner(f,.4),inner(xc,.5),inner(xs,.5),inner(xs,0)])
c=.045
face([(xs,-c,.449),(xs,c,.449),(xs,c,.548),(xs,-c,.548)],(-1,0,0),"strip",[inner(xs,0),inner(xs,1),inner(xs,1),inner(xs,0)])
face([(xs,-c,.449),(xs,c,.449),(xi,c,.449),(xi,-c,.449)],(0,0,-1),"strip",[inner(xs,0),inner(xs,.2),inner(xi,.2),inner(xi,0)])
face([(xs,-c,.548),(xs,c,.548),(xb,c,.548),(xb,-c,.548)],(0,0,1))
# --- block
H=.562; E=H*T30; r0,r1,rz=.282,.834,.222; xe=.86; fl=.537
face([(xb,-E,H),(xb,-.295,.511),(xb,-c,.548),(xb,c,.548),(xb,.295,.511),(xb,E,H)],(-1,0,0))
face([(xb,-E,H),(xb,E,H),(r0,E,H),(r0,rz,H),(r0,-rz,H),(r0,-E,H)],(0,0,1))
for s in (1,-1):
    face([(r0,s*rz,H),(r0,s*E,H),(xe,s*E,H),(xe,s*rz,H),(r1,s*rz,H)],(0,0,1))
    face([(r0,s*rz,H),(r1,s*rz,H),(r1,s*rz,fl),(r0,s*rz,fl)],(0,-s,0))
face([(r1,-rz,H),(r1,rz,H),(xe,rz,H),(xe,-rz,H)],(0,0,1))
face([(r0,-rz,H),(r0,rz,H),(r0,rz,fl),(r0,-rz,fl)],(1,0,0)); face([(r1,-rz,H),(r1,rz,H),(r1,rz,fl),(r1,-rz,fl)],(-1,0,0))
face([(r0,-rz,fl),(r0,rz,fl),(r1,rz,fl),(r1,-rz,fl)],(0,0,1))
bar=len(F); box(rect(.156,.253,-.292,.297),H,.580)
box([(-.022,-.163),(.102,-.108),(.102,.104),(-.022,.162)],H,.585)
for z in (.2226,-.2226): box([(.060+.045*math.cos(math.radians(60*k)),z+.045*math.sin(math.radians(60*k))) for k in range(6)],H,.594)
for z0,z1 in ((.180,.208),(-.207,-.181)): box(rect(.286,.833,z0,z1),fl,.568)
for z in (.137,.089,-.084,-.134): box(rect(.375,.833,z-.009,z+.009),fl,.568)
box(rect(.443,.833,-.049,.054),fl,.571)
jaw=1  # the outer jaw face of s=1
# --- rings about the axis: the parts that are no bake
def ring(xa,ha,xz,hz,out,tag):
    """a band of the hexagon between (xa,ha) and (xz,hz)"""
    v=[(xa,-ha*T30,ha),(xa,ha*T30,ha),(xz,hz*T30,hz),(xz,-hz*T30,hz)]
    if tag=="glow": face(v,out,"strip",[glow(ha,-.4),glow(ha,.4),glow(hz,.4),glow(hz,-.4)])
    elif tag=="lit": face(v,out,"strip",[inner(-.14,0),inner(-.14,1),inner(-.1,1),inner(-.1,0)])
    else: face(v,out,tag,[(p[1]/.6+.5, 0. if i<2 else 1.) for i,p in enumerate(v)])
xt=-.15
ring(xi,.115,xi,.15,(-1,0,0),"glow")
G=((.15,.185),(.225,.26),(.30,.335),(.375,.45))
for i,(a,b) in enumerate(G):
    ring(xi,a,xt,a,(0,0,-1),"lit"); ring(xt,a,xt,b,(-1,0,0),"dark")
    if i<3: ring(xt,b,xi,b,(0,0,1),"lit"); ring(xi,b,xi,G[i+1][0],(-1,0,0),"glow")
ring(xi,.12,-.23,.12,(0,0,1),"dark"); ring(-.23,.12,-.23,.07,(-1,0,0),"dark")
# crystal: six-sided, a little wider towards the front, with a point
def cr(x,h): return [(x,-h*T30,h),(x,h*T30,h)]
face(cr(-.2,.075)+cr(-.60,.098)[::-1],(0,0,1),"strip",[st(0,.25,.1,.95),st(0,.25,.45,.95),st(0,.25,.5,.35),st(0,.25,.05,.35)])
face(cr(-.60,.098)+[(-.75,0,0)],(-1,0,1),"strip",[st(0,.25,.55,.35),st(0,.25,.95,.35),st(0,.25,.75,.02)])
# stepped rear
ring(xe,H,xe,.50,(1,0,0),"dark"); x=xe; h=.50
for hn,dx,tag in ((.42,.065,"steel"),(.34,.05,"dark"),(.27,.05,"steel"),(.205,.04,"dark"),(.15,.04,"steel")):
    ring(x,h,x+dx,h,(0,0,1),tag); x+=dx; ring(x,h,x,hn,(1,0,0),tag); h=hn
ring(x,.15,x,.10,(1,0,0),"glow")
q=lambda x,a,r:(x,r*math.sin(math.radians(a)),r*math.cos(math.radians(a)))
xq=x+.07; Z=[(-30,.115),(0,.115),(0,.09),(30,.09)]; C=[q(xq,*k) for k in Z]; D=[q(x,*k) for k in Z]
for i,o in ((0,(0,-.2,1)),(1,(0,1,0)),(2,(0,.2,1))): face([D[i],D[i+1],C[i+1],C[i]],o,"dark",[(.1,0),(.4,0),(.4,.5),(.1,.5)])
face([D[0],C[0],q(xq,-30,.09),q(x,-30,.09)],(0,-1,0),"dark",[(.1,0),(.1,.5),(.2,.5),(.2,0)])
face([(xq,0,0)]+C,(1,0,0),"steel",[(.5,.9),(.3,.1),(.5,.1),(.5,.3),(.7,.3)])
pos=lambda a:np.c_[a[:,0],-a[:,2],a[:,1]]
bad=0
for a,tag,_,out in F:
    p=pos(a); n=np.zeros(3)
    for i in range(1,len(p)-1): n+=np.cross(p[i]-p[0],p[i+1]-p[0])
    bad+=n@np.array([out[0],-out[2],out[1]])<=0
print("RESULT faces",len(F),"turned inside out",bad)

# --- bake Meshy's surface onto the sector's own faces
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=W+"m75/model.glb"); hi=next(o for o in bpy.data.objects if o.type=="MESH")
bi=[i for i,k in enumerate(F) if k[1]=="bake"]; V=[];P=[]
for i in bi: P.append(tuple(range(len(V),len(V)+len(F[i][0])))); V+=[tuple(p) for p in pos(F[i][0])]
me=bpy.data.meshes.new("lo"); me.from_pydata(V,[],P); lo=bpy.data.objects.new("lo",me); sc.collection.objects.link(lo)
bpy.context.view_layer.objects.active=lo; bpy.ops.object.select_all(action="DESELECT"); lo.select_set(True)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.003,scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
uv=me.uv_layers.active.data; U=np.array([l.uv[:] for l in uv]); U-=U.min(0); U/=U.max(0); U=U*[.99,.74]+[.005,.255]
for l,u in zip(uv,U): l.uv=u
mat=hi.data.materials[0]; nt=mat.node_tree; src={}
for n in nt.nodes:
    if n.type!="TEX_IMAGE" or not n.image: continue
    for l in n.outputs["Color"].links:
        t=l.to_node.type
        if t=="NORMAL_MAP": src["N"]=n
        elif t=="BSDF_PRINCIPLED" and l.to_socket.name=="Base Color": src["C"]=n
        elif t in("SEPRGB","SEPARATE_COLOR","SEPARATE_RGB"): src["O"]=n
print("RESULT maps",{k:n.image.size[:] for k,n in src.items()})
om=next(n for n in nt.nodes if n.type=="OUTPUT_MATERIAL"); surf=om.inputs["Surface"].links[0].from_socket; em=nt.nodes.new("ShaderNodeEmission")
lm=bpy.data.materials.new("m"); lm.use_nodes=True; me.materials.append(lm); ln=lm.node_tree.nodes; ll=lm.node_tree.links
sc.render.engine="CYCLES"; sc.cycles.device="CPU"; b=sc.render.bake; b.use_selected_to_active=True; b.cage_extrusion=.03; b.max_ray_distance=.09; b.margin=6
hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo; M={}
for k,cs in (("C","sRGB"),("O","Non-Color"),("N","Non-Color")):
    im=bpy.data.images.new("b"+k,PX,PX,alpha=False); im.colorspace_settings.name=cs; t=ln.new("ShaderNodeTexImage"); t.image=im
    for n in ln: n.select=False
    t.select=True; ln.active=t
    if k!="N": nt.links.new(src[k].outputs["Color"],em.inputs["Color"]); nt.links.new(em.outputs[0],om.inputs["Surface"]); sc.cycles.samples=1; bpy.ops.object.bake(type="EMIT")
    else: nt.links.new(surf,om.inputs["Surface"]); sc.cycles.samples=4; bpy.ops.object.bake(type="NORMAL",normal_space="TANGENT")
    M[k]=(t,np.array(im.pixels[:],np.float32).reshape(PX,PX,4))
# --- the painted quarter
n=int(PX*STRIP); yy,xx=np.mgrid[0:n,0:PX]; u=xx/PX; rng=np.random.default_rng(4)
def cloud(c):
    g=rng.random((n//c+3,PX//c+3)); y=yy/c; x_=xx/c; i=y.astype(int); j=x_.astype(int); a=y-i; d=x_-j; a=a*a*(3-2*a); d=d*d*(3-2*d)
    return (g[i,j]*(1-a)+g[i+1,j]*a)*(1-d)+(g[i,j+1]*(1-a)+g[i+1,j+1]*a)*d
N=(cloud(130)+cloud(60)*.5+cloud(5)*.12)/1.62; fine=(cloud(9)+cloud(4))/2
C=np.zeros((n,PX,3)); red=np.array([.95,.08,.06]); hot=np.array([1,.24,.17]); deep=np.array([.62,.03,.03])
def put(m,c): C[m]=c[m]
w=lambda k:k[...,None]
k=np.clip((N-.3)*2.4,0,1); cry=deep*(1-w(k))+red*w(k); k2=np.clip((N-.62)*5,0,1); cry=cry*(1-w(k2))+hot*w(k2); put(u<.26,cry)
a=np.clip((u-.27)/.18,0,1); g=w(1.05-.5*a)*(red*.75+hot*.25)*w(.9+.2*N); put((u>=.26)&(u<.465),np.minimum(g,1))
a=np.clip((u-.48)/.24,0,1); g=w(a**1.6*.72)*np.array([1,.07,.06])+w(.07+.09*fine*(1-a)); put(u>=.465,g*w(.75+.5*N))
c4=M["C"][1]; c4[:n,:,:3]=np.clip(C,0,1); M["O"][1][:n,:,:3]=[1,.72,.0]; M["N"][1][:n,:,:3]=[.5,.5,1]
for t,p in M.values(): t.image.pixels.foreach_set(p.ravel()); t.image.update(); t.image.pack()
# --- uv of the borrowed metal, the final positions, six turns
start={}; q=0
for i in bi: start[i]=q; q+=len(F[i][0])
def patch(i,xz0,xz1,flip):
    """affine (x,z) -> uv of baked face i, then a unit square laid into the rectangle xz0..xz1"""
    a=F[i][0][:,:2]; sol=np.linalg.lstsq(np.c_[a,np.ones(len(a))],U[start[i]:start[i]+len(a)],rcond=None)[0]
    def at(p,q):
        p,q=min(1,max(0,p)),min(1,max(0,q)); x=xz0[0]+(xz1[0]-xz0[0])*(p if flip else q); z=xz0[1]+(xz1[1]-xz0[1])*(q if flip else p); return np.array([x,z,1])@sol
    return at
steel=patch(bar,(.166,-.28),(.243,.285),False); dark=patch(jaw,(-.53,.06),(-.05,.28),True)
def shape(a,tag):
    a=a.copy(); h=a[:,2].copy()
    if tag=="bake":
        k=(a[:,0]>=xb-1e-6)&(h>.53); a[k,2]=np.where(h[k]<H-1e-6,H+(h[k]-H)*1.9,H+(h[k]-H)*1.6)
    a[:,0]=np.interp(a[:,0],[-.75,-.585,-.19,-.035,.282,.86,1.175],[-.655,-.52,-.175,-.035,.255,.61,.88]); return a
V=[];P=[];UV=[]
for i,(a,tag,guv,_) in enumerate(F):
    U_=U[start[i]:start[i]+len(a)] if tag=="bake" else guv if tag=="strip" else [(steel if tag=="steel" else dark)(*k) for k in guv]
    p=pos(shape(a,tag))
    for s in range(6):
        w6=math.radians(60*s); R=np.array([[1,0,0],[0,math.cos(w6),-math.sin(w6)],[0,math.sin(w6),math.cos(w6)]])
        P.append(tuple(range(len(V),len(V)+len(a)))); V+=[tuple(k) for k in p@R.T]; UV+=list(U_)
m2=bpy.data.meshes.new("treachery"); m2.from_pydata(V,[],P); l=m2.uv_layers.new(name="UVMap")
for d,k in zip(l.data,UV): d.uv=(float(k[0]),float(k[1]))
m2.materials.append(lm); o2=bpy.data.objects.new("treachery",m2); sc.collection.objects.link(o2)
bsdf=next(n for n in ln if n.type=="BSDF_PRINCIPLED"); ll.new(M["C"][0].outputs["Color"],bsdf.inputs["Base Color"])
sp=ln.new("ShaderNodeSeparateColor"); ll.new(M["O"][0].outputs["Color"],sp.inputs[0]); ll.new(sp.outputs[1],bsdf.inputs["Roughness"]); ll.new(sp.outputs[2],bsdf.inputs["Metallic"])
nm=ln.new("ShaderNodeNormalMap"); ll.new(M["N"][0].outputs["Color"],nm.inputs["Color"]); ll.new(nm.outputs[0],bsdf.inputs["Normal"])
for o in (hi,lo): bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=W+"treachery.glb",export_format="GLB",export_image_format="JPEG",export_jpeg_quality=92)
A=np.array(V); print("RESULT tris",sum(len(p)-2 for p in P),"box",A.min(0).round(3),A.max(0).round(3))
im=M["C"][0].image; im.filepath_raw=W+"karte.png"; im.file_format="PNG"; im.save()
