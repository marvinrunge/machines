import json,sys,numpy as np
for ID in sys.argv[1:]:
    m=json.load(open(f"C:/Projekte/machines/classic/built/models/red/{ID}.json")); r=m['rig']
    print("==",ID,[k for k in m],{k:(v if len(str(v))<900 else str(v)[:900]) for k,v in r.items() if k!='nodes'}); print('sprites',str(m.get('sprites'))[:300],'spinners',str(m.get('spinners'))[:300])
    for i,n in enumerate(r['nodes']):
        print(i,n['name'],n['parent'],[round(v,2) for v in n['transform']],len(n['parts']),'spr',str(n['sprites'])[:400],'spin',str(n['spinners'])[:200])
        if n['name'].startswith('inter') or n['parent']>0 and r['nodes'][n['parent']]['name']=='interior':
            for p in n['parts']:
                a=np.array(p['positions']).reshape(-1,3); print('    ',p.get('texture'),p.get('maps'),p['diffuse'],p.get('emissive'),len(p['indices'])//3,a.min(0).round(2),a.max(0).round(2),[k for k in p if k not in('positions','normals','uvs','indices','texture','diffuse','ambient','emissive','ao','maps')])
