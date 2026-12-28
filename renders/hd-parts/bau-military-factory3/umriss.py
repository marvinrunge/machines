"""the original's shape as polygons: coplanar triangles of one part joined; umriss.py <ID> [node..] -> per face corners, normal, area, texture"""
import json,sys,numpy as np
m=json.load(open(f'C:/Projekte/machines/classic/models/red/{sys.argv[1]}.json',encoding='utf8'));want=sys.argv[2:]
for n in m['rig']['nodes']:
    if want and n['name'] not in want or n['name']=='interior' or n['name'].endswith('.cdf'): continue
    print('##',n['name'],np.round(n['transform'],2).tolist())
    faces={}
    for p in n['parts']:
        P=np.array(p['positions']).reshape(-1,3).round(2);I=np.array(p['indices']).reshape(-1,3);tx=(p.get('texture') or '-').split('/')[-1]
        for t in I:
            a,b,c=P[t];N=np.cross(b-a,c-a);L=np.linalg.norm(N)
            if L<1e-4: continue
            N=N/L;d=N@a;k=next((k for k in faces if k[0]==tx and np.dot(k[1],N)>.9995 and abs(k[2]-d)<.03),None)
            if k is None:k=(tx,tuple(N),d);faces[k]=[]
            faces[k].append([tuple(a),tuple(b),tuple(c)])
    for (tx,N,d),T in sorted(faces.items(),key=lambda q:q[0][0]):
        # join over shared edges, walk the outline
        while T:
            g=[T.pop()];go=True
            while go:
                go=False
                for t in T[:]:
                    if any(len(set(t)&set(x))>=2 for x in g): g.append(t);T.remove(t);go=True
            E={}
            for t in g:
                for i in range(3):E[(t[i],t[(i+1)%3])]=1
            E={e for e in E if (e[1],e[0]) not in E};nx={}
            for a,b in E:nx.setdefault(a,b)
            out=[]
            if nx:
                s=next(iter(nx));q=s
                while q in nx and len(out)<60:
                    out.append(q);q=nx.pop(q)
            A=sum(np.linalg.norm(np.cross(np.subtract(t[1],t[0]),np.subtract(t[2],t[0])))/2 for t in g)
            if A>.05: print(tx,'n',np.round(N,2).tolist(),'A',round(A,1),' '.join('(%g,%g,%g)'%q for q in out))
