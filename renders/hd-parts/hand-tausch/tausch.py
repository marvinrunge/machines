"""Exchanges the old generated pieces other HD machines still borrow for the hand-built ones: classic/built/models/red -> probe-hand/<ID>.json. Plain Python.
Every new piece is taken from its own family's trial machine (so pivot, light and winding are theirs) and put where the old one stood: the maps are those from old
donor to old borrower, read off by passt.py (exact, residual 0). Pictures: bild.py"""
import subprocess, sys
from geo import *
T = "MISSILE_EMPLACEMENT_"; out = {}; OLD = {"administrator-1-boss-engine", "administrator-1-boss-rotor", "aggressor-4-knight-hv", "administrator-5-commander-hv-flaps", "aggressor-3-grunt-skirts", "grunt-2-elektro",
    "aggressor-2-grunt-flame-thrower", "aggressor-3-assassin-gatling", "aggressor-3-assassin-plasma", "grunt-1-bolter", "aggressor-3-grunt-r_gun", "administrator-2-overseer-pulse", "administrator-4-commander-launcher"}
nodes = lambda m, name: [n for n in m["rig"]["nodes"] if n["name"] == name]; tri = lambda l: sum(len(p["indices"]) // 3 for p in l)


def swap(n, new, old, tag=""):
    """the node's parts with the old texture out, the new ones in"""
    gone = [p for p in n["parts"] if old and old in (p.get("maps") or {}).get("albedo", "")]; assert gone or not old, (n["name"], old)
    n["parts"] = [p for p in n["parts"] if not any(p is g for g in gone)] + new; f = lambda l: " ".join(str(v.round(2).tolist()) for v in box(l)) if l else "-"; print(f"  {n['name']:10}{tag} {tri(gone):5} -> {tri(new):4}  old {f(gone)}  new {f(new)}")


def begin(ID): print(ID); out[ID] = load(B + ID + ".json"); return out[ID]


ROT = [[0, 0, -1], [0, 1, 0], [1, 0, 0]]; UP = [[0, .6, 0], [0, 0, .6], [.6, 0, 0]]; WASP = "ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING"; ENG, FAN = "administrator-1-boss-engine", "administrator-1-boss-rotor"
def engine(m, wing, fan, side, M=ROT):
    """housing without the arm; moved by some hundredths so that its bore runs round the fan's pivot, which stays"""
    s = 1 if side == "r" else -1; h = max(donor(WASP, side + "_wing"), key=lambda p: len(p["indices"])); w, f = nodes(m, wing)[0], nodes(m, fan)[0]; t = np.array(f["transform"][9:]) - np.array([0, -.132 * s, 1.432]) @ np.array(M); k = abs(np.linalg.det(np.array(M))) ** (1 / 3)
    swap(w, move([h], M, t), ENG, " shift " + str(t.round(3).tolist())); swap(f, move(donor(WASP, side + "_fan"), k), FAN)


m = begin("APC_4"); engine(m, "r_wing", "r_fan", "r"); engine(m, "l_wing", "l_fan", "l")
m = begin("APC_5"); engine(m, "l_turbine", "l_turb", "r"); engine(m, "l_wing", "l_fan", "l"); engine(m, "r_wing", "r_fan", "r", UP)
m = begin("GEO_LOCATOR_3"); [swap(nodes(m, s + "_fan")[0], move(donor(WASP, s + "_fan"), .568 / .729), FAN) for s in "rl"]
# the Knights' hover nozzle, stretched as the present one on the carrier is; its flaps hang at the new rim, the Knight 4's places taken along
m = begin("RESOURCE_CARRIER_4"); K4 = "AGGRESSOR_4_KNIGHT_LR_PLASMA_CANNON2_X2"; S = np.array([1.9988, 2.0083, 1.5838])
for s, q in (("r", 1), ("l", -1)):
    t = np.array([-.002, .348 * q, .0782]); swap(nodes(m, s + "_hv")[0], move(donor(K4, s + "_hv"), np.diag(S), t), "aggressor-4-knight-hv"); F = nodes(m, f"flap_{s}_hv"); G = [n for n in D[K4]["rig"]["nodes"] if n["name"] == f"flap_{s}_hv"]; assert len(F) == len(G) == 10
    for f, g in zip(F, G):
        assert np.allclose(f["transform"][:9], g["transform"][:9], atol=.01), (f["transform"], g["transform"]); f["transform"] = g["transform"][:9] + (np.array(g["transform"][9:]) * S + t).round(5).tolist()
        f["parts"] = move(g["parts"], np.diag([S[1] if abs(g["transform"][0]) < .5 else S[0], S[0], S[2]]))
# the eight flaps that stand fixed round the hull's exhausts: the same new flap, as large and as leaning as the present ones (flapfit.py)
import flapfit
hip = nodes(m, "hip")[0]; old = [p for p in hip["parts"] if "hv-flaps" in (p.get("maps") or {}).get("albedo", "")]; f = nodes(m, "flap_r_hv")[2]["parts"]; (a, b), (c, d) = box(f), (flapfit.a.min(0), flapfit.a.max(0)); G = move(f, np.diag([(d - c)[0] / (b - a)[0], 1, (d - c)[2] / (b - a)[2]])); new = []
for p in old: r, W, t = flapfit.solve(flapfit.a, arr(p, "positions", 3)); assert r < .01, r; new += move(G, W, t)
swap(hip, new, "hv-flaps")
m = begin("TECHNICIAN_3_TECH_BOY"); [swap(nodes(m, s + "_trs")[0], move(donor("AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2", s + "_trs"), .5572 if s == "r" else .56), "aggressor-3-grunt-skirts") for s in "rl"]
m = begin("GEO_LOCATOR_2"); [swap(nodes(m, s + "_trs")[0], move(donor("AGGRESSOR_2_GRUNT_L_BOLTER", s + "_trs"), 2.), "skirts-co256") for s in "rl"]

# ---- emplacements
m = begin(T + "2_TURRET_LR_AUTO_CANNON_X2"); A3 = "AGGRESSOR_3_ASSASSIN_LR_"
for n, s in zip(nodes(m, "gun"), "rl"): swap(n, donor(A3 + "AUTO_CANNON_X2", "gun"), "assassin-gatling"); swap(nodes(m, s + "_gun")[0], donor(A3 + "AUTO_CANNON_X2", s + "_gun"), "")      # what stands still: in the parent
m = begin(T + "2_TURRET_LR_PLASMA_RIFLE_X2"); [swap(n, move(donor(A3 + "PLASMA_RIFLE_X2", "recoil"), .9188, (.3853, 0, 0)), "assassin-plasma") for n in nodes(m, "gun")]
m = begin(T + "2_TURRET_LR_BOLTER_X2"); [swap(n, move(donor("AGGRESSOR_1_GRUNT_R_BOLTER", "bltr.cdf"), 1.0607, (.6583, -.0011, .0323)), "grunt-1-bolter") for n in nodes(m, "gun")]
m = begin(T + "2_TURRET_LR_HEAVY_BOLTER1_X2"); G3 = "AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2"; t = np.array([.2902, .0267, .104])
for n in nodes(m, "gun"): swap(n, [clip(p, 2, -.42, 1) for p in move(donor(G3, "r_gun"), .7642, t - .7642 * np.array([-.097, .041, .08]))] + move(donor(G3, "recoil"), .7642, t), "grunt-r_gun")
m = begin(T + "3_TURRET_LR_PULSE_RIFLE_X2"); O3 = "ADMINISTRATOR_3_OVERSEER_LR_PULSE_RIFLE_X2"
for s, n in zip("rl", nodes(m, "recoil")): swap(nodes(m, s + "_gun")[0], donor(O3, s + "_gun"), "overseer-pulse"); swap(n, donor(O3, "recoil"), "overseer-pulse")
m = begin(T + "3_SENTRY_LR_MULTI_LAUNCHER5_X2"); [swap(n, donor("ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2", "mult5.cdf"), "commander-launcher") for n in nodes(m, "mult5.cdf")]
m = begin(T + "1_TURRET_T_ELECTRIC_CHARGE"); swap(nodes(m, "gun")[0], move(donor("AGGRESSOR_1_GRUNT_R_ELECTRIC_CHARGE", "r_gun"), 1.424, (-.1813, .0147, .2662)), "grunt-2-elektro")
# the flame tower keeps its own tank: only funnel, ring and pilot pipe of the new thrower, the barrel cut off inside the tower's collar; the scale the old nozzle had
m = begin(T + "1_TURRET_T_FLAME_THROWER1"); g = donor("AGGRESSOR_2_GRUNT_L_FLAME_THROWER2", "l_gun")[0]; w, P = pieces(g); X0 = 1.20; keep = np.zeros(len(P), bool); cut = keep.copy()
for i in np.unique(w):
    q = P[w == i].reshape(-1, 3); a, b = q.min(0), q.max(0)
    if a[0] > 1.0 and (b[2] < -.2 or a[0] > 1.19): keep |= w == i      # funnel and pilot whole
    elif b[0] > 1.25: keep |= w == i; cut |= w == i                    # the barrel's black core
g["indices"] = np.array(g["indices"]).reshape(-1, 3)[keep].ravel().tolist(); g = clip(g, 0, X0, 1, only=cut[keep]); swap(nodes(m, "gun")[0], move([g], 1.04, (.86 - 1.04 * X0, 0, -.03 - 1.04 * .015)), "grunt-flame-thrower")

for ID, m in out.items():
    json.dump(m, open(Z + ID + ".json", "w", encoding="utf8"), separators=(",", ":")); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", Z + ID + ".json"], capture_output=True, text=True); P = [p for n in m["rig"]["nodes"] for p in n["parts"]]
    c = tri(P); left = {p["maps"]["albedo"].split("/")[-2] for p in P if p.get("maps") and "lack" not in p["maps"]}; print(ID, "flat", r.returncode, "triangles", c, "TOO MANY" if c > 8000 else "", "| painted still:", *sorted(left), "| OLD PIECES LEFT" if left & OLD else "")
