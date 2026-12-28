import json,sys,numpy as np
for f in sys.argv[1:]:
    m=json.load(open(f)); N=m['rig']['nodes']; print('#',f,m.keys(),m['rig'].keys())
    print({k:(v if not isinstance(v,(list,dict)) else (type(v).__name__,len(v))) for k,v in N[3].items()})
    for i,n in enumerate(N):
        P=[np.array(p['positions'],float).reshape(-1,3) for p in n['parts']]
        b='' 
        if P: Q=np.concatenate(P); b=f"{Q.min(0).round(2).tolist()} {Q.max(0).round(2).tolist()}"
        print(i,n['name'],'par',n.get('parent'),[ (k,np.round(v,3).tolist()) for k,v in n.items() if isinstance(v,list) and len(v) in(3,4,12,16) and k not in('parts','spinners') and all(isinstance(x,(int,float)) for x in v)], 'tri',sum(len(p['indices'])//3 for p in n['parts']),b,sorted({(p.get('maps')or{}).get('albedo',p.get('texture') or '?').split('/')[-2 if p.get('maps') else -1] for p in n['parts']}))
