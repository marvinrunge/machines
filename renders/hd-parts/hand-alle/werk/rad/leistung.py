import os,sys,re
n=int(sys.argv[1]); s=float(sys.argv[2]) if len(sys.argv)>2 else 9.
L=[]
for f in sorted(os.listdir("C:/Projekte/machines/classic/built/models/red")):
    m=re.match(r"(AGGRESSOR|ADMINISTRATOR|CONSTRUCTOR|RESOURCE_CARRIER)_(\d)_?([A-Z]*)_?(.*)\.json$",f)
    if not m or "WIRED" in f: continue
    t,l,sub,lo=m.groups(); L.append(f"{t},{sub or '-'},{l},{lo or '-'}")
w=max(1,round((n*1.6)**.5)); print(";".join(f"Red:{L[i%len(L)]},{(i%w-w/2)*s:.0f},{(i//w)*s-n/w*s/2+10:.0f}" for i in range(n)))
