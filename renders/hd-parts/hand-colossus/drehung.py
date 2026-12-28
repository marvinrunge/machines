"""The turret with all it carries turned a whole round over the hull: where it cuts in, triangles by part, and the least height over the hull. blender -b -P drehung.py"""
import sys; sys.argv = sys.argv[:1]; src = open("C:/Projekte/machines/renders/hd-parts/hand-colossus/schnitt.py", encoding="utf8").read(); exec(src[:src.index("body = {")])
T = next(i for i, n in enumerate(N) if n["name"] == "turret"); under = lambda i: i == T or (N[i]["parent"] >= 0 and under(N[i]["parent"]))
hull = {f"{n['name']}.{j}": tree(np.array(p["positions"]).reshape(-1, 3), np.array(p["indices"]).reshape(-1, 3), world(i)) for i, n in enumerate(N) if n["parts"] and not under(i) and n["name"] != "agb4.cdf" for j, p in enumerate(n["parts"])}
top = [(n["name"] + "/" + N[n["parent"]]["name"], *mesh(i), np.linalg.inv(world(T)) @ world(i)) for i, n in enumerate(N) if n["parts"] and under(i)]
for a in range(0, 360, 15):
    r = {}
    for q, P, F, M in top:
        t, Q = tree(P, F, world(T) @ rot("z", a) @ M)
        for h, (b, _) in hull.items():
            if (n := len(t.overlap(b))): r[q + " in " + h] = n
        if q.startswith("mult2"): d = [(b.find_nearest(Vector(v))[3], h) for v in Q[::5] for h, (b, _) in hull.items()]; r[q + " nearest"] = (round(min(d)[0], 2), min(d)[1])
    print("RESULT", a, r)
t = [(q, tree(P, F, M)[0]) for q, P, F, M in top]; print("RESULT on the turret itself", {(a[0], b[0]): len(a[1].overlap(b[1])) for i, a in enumerate(t) for b in t[i + 1:] if a[1].overlap(b[1])})
