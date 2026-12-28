s = open("../hand-thresher/pose.py", encoding="utf8").read()
s = s.replace('worked out for the Thresher', 'worked out for the Harvester (after hand-thresher/pose.py)').replace('ID = "AGGRESSOR_4_ASSASSIN_LR_PLASMA_RIFLE_X2"', 'ID = "AGGRESSOR_" + os.environ.get("STUFE", "5") + "_ASSASSIN_LR_PLASMA_RIFLE_X2"').replace("bild-hand-thresher-pose", "bild-hand-harvester-pose")
s = s.replace('prints where', 'pose.py gang: the rig\'s own walk instead, any number of legs (the Widow with STUFE=6; the heavy gait takes four-legged machines only)\nprints where')
i = s.index("W = m[\"rig\"][\"animations\"][\"walk\"][\"tracks\"]"); j = s.index("MESH = {i: q"); k = s.index("for k in range(601):")
tools = s[j:k].replace(" LEG = {l[k] for l in legs for k in \"ts\"}", "").replace('LEG = {l[k] for l in legs for k in "ts"}', 'LEG = {i for n, i in ix.items() if len(n) in (3, 4) and n[0] in "lr" and n[1] in "12" and n[2] in "ts"}')
g = tools + '''if sys.argv[1] == "gang":
    T = m["rig"]["animations"]["walk"]["tracks"]; n = max(len(t["samples"]) for t in T); hits = {}; print("walk", n, "samples")
    for f in range(0, n, max(1, n // 24)):
        L = [M.copy() for M in REST]
        for t in T: L[t["node"]] = mat(t["samples"][f % len(t["samples"])])
        for q, o in cut(L).items():
            r = R0[q]; joint = N[q[0]]["parent"] == q[1] or N[q[1]]["parent"] == q[0]
            if o > r * (2 if joint else 1):
                v = hits.setdefault(nm(*q), [r, 0, 0, 0]); v[1] += 1
                if o > v[2]: v[2], v[3] = o, f
    print("more touching than at rest {pair: [at rest, moments of 24, most, at sample]}"); [print("  ", a, b) for a, b in sorted(hits.items(), key=lambda x: -x[1][1])]; sys.exit()
'''
s = s[:i] + g + s[i:j] + s[k:]
open("pose.py", "w", encoding="utf8").write(s)
