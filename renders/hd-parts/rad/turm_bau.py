"""Puts the emplacements together, red: hand-built bodies (einbau.py), the machines' finished HD weapons on them, and the towers of Wired's
own (user 2026-12-15, tools/wired-models rearmed on main): the same feet with a Grunt's or Reaper's weapon in the "gun" node.   turm_bau.py [umbau]"""
import json, shutil, subprocess, sys, copy, numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; E = "MISSILE_EMPLACEMENT_"
load = lambda look, i: json.load(open(f"{C}{look}/models/red/{i}.json"))
def save(m, i): json.dump(m, open(f"{C}built/models/red/{i}.json", "w"), separators=(",", ":"))
xyz = lambda n: np.concatenate([np.array(p["positions"], float).reshape(-1, 3) for p in n["parts"]])
run = lambda *a: subprocess.run([sys.executable, *a], check=True, cwd=H)
flat = lambda i: run(R + "tools/tripo-hd/flat_parts.py", f"{C}built/models/red/{i}.json")
BODY = {"1_TURRET_T_FLAME_THROWER1": ("turret-1", ["hip=turm1/bau/hip:T:glow", "body=turm1/bau/body:T", "gun=turm1/bau/tank:T"]),
        "2_TURRET_LR_AUTO_CANNON_X2": ("turret-2", ["hip=turm2/bau/hip:T:glow", "body=turm2/bau/body:T:glow", "r_shoulder=turm2/bau/schulter:T", "l_shoulder=turm2/bau/schulter:T:flip"]),
        "3_TURRET_LR_PULSE_RIFLE_X2": ("turret-3", ["hip=turm3/bau/hip:T", "body=turm3/bau/body:T:glow", "r_shoulder=turm3/bau/schulter:T", "l_shoulder=turm3/bau/schulter:T:flip"]),
        "3_SENTRY_LR_MULTI_LAUNCHER5_X2": ("sentry-3", ["hip=wacht3/bau/hip:T", "body=wacht3/bau/body:T:glow"]),
        "4_SENTRY_LR_MULTI_LAUNCHER6_X2": ("sentry-4", ["hip=wacht4/bau/hip:T", "body=wacht4/bau/body:T:glow", "mult6.cdf=wacht4/bau/kasten:T"]),
        "4_LAUNCHER_LR_LARGE_MISSILE_X2": ("launcher-4", ["hip=raketen4/bau/hip:T:glow", "body=raketen4/bau/body:T", "?_gun=raketen4/bau/rakete:T"])}
CARRY = {"2_TURRET_LR_AUTO_CANNON_X2": ("AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2", "gun"), "3_TURRET_LR_PULSE_RIFLE_X2": ("ADMINISTRATOR_3_OVERSEER_LR_PULSE_RIFLE_X2", "r_gun,l_gun,recoil"),
         "3_SENTRY_LR_MULTI_LAUNCHER5_X2": ("ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2", "mult5.cdf")}


def nozzle(m):
    """the Grunt 2's pipe end and nozzle, cut off behind its ring and turned upright, into the collar"""
    g = next(n for n in load("built", "AGGRESSOR_2_GRUNT_L_FLAME_THROWER2")["rig"]["nodes"] if n["name"] == "l_gun")["parts"][0]; ix = np.array(g["indices"]); cut = 1.16; out = []
    for t in np.hstack([np.array(g[k], float).reshape(-1, w)[ix] for k, w in (("positions", 3), ("normals", 3), ("uvs", 2))]).reshape(-1, 3, 8):
        poly = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if a[0] >= cut: poly.append(a)
            if (a[0] - cut) * (b[0] - cut) < 0: poly.append(a + (b - a) * (cut - a[0]) / (b[0] - a[0]))
        out += [[poly[0], poly[i], poly[i + 1]] for i in range(1, len(poly) - 1)]
    A = np.array(out).reshape(-1, 8); q = copy.deepcopy(g); s = np.sqrt(.5); M = np.array([[1, 0, 0], [0, s, s], [0, -s, s]]); x = A[:, 0]
    mid = np.stack([x * 0 + cut, np.interp(x, [1.2, 1.5, 2.1], [.035, .11, 0.]), np.interp(x, [1.2, 1.5, 2.1], [-.05, -.075, -.08])], 1)
    q["positions"] = ((A[:, :3] - mid) @ M * 1.04 + [.86, 0, -.03]).round(5).ravel().tolist(); q["normals"] = (A[:, 3:6] @ M).round(4).ravel().tolist(); q["uvs"] = A[:, 6:].round(6).ravel().tolist(); q["indices"] = list(range(len(A)))
    next(n for n in m["rig"]["nodes"] if n["name"] == "gun")["parts"].append(q)


