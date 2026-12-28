"""breite.py: outer and inner edge (y, metres from the middle) of thigh foot, shin head and shin foot, standing"""
import json,sys,numpy as np
from gelenke import world
m=json.load(open(sys.argv[1] if len(sys.argv)>1 else '../probe-hand/AGGRESSOR_5_NINJA_PROTO.json')); R=m['rig']; N=R['nodes']; I={}; [I.setdefault(n['name'],i) for i,n in enumerate(N)]
k=[a for a in R['animations'] if 'punch' not in a.lower()]; print(list(R['animations']))
for nm,T in [('bind',None)]+[(a,{t['node']:t['samples'][0] for t in R['animations'][a]['tracks']}) for a in k[:3]]:
    W=world(N,T); o=[]
    for s in 'lr':
        for q in ('thigh','shin'):
            i=I[s+'_'+q]; P=np.concatenate([np.array(p['positions']).reshape(-1,3) for p in N[i]['parts'] if p.get('positions')]); w=P@W[i][:3,:3].T+W[i][:3,3]; y=abs(w[:,1])*np.sign(w[:,1])*(-1 if s=='l' else 1); z=P[:,2]
            sl={'thigh':[('mitte',(z<-.5)&(z>-1.6)),('unten',z<-1.9)],'shin':[('gelenk',z>.2),('oben',(z<.1)&(z>-.7)),('fuss',z<-3)]}[q]
            o.append(s+' '+q+' '+' '.join(f'{n} {y[a].min():.2f}..{y[a].max():.2f}' for n,a in sl))
    print(nm,*o,sep='\n  ')
