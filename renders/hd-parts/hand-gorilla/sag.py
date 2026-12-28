import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-gorilla"); src = open("C:/Projekte/machines/renders/hd-parts/hand-gorilla/rumpf/modell.py").read().split("\ndef body")[0]; exec(src)
y = np.linspace(0, 3.99, 80); lo, hi = S.th(y, low_z(y) + .24), S.th(y, inter(y, HOOD), back=True); P = patch(lambda q: np.interp(q, y, lo), lambda q: np.interp(q, y, hi), lambda U, W: U * edge(W))
def test(us, vs):
    us, vs = np.array(us), np.array(vs); C = P(*np.meshgrid(us, vs))[0]; q = np.array([.25, .5, .75]); out = []
    for i in range(len(vs) - 1):
        for j in range(len(us) - 1):
            if us[j] < 0: continue
            a, b = np.meshgrid(q, q); p, n = P(us[j] + a * (us[j + 1] - us[j]), vs[i] + b * (vs[i + 1] - vs[i])); a, b = a[..., None], b[..., None]; c = C[i, j] * (1 - a) * (1 - b) + C[i, j + 1] * a * (1 - b) + C[i + 1, j + 1] * a * b + C[i + 1, j] * (1 - a) * b
            d = ((p - c) * n).sum(-1); out.append((round(float(np.abs(d).max()), 3), round(float(us[j]), 2), round(float(vs[i]), 3)))
    print("RESULT sag tris", 2 * (len(us) - 1) * (len(vs) - 1), sorted(out)[::-1][:9])
V0 = [0, .045, .085, .12, .155, .19, .225, .265, .305, .35, .41, .48, .55, .62, .69, .76, .82, .88, .94, 1]
test([-1, -.84, -.6, -.38, -.18, 0, .18, .38, .6, .84, 1], [0, .045, .085, .12, .155, .19, .225, .265, .305, .35, .41, .48, .55, .605, .64, .675, .715, .76, .82, .88, .94, 1])
for z in (.9, 1.16, 1.4): print("RESULT nose", z, S.at(0, S.th(0, z)))
