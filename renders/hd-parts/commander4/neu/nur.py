import json,sys
src,dst,keep=sys.argv[1:4]; keep={int(k) for k in keep.split(",")}
m=json.load(open(src)); m["sprites"]=[]; m["spinners"]=[]
for k,n in enumerate(m["rig"]["nodes"]):
    if k not in keep: n["parts"]=[]
    n["sprites"]=[]; n["spinners"]=[]
json.dump(m,open(dst,"w"))
