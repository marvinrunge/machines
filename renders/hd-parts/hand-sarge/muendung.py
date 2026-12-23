"""muendung.py: LAUNCH_OFFSET of every weapon against the front of its barrels in the trial models (mount's axes)"""
import re, sys, numpy as np; sys.argv = ["x"]; exec(open("hand-sarge/profil.py").read().split('if __name__')[0])
off = {}; t = None
for l in open("C:/Projekte/machines/data/original/parmdata.dat", encoding="latin1"):
    m = re.match(r"\s*TYPE\s+(\S+)", l); t = m.group(1) if m else t; m = re.match(r"\s*LAUNCH_OFFSET\s+(\S+)\s+(\S+)\s+(\S+)", l)
    if m: off.setdefault(t, []).append([float(v) for v in m.groups()])
import glob, os
for f in sorted(glob.glob(Z + "A*_*.json")):
    n = os.path.basename(f)[:-5]
    if "VORSTUFE" in n or "VARIANTE" in n: continue
    N, W = rig(n)
    for g, tag in (("l_gun", "_L[RT]*_([A-Z]+(?:_[A-Z]+)*?\\d?)(?=_X\\d|_R_|_T_|$)"), ("gun", "_(?:LR)?T_([A-Z_]+\\d?)(?=_X\\d|_R_|$)")):
        if not any(q["name"] == g for q in N): continue
        m = re.search(tag, n); w = m.group(1) if m else None
        if w not in off: continue
        try: T = tris(n, g, True)
        except ValueError: continue
        P = T.reshape(-1, 3); x = P[:, 0].max(); F = P[P[:, 0] > x - .12]; o = np.array(off[w]); print(f"{n[:58]:58} {g:6}{w:17} offset x {o[:,0].mean():5.2f} y {o[:,1].min():5.2f}..{o[:,1].max():5.2f} z {o[:,2].min():5.2f}..{o[:,2].max():5.2f}   mesh front x {x:5.2f} y {F[:,1].min():5.2f}..{F[:,1].max():5.2f} z {F[:,2].min():5.2f}..{F[:,2].max():5.2f}  dz {(F[:,2].min()+F[:,2].max())/2-(o[:,2].min()+o[:,2].max())/2:5.2f}")
