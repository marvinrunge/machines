import bpy, numpy as np
W="C:/Projekte/machines/renders/hd-parts/boss/"
def load(n):
    i=bpy.data.images.load(W+n); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1].copy()
def save(a,n):
    h,w=a.shape[:2]; i=bpy.data.images.new("x",w,h); i.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); i.filepath_raw=W+n; i.file_format="PNG"; i.save()
def poly(a,pts,c):
    p=np.array(pts,float)*a.shape[0]/1932; y,x=np.mgrid[:a.shape[0],:a.shape[1]]; m=np.zeros(x.shape,bool)
    for (x0,y0),(x1,y1) in zip(p,np.roll(p,-1,0)):
        if y0!=y1: m^=((y0>y)!=(y1>y))&(x<(x1-x0)*(y-y0)/(y1-y0)+x0)
    a[m,:3]=c
def rect(a,x0,y0,x1,y1,c): poly(a,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c)
bg=.925
a=load("rumpf.png")
rect(a,120,415,327,645,bg); poly(a,[(620,350),(622,392),(700,425),(714,445),(724,560),(830,560),(830,350)],bg)
poly(a,[(413,745),(440,722),(522,722),(545,830),(520,858),(405,858)],bg)
rect(a,1095,410,1306,642,bg); poly(a,[(1568,332),(1768,332),(1768,540),(1646,540),(1640,400),(1580,364)],bg)
poly(a,[(1390,722),(1448,735),(1446,800),(1434,850),(1390,850)],bg)
rect(a,120,1330,285,1530,bg); rect(a,682,1330,835,1530,bg)
rect(a,1314,1336,1486,1534,.09)
save(a,"rumpf-maske.png")
b=load("triebwerk.png"); n=b.shape[0]//2; save(b[:n,:n],"triebwerk-1.png")
