"""Models for special pictures, in the places of levels 3 to 5 (s.sh paar | dreh | drehv):
 paar: 3 = the whole line from the Grunt 3 to Old Iron, 4 = Sarge with a Grunt 3 beside it, 5 = Old Iron with the Sarge beside it, all in true size;  dreh, drehv: upper bodies turned by 50 degrees, belts bare"""
import copy, json, math, os
H = "C:/Projekte/machines/renders/hd-parts/"; I = "AGGRESSOR_%d_GRUNT_LR_HEAVY_BOLTER1_X2"; L = lambda n, v="": json.load(open(H + "probe-hand/" + I % n + v + ".json", encoding="utf8")); V = "_VORSTUFE"


def join(ms, ys):
    a = copy.deepcopy(ms[0]); a["rig"]["nodes"] = []
    for m, y in zip(ms, ys):
        n = len(a["rig"]["nodes"])
        for q in copy.deepcopy(m["rig"]["nodes"]):
            if q["parent"] < 0: q["transform"][10] += y
            else: q["parent"] += n
            a["rig"]["nodes"].append(q)
    return a


def save(kind, lv, m): d = H + f"probe-hand/bild-hand-sarge-{kind}/"; os.makedirs(d, exist_ok=True); json.dump(m, open(d + I % lv + ".json", "w"))


def turned(m, w):
    b = next(n for n in m["rig"]["nodes"] if n["name"] == "body"); c, s = math.cos(math.radians(w)), math.sin(math.radians(w)); b["transform"][:9] = [c, s, 0, -s, c, 0, 0, 0, 1]; return m


save("paar", 3, join([L(4), L(3), L(4, V), L(5, V), L(5)], [0, -14.2, -7.2, 8.0, 17.0])); save("paar", 4, join([L(4), L(3)], [0, -7.0])); save("paar", 5, join([L(5), L(4)], [0, -8.4]))
for k, v in (("dreh", ""), ("drehv", V)): save(k, 3, L(3)); save(k, 4, turned(L(4, v), 50)); save(k, 5, turned(L(5, v), -130))
save("paarv", 3, L(3)); save("paarv", 4, join([L(4, V), L(3)], [0, -7.0])); save("paarv", 5, join([L(5, V), L(4)], [0, -8.4]))
