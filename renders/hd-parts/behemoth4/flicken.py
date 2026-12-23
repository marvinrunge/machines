"""a-1.png with its wrong places blocked in: lamp instead of the side mark, ribbed well, ribs instead of pipes, plain red roof. Coordinates in a 1932 px picture."""
import bpy,numpy as np,os
W=os.path.dirname(os.path.abspath(__file__))+"/"; i=bpy.data.images.load(W+"a-1.png"); w,h=i.size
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
RED=(.68,.2,.19); BLK=(.09,.09,.095); G=(.2,.2,.21); YEL=(.98,.74,.12)
for q in (((352,366),(436,372),(432,482),(350,456)),((1092,318),(1174,334),(1172,422),(1092,396)),((1538,1343),(1654,1343),(1654,1420),(1538,1420))): fill(q,RED); fill(sc(q,(.72,.72)),BLK); fill(sc(q,(.5,.42)),YEL)
wells=(((1142,1520),(1150,1480),(1190,1442),(1260,1430),(1330,1438),(1395,1480),(1432,1530),(1433,1575),(1405,1615),(1340,1630),(1275,1632),(1205,1620),(1165,1585)),
 ((133,400),(140,360),(165,340),(195,345),(240,395),(265,450),(283,520),(285,570),(270,590),(230,570),(190,520),(155,465)),
 ((1238,610),(1250,570),(1290,548),(1345,550),(1400,575),(1445,620),(1465,670),(1460,740),(1440,785),(1400,793),(1350,770),(1285,715),(1250,665)))
for q in wells:
    for s,c in ((.965,BLK),(.85,G),(.8,BLK),(.66,G),(.61,BLK),(.47,G),(.42,BLK),(.26,(.3,.3,.31))): fill(sc(q,s),c)
for q in (((356,1518),(388,1512),(426,1628),(400,1655),(356,1640)),((599,1518),(572,1512),(540,1628),(560,1655),(599,1640)),((730,540),(771,540),(771,640),(722,660),(714,640)),((1585,690),(1625,676),(1655,735),(1645,762),(1600,772)),((1768,645),(1806,645),(1780,745),(1742,750))):
    m=ins(q); s=(X%14)<6; p[m&s]=[*G,1]; p[m&~s]=[*BLK,1]
for q in (((528,183),(802,247),(802,266),(715,280),(652,293),(530,205)),((1140,207),(1238,162),(1318,162),(1282,212))):
    m=ins(q)&(p[...,0]>.5); p[m]=[*RED,1]
o=bpy.data.images.new("o",w,h); o.pixels.foreach_set(p[::-1].astype(np.float32).ravel()); o.filepath_raw=W+"a-block.png"; o.file_format="PNG"; o.save()
