"""writes bau.json and the three lists of views"""
import json, os
D = "C:/Projekte/machines/renders/hd-parts/bau-bunker/"; T = {"extra": [[.44, .455, .47], [.27, .28, .295], [.60, .615, .63]]}
q = lambda t, s, **k: {"textur": f"bunker-{t}-hand", "klein": 1.2, "gross": 3.2, "saat": s, "toene": {**T, **k}}
b = {"id": "GARRISON_1_BUNKER", "typ": "GARRISON", "stufe": 1, "weite": 3.5, "teile": {"wand": q("wall", 7), "vorn": q("front", 3, rubber=[[.80, .79, .74], [.56, .54, .49], [.90, .89, .86]]), "dach": q("roof", 5), "innen": q("interior", 9)},
     "knoten": {"gb1e": ["wand/seite@r", "wand/seite@l", "wand/hinten", "vorn/front", "dach/dach"], "l_d": ["vorn/tuer_l"], "r_d": ["vorn/tuer_r"], "interior": ["innen/raum"]}, "tueren": {"l_d": [0, -5.95, 0], "r_d": [0, 5.95, 0], "interior": [0, 0, 0]}, "sicht": {}}
aus = {k: v for k, v in b["knoten"].items() if k != "interior"}
S = {"": b, "ansicht/": {**b, "knoten": aus, "sicht": {"vorlage": [[32.5, 20.1, 27], [2.6, 0, 2.6], 46], "ganz": [[34, 23, 24], [1.5, 0, 3.4], 36], "tor": [[25, 5, 6.5], [8, 0, 3.2], 42], "hinten": [[-27, 17, 14], [-1, 0, 4], 40], "dach": [[9, 9, 19], [-1, 0, 8.5], 48]}},
     "ansicht-innen/": {**b, "knoten": {"interior": b["knoten"]["interior"]}, "sicht": {"zumtor": [[-8.4, -5.5, 5.2], [4, 1.5, 2.4], 78], "zurueck": [[5.6, 3.0, 4.6], [-7, -1.2, 2.2], 78]}},
     "ansicht-offen/": {**b, "knoten": aus, "sicht": {"tor": [[27, 6, 5.5], [8, 0, 3.4], 42], "seite": [[17, 26, 8], [3, 6, 4], 40]}}}
for d, v in S.items(): os.makedirs(D + d, exist_ok=True); json.dump(v, open(D + d + "bau.json", "w"), indent=1)
