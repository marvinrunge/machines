# The drawn launcher (w4-1.png: front, side, back, roof) laid on a box of the original's measures, front towards -Y.
import bpy,bmesh,numpy as np
W="C:/Projekte/machines/renders/hd-parts/commander4/neu/"
bpy.ops.wm.read_factory_settings(use_empty=True)
X,Y,Z,b=1.33/2,2.16/2,1.99/2,.075
mats={}; box={}
for n,f in (("front","wa"),("side","wb"),("back","wc"),("roof","wd")):
    im=bpy.data.images.load(W+f+".png"); w,h=im.size; p=np.array(im.pixels[:],np.float32).reshape(h,w,4)[...,:3]; d=p.min(2)<.8
    c=np.where(d.mean(0)>.3)[0]; r=np.where(d.mean(1)>.3)[0]; box[n]=(c[0]/w,(c[-1]+1)/w,r[0]/h,(r[-1]+1)/h); print("RESULT",n,box[n])
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; q=next(x for x in t.nodes if x.type=="BSDF_PRINCIPLED"); i=t.nodes.new("ShaderNodeTexImage"); i.image=im; t.links.new(i.outputs[0],q.inputs["Base Color"]); q.inputs["Roughness"].default_value=.8; mats[n]=m
bm=bmesh.new(); uv=bm.loops.layers.uv.new(); names=list(mats)
ring=lambda y,i:[bm.verts.new((sx*(X-i),y,sz*(Z-i))) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]
R=[ring(-Y,b*.8),ring(-Y+b,0),ring(Y-b,0),ring(Y,b*.8)]
def face(vs,n):
    f=bm.faces.new(vs); f.material_index=names.index(n); u0,u1,v0,v1=box[n]; bm.normal_update()
    for l in f.loops:
        x,y,z=l.vert.co
        s,t={"front":((x+X)/2/X,(z+Z)/2/Z),"back":((X-x)/2/X,(z+Z)/2/Z),"side":((Y-y)/2/Y,(z+Z)/2/Z),"roof":((x+X)/2/X,(y+Y)/2/Y)}[n]
        l[uv].uv=(u0+(u1-u0)*(.004+.992*s),v0+(v1-v0)*(.004+.992*t))
face(R[0],"front"); face(R[3][::-1],"back")
for k in range(4):
    j=(k+1)%4; face([R[0][k],R[1][k],R[1][j],R[0][j]],"front"); face([R[2][k],R[3][k],R[3][j],R[2][j]],"back"); face([R[1][k],R[2][k],R[2][j],R[1][j]],"roof" if k in (0,2) else "side")
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new("w"); bm.to_mesh(me); [me.materials.append(m) for m in mats.values()]
o=bpy.data.objects.new("werfer",me); bpy.context.scene.collection.objects.link(o); bpy.ops.export_scene.gltf(filepath=W+"quader.glb")
