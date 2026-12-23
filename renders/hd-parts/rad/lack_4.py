"""One-off: the carriers and the ten machines known to lackiere.py / lackiere.sh; the wheel in its new texture (wheel-hd-lack; Ballista 3 and Behemoth 4 keep the painted one)"""
H = "C:/Projekte/machines/renders/hd-parts/rad/"
def ed(f, *ab):
    t = open(H + f, encoding="utf8", newline="").read()
    for a, b in ab: assert t.count(a) >= 1, (f, a[:60]); t = t.replace(a, b)
    open(H + f, "w", encoding="utf8", newline="").write(t)
O = "[(0, 0, 0)]"
W = {"carrier1": ("resource-carrier-1-hull", .75, "hull"), "carrier2": ("resource-carrier-2-hull", .95, "hull"), "carrier3": ("resource-carrier-3-hull", .85, "head hip"), "carrier4": ("resource-carrier-4-hull", 1.25, "hull"), "carrier5": ("resource-carrier-5-hull", 1.6, "hull"),
     "apc2": ("apc-2-hull", 1.6, "hull"), "apc4": ("apc-4-hull", 1.7, "hull"), "apc5": ("apc-5-hull", 1.4, "hull"), "arme": ("technician-arm", .35, "arm"), "kasten": ("hover-housing", .45, "hv"), "brainbox5": ("technician-5-brain-box", .42, "body"),
     "labtech2": ("technician-2-lab-tech", .35, "head"), "techboy3": ("technician-3-tech-boy", .5, "body"), "geo2": ("geo-locator-2-hull", .6, "head"), "geo3": ("geo-locator-3-hull", .9, "body"), "spy3": ("spy-locator-3-hull", .45, "head"), "spy5": ("spy-locator-5-hull", .42, "head")}
rows = "".join(f',\n       "{k}": ("{t}", {u}, {{}}, [{", ".join(chr(34) + g + chr(34) + ", " + O if 0 else f"({chr(34)}{g}{chr(34)}, {O})" for g in gs.split())}])' for k, (t, u, gs) in W.items()) + ',\n       "radlack": ("wheel-hd-lack", .35, {}, [])'
ed("lackiere.py", ('[("hip", [(0, 0, 0)]), ("body", [(0, 0, 4.54)])])}', '[("hip", [(0, 0, 0)]), ("body", [(0, 0, 4.54)])])' + rows + "}"), ("; B.preview(", "\n    if show: B.preview("))
ed("lackiere.sh", ('[raketen4]=".21 1.3")', '[raketen4]=".21 1.3" ' + " ".join(f'[{k}]="{round(.17 * u, 3)} {round(1.05 * u, 2)}"' for k, (_, u, _) in W.items()) + ")"))
for f in ("zehn.sh", "bauen.sh"): ed(f, ("wheels=rad/rad:wheel-hd", "wheels=rad/rad:wheel-hd-lack"))
