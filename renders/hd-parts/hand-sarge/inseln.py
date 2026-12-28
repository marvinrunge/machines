"""inseln.py <model> <node>...: the separate pieces of nodes' meshes, joined where their boxes touch"""
import json, sys
d = json.load(open("C:/Projekte/machines/renders/hd-parts/probe-hand/" + sys.argv[1] + ".json"))
for i in map(int, sys.argv[2:]):
    n = d["rig"]["nodes"][i]; B = []
    for p in n["parts"]:
        P, I = p["positions"], p["indices"]
        for t in range(0, len(I), 3):
            c = [P[3 * v:3 * v + 3] for v in I[t:t + 3]]; b = [min(q[a] for q in c) for a in range(3)] + [max(q[a] for q in c) for a in range(3)]
            hit = [x for x in B if all(x[a] - .01 <= b[a + 3] and b[a] - .01 <= x[a + 3] for a in range(3))]
            for x in hit: B.remove(x)
            for x in hit: b = [min(b[a], x[a]) for a in range(3)] + [max(b[a + 3], x[a + 3]) for a in range(3)]
            B.append(b)
    k = 1
    while k:
        k = 0
        for x in list(B):
            for y in list(B):
                if x is not y and x in B and y in B and all(x[a] - .01 <= y[a + 3] and y[a] - .01 <= x[a + 3] for a in range(3)):
                    B.remove(x); B.remove(y); B.append([min(x[a], y[a]) for a in range(3)] + [max(x[a + 3], y[a + 3]) for a in range(3)]); k = 1; break
    print(i, n["name"], [round(v, 2) for v in n["transform"][9:]], "parent", n["parent"]); [print("    x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (b[0], b[3], b[1], b[4], b[2], b[5])) for b in B]
