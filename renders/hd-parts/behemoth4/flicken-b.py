"""b-2.png with the open round wheel well of a-3 and the smooth half dome of a-2 laid back in. Coordinates in a 1932 px picture."""
import bpy,numpy as np,os
W=os.path.dirname(os.path.abspath(__file__))+"/"; i=bpy.data.images.load(W+"b-2.png"); w,h=i.size
p=np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1].copy(); k=w/1932; Y,X=np.mgrid[:h,:w]; X=X/k; Y=Y/k
def ins(q):
    m=np.zeros((h,w),bool); n=len(q)
    for a in range(n):
        (x1,y1),(x2,y2)=q[a],q[(a+1)%n]
        if y1==y2: continue
        c=((y1>Y)!=(y2>Y))&(X<(x2-x1)*(Y-y1)/(y2-y1)+x1); m^=c
    return m
def sc(q,s,c=None):
    q=np.array(q,float); c=(q.min(0)+q.max(0))/2 if c is None else np.array(c); return (q-c)*s+c
def fill(q,col): p[ins(q)]=[*col,1]
def pic(n): return np.array(bpy.data.images.load(W+n).pixels[:],np.float32).reshape(h,w,4)[::-1]
A=pic("a-3.png"); D=pic("a-2.png"); BLK=(.12,.11,.11)
wells=(((1142,1520),(1150,1480),(1190,1442),(1260,1430),(1330,1438),(1395,1480),(1432,1530),(1433,1575),(1405,1615),(1340,1630),(1275,1632),(1205,1620),(1165,1585)),
 ((133,400),(140,360),(165,340),(195,345),(240,395),(265,450),(283,520),(285,570),(270,590),(230,570),(190,520),(155,465)),
 ((1238,610),(1250,570),(1290,548),(1345,550),(1400,575),(1445,620),(1465,670),(1460,740),(1440,785),(1400,793),(1350,770),(1285,715),(1250,665)))
fill(((1340,770),(1390,770),(1450,770),(1415,812),(1370,812),(1330,785)),BLK)
for q in wells: m=ins(sc(q,1.03)); p[m]=A[m]
for x0,y0,x1,y1 in ((380,1612,578,1748),(600,628,726,748)):
    m=(X>x0)&(X<x1)&(Y>y0)&(Y<y1)&(D[...,0]>.55)&(D[...,1]>.22)&(D[...,2]<.55)&(D[...,0]-D[...,2]>.3)&((D[...,1]-D[...,2])>.08); p[m]=D[m]
o=bpy.data.images.new("o",w,h); o.pixels.foreach_set(p[::-1].astype(np.float32).ravel()); o.filepath_raw=W+"b-block.png"; o.file_format="PNG"; o.save()
