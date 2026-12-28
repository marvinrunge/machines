W="C:/Projekte/machines/renders/hd-parts/"
def ed(p,L):
    t=open(W+p,encoding="utf8").read()
    for a,b in L: assert t.count(a)==1,(p,a); t=t.replace(a,b)
    open(W+p,"w",encoding="utf8",newline="\n").write(t)
ed("ballista3/bau/bauen.py",[('Wh = piece("rad")','z = np.load(R + "renders/hd-parts/rad/rad.npz"); Wh = z["p"], z["n"], z["uv"]        # the hand-modelled wheel all wheeled machines share'),("the hand-built wheel (rad.py) six times","the shared hand-modelled wheel (hd-parts/rad) six times")])
ed("ballista3/bau/bauen.sh",[("aggressor-3-ballista-{hull,vortex,launcher} renders/hd-parts/hand-alle/stufe/wheel-hd","aggressor-3-ballista-{hull,vortex,launcher}"),("werfer; rad.py)","werfer)")])
ed("behemoth4/bau/bauen.py",[('    d = f"meshy/textures/constructor-4-behemoth-{tex}/";','    d = "meshy/textures/wheel-hd/" if tex == "wheel" else f"meshy/textures/constructor-4-behemoth-{tex}/";'),
('N[i_of["hip"]]["spinners"] = [];','''z = np.load(R + "renders/hd-parts/rad/rad.npz")     # the hand-modelled wheel all wheeled machines share, brought to the old wheels' size; hubs outwards
for n, q in zip(N, O):
    if n["name"] in ("l_w1", "l_w2", "r_w1", "r_w2"):
        v = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in q["parts"]]); lo, hi = v.min(0), v.max(0); f = np.array([1, -1 if n["name"][0] == "l" else 1, 1.])
        k = (hi[2] - lo[2]) / 1.208; X = z["p"] * k * f; X += [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2 - (X[:, 1].min() + X[:, 1].max()) / 2, (lo[2] + hi[2]) / 2]
        n["parts"] = [part(X, z["n"] * f, z["uv"], "wheel")]; n["spinners"] = []; print(n["name"], "old", lo.round(2), hi.round(2), "new", X.min(0).round(2), X.max(0).round(2))
N[i_of["hip"]]["spinners"] = [];''')])
