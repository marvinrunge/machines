f="C:/Projekte/machines/renders/hd-parts/rad/turm_bau.py"; t=open(f,encoding="utf8").read()
def one(a,b):
    global t; assert t.count(a)==1,(t.count(a),a[:60]); t=t.replace(a,b)
one('''        save(m, ID); flat(ID)
''','''        if "LAUNCHER6" in i: mirror([n for n in m["rig"]["nodes"] if n["name"] == "mult6.cdf"][1])      # its axle inwards too
        save(m, ID); flat(ID)
''')
one('''if "umbau" not in sys.argv:
''','''def mirror(n):
    """the left twin: mirrored across y, wound the other way round again"""
    for p in n["parts"]:
        for k, w in (("positions", 3), ("normals", 3), ("uvs", 2)): v = np.array(p[k], float).reshape(-1, 3, w)[:, [0, 2, 1]]; v = v * [1, -1, 1] if w == 3 else v; p[k] = v.ravel().tolist()


def below(n, z):
    """cuts away what hangs under z: the heavy bolter's magazine came out under the shoulder block"""
    for p in n["parts"]:
        ix = np.array(p["indices"]); out = []
        for t in np.hstack([np.array(p[k], float).reshape(-1, w)[ix] for k, w in (("positions", 3), ("normals", 3), ("uvs", 2))]).reshape(-1, 3, 8):
            poly = []
            for i in range(3):
                a, b = t[i], t[(i + 1) % 3]
                if a[2] >= z: poly.append(a)
                if (a[2] - z) * (b[2] - z) < 0: poly.append(a + (b - a) * (z - a[2]) / (b[2] - a[2]))
            out += [[poly[0], poly[i], poly[i + 1]] for i in range(1, len(poly) - 1)]
        A = np.array(out).reshape(-1, 8); p.update(positions=A[:, :3].round(5).ravel().tolist(), normals=A[:, 3:6].round(4).ravel().tolist(), uvs=A[:, 6:].round(6).ravel().tolist(), indices=list(range(len(A))))


if "umbau" not in sys.argv:
''')
one('''        weapons.append({"node": k,''','''        if "HEAVY" in i: below(N[k], -.42)
        weapons.append({"node": k,''')
open(f,"w",encoding="utf8",newline="\n").write(t)
