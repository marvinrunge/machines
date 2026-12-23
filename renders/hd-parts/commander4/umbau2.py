f="C:/Projekte/machines/renders/hd-parts/commander4/teile.py"; t=open(f,encoding="utf-8").read()
def r(a,b):
    global t; assert t.count(a)==1,(a,t.count(a)); t=t.replace(a,b)
r("~((z < -.066) & (ax_ < .058))","~((z < -.066) & (ax_ < .025 + (-.066 - z) * .35))")
r("hull = bmesh.new()\n",'''old_ = [f for f in H.faces if all(abs(v.co.y) < .0455 and .195 < v.co.z < .335 and abs(v.co.x) > .1 for v in f.verts)]
print("RESULT old louvre faces", len(old_)); bmesh.ops.delete(H, geom=old_, context="FACES")
hull = bmesh.new()
''')
r("np.array([.55, .55, .56])","np.array([.36, .36, .37])")
r("(s_ * (out + .004), z0 + .002)","(s_ * (out - .004), z0 + .002)")
open(f,"w",encoding="utf-8").write(t)
