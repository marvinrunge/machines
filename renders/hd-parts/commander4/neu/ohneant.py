import json,sys
m=json.load(open(sys.argv[1]))
for p in m["rig"]["nodes"][2]["parts"]:
    I=p["indices"]; P=p["positions"]; k=[t for t in range(0,len(I),3) if max(P[3*i+2] for i in I[t:t+3])<2.5]
    for a,s in (("positions",3),("normals",3),("uvs",2)):
        if p.get(a): p[a]=[v for t in k for i in I[t:t+3] for v in p[a][s*i:s*i+s]]
    p["indices"]=list(range(3*len(k)))
json.dump(m,open(sys.argv[1],"w"))
