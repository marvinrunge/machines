f="C:/Projekte/machines/renders/hd-parts/turm1/bau/modell.py"; t=open(f,encoding="utf8").read()
def one(a,b):
    global t; assert t.count(a)==1,(t.count(a),a[:60]); t=t.replace(a,b)
one('(.02, -.10), (.02, .10), (-1.02, .10), (-1.10, 0)]','(.80, -.10), (.80, .10), (-1.02, .10), (-1.10, 0)]')
one('(-.06, -.07), (-.06, .07), (-.98, .07)]','(.72, -.07), (.72, .07), (-.98, .07)]')
one('c(.66, .46), c(.78, .43), c(.86, .34)]','c(.56, .46), c(.68, .43), c(.76, .34)]')
one('(-1.12, -.42, -.10, .60)','(-1.12, -.42, -.10, .50)'); one('in (-1.12, .60)','in (-1.12, .50)')
one('((.86, 1), (-1.38, -1))','((.76, 1), (-1.38, -1))')
a=t.index('    k.tube((.87, 0, .57)'); b=t.index('    for i in range(5):')
t=t[:a]+'''    k.tube((.77, 0, .57), (.88, 0, .57), .09, "steel", n=12, wh=.01)
    # the collar the Grunt 2's nozzle sits in, and the hose down into it
    k.tube((.70, 0, -.03), (.90, 0, -.03), .30, "gun", n=16, wh=.016); k.tube((.80, 0, -.03), (.86, 0, -.03), .325, "yellow", n=16, wh=.010)
    H = [Vector((.86, 0, .57)), Vector((.98, 0, .56)), Vector((1.06, 0, .48)), Vector((1.07, 0, .37)), Vector((1.03, 0, .27)), Vector((.98, 0, .16))]
'''+t[b:]
open(f,"w",encoding="utf8",newline="\n").write(t)
