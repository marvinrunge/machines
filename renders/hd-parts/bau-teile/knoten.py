"""Lists a building's nodes: knoten.py <model json>...   (index, name, parent, place, triangles, extent, textures)"""
import json, sys, numpy as np
for f in sys.argv[1:]:
    m = json.load(open(f, encoding='utf8')); print('##', f, [k for k in m], [k for k in m['rig']])
    N = m['rig']['nodes']
    for i, n in enumerate(N):
        P = [np.array(p['positions']).reshape(-1, 3) for p in n['parts']]; t = sum(len(p['indices']) // 3 for p in n['parts']); T = np.array(n['transform'])
        b = (np.concatenate(P).min(0).round(2).tolist(), np.concatenate(P).max(0).round(2).tolist()) if P else ''
        print(i, n['name'], 'p', n['parent'], 'at', T[9:].round(2).tolist(), '' if np.abs(T[:9].reshape(3, 3) - np.eye(3)).max() < 1e-3 else 'TURNED ' + str(T[:9].round(2).tolist()), 'tri', t, b, sorted({str((p.get('maps') or {}).get('albedo', p.get('texture'))).split('/')[-1] for p in n['parts']})[:8])
