import json,sys,numpy as np
np.set_printoptions(precision=2,suppress=True)
for f in sys.argv[1:]:
    m=json.load(open(f)); N=m['rig']['nodes']; print(f, m['rig']['idle'],m['rig']['upperBody'])
    for t in m['rig']['animations']['construct']['tracks']:
        S=np.array(t['samples']); n=N[t['node']]; r=np.array(n['transform']); X=S[:,0:3]; Xr=r[0:3]
        yaw=np.degrees(np.arctan2(X[:,1],X[:,0])); pit=np.degrees(np.arcsin(X[:,2])); roll=np.degrees(np.arctan2(S[:,5],S[:,8]))
        print(f"{n['name']:9} {len(S)} rest yaw {np.degrees(np.arctan2(Xr[1],Xr[0])):.0f} pitch {np.degrees(np.arcsin(Xr[2])):.0f} | yaw {yaw.min():.0f}..{yaw.max():.0f} pitch {pit.min():.0f}..{pit.max():.0f} pos range {np.ptp(S[:,9:12],0)} zrow3 {S[0,6:9]}")