def mirror(n):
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
    for i, (tex, spec) in BODY.items():
        ID = E + i; shutil.copyfile(f"{C}remake/models/red/{ID}.json", f"{C}built/models/red/{ID}.json"); run("rad/einbau.py", ID, *[a.replace(":T", ":emplacement-" + tex) for a in spec])
        if i in CARRY: run(R + "tools/tripo-hd/carry_piece.py", C[:-1], CARRY[i][0], ID, CARRY[i][1])
        m = load("built", ID)
        if "FLAME" in i: nozzle(m)
        for n in m["rig"]["nodes"]:
            if n["name"].startswith("me") and n["name"].endswith(".cdf"): n["parts"] = []      # the original's painted shadow
        if "LAUNCHER6" in i: mirror([n for n in m["rig"]["nodes"] if n["name"] == "mult6.cdf"][1])      # its axle inwards too
        save(m, ID); flat(ID)
# ---- Wired's own: size and place reckoned on the originals as rearmed does, so the weapons stand where the user put them
G2, G1 = "2_TURRET_LR_AUTO_CANNON_X2", "1_TURRET_T_FLAME_THROWER1"
UMBAU = {"2_TURRET_LR_BOLTER_X2": (G2, [("r_gun", "AGGRESSOR_1_GRUNT_R_BOLTER", "r_gun", 1.1, .5, 1 / 8), ("l_gun", "AGGRESSOR_2_GRUNT_L_BOLTER", "l_gun", 1.1, .5, 1 / 8)]),
         "2_TURRET_LR_HEAVY_BOLTER1_X2": (G2, [(s + "_gun", "AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2", s + "_gun", 1., .5, -1 / 6) for s in "rl"]),
         "2_TURRET_LR_PLASMA_RIFLE_X2": (G2, [(s + "_gun", "AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2", s + "_gun", .7, .5, 0) for s in "rl"]),
         "1_TURRET_T_ELECTRIC_CHARGE": (G1, [("gun", "AGGRESSOR_1_GRUNT_R_ELECTRIC_CHARGE", "r_gun", .8, 0, 0)])}


def taken(m, mount):
    """the mount and every node under it but the shoulders, each with its way into the mount's frame (points as rows)"""
    N = m["rig"]["nodes"]; o = []
    def walk(i, r, t):
        o.append((N[i], r, t))
        for j, n in enumerate(N):
            if n["parent"] == i and not n["name"].endswith("_shoulder"): T = np.array(n["transform"], float); walk(j, T[:9].reshape(3, 3) @ r, T[9:] @ r + t)
    walk(next(i for i, n in enumerate(N) if n["name"] == mount), np.eye(3), np.zeros(3)); return o


for i, (base, slots) in UMBAU.items():
    m = load("built", E + base); ON = load("remake", E + base)["rig"]["nodes"]; N = m["rig"]["nodes"]; m["id"] = E + i; used = set(); weapons = []
    for want, donor, mount, size, inset, lift in slots:
        k = next(j for j, n in enumerate(ON) if n["name"] == "gun" and j not in used and (want == "gun" or ON[n["parent"]]["name"] == want)); used.add(k); old = xyz(ON[k]); lo, hi = old.min(0), old.max(0)
        d = np.concatenate([xyz(n) @ r + t for n, r, t in taken(load("remake", donor), mount) if n["parts"]]); a, b = d.min(0), d.max(0); f = (hi - lo)[1:].max() / (b - a)[1:].max() * size
        shift = (lo + hi) / 2 - f * (a + b) / 2; shift[0] = lo[0] - f * a[0] - inset * f * (b - a)[0]; shift[2] += lift * f * (b - a)[2]; N[k].update(parts=[], sprites=[], spinners=[])
        for n, r, t in taken(load("built", donor), mount):
            put = lambda v: ((np.array(v, float).reshape(-1, 3) @ r + t) * f + shift).round(5).ravel().tolist(); turn = lambda v: (np.array(v, float).reshape(-1, 3) @ r).round(4).ravel().tolist()
            N[k]["parts"] += [{**p, "positions": put(p["positions"]), "normals": turn(p["normals"])} for p in n["parts"]]; N[k]["sprites"] += [{**s, "centre": put(s["centre"])} for s in n.get("sprites", [])]
            N[k]["spinners"] += [{**s, "base": put(s["base"]), "axis": turn(s["axis"]), "corners": [(np.array(v) * f).tolist() for v in s["corners"]]} for s in n.get("spinners", [])]
        if "HEAVY" in i: below(N[k], -.42)
        weapons.append({"node": k, "mounting": {"r": "right", "l": "left", "g": "top"}[want[0]]}); g = xyz(N[k]); print(i, want, "scale", round(f, 2), g.min(0).round(2), g.max(0).round(2))
    m["rig"]["weapons"] = weapons; save(m, E + i); flat(E + i)
for i in [*BODY, *UMBAU]: P = [p for n in load("built", E + i)["rig"]["nodes"] for p in n["parts"]]; print(i, sum(len(p["indices"]) // 3 for p in P), "triangles, old textures left:", {p["texture"] for p in P if p.get("texture")} or "none")
