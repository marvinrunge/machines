# --- engines (the left one mirrored) with their fans and ribbed collars, everything round the old pivots
Z = np.load(R + "renders/hd-parts/boss/rotor.npz"); rp, ru = Z["p"], Z["uv"].copy(); ru[:, 1] = 1 - ru[:, 1]


def unit(n): return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)


def light_rotor():
    """the Boss 1's fan with plain two-sided blades and a plainer hub: about 200 triangles instead of 632"""
    V, U = [], []; b, bu = rp[:102], ru[:102]; rows = []
    for r in (.30, .66, .965):
        q = np.where(np.abs(b[:, 0] - r) < 2e-3)[0]; lo, hi = q[b[q, 1].argmin()], q[b[q, 1].argmax()]; rows.append(((b[lo], bu[lo]), (b[hi], bu[hi])))
    for k in range(12):
        c, s = math.cos(k * math.pi / 6), math.sin(k * math.pi / 6); Q = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])
        for A, B in zip(rows, rows[1:]):
            for t in ((A[0], A[1], B[1]), (A[0], B[1], B[0])):
                for o in ((0, 1, 2), (0, 2, 1)): V.append([t[j][0] @ Q for j in o]); U.append([t[j][1] for j in o])
    V, U = np.array(V), np.array(U); K = np.repeat(unit(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]))[:, None], 3, 1)
    if WANT < 0: K = -K
    h, hu = rp[-672:], ru[-672:]; M_ = np.c_[h[:, 0], h[:, 1], np.ones(len(h))]; fit = np.linalg.lstsq(M_, hu, rcond=None)[0]; S = 14; an = np.arange(S) * 2 * math.pi / S
    ring = [(.33, -.09), (.345, .10), (.22, .13), (.12, .225)]; g = np.array([[(r * math.cos(a), r * math.sin(a), z) for a in an] for r, z in ring]); T_ = []
    for j in range(3):
        for k in range(S): e = (k + 1) % S; T_ += [(g[j, k], g[j, e], g[j + 1, e]), (g[j, k], g[j + 1, e], g[j + 1, k])]
    for k in range(S): T_.append((g[3, k], g[3, (k + 1) % S], np.array([0, 0, .24])))
    H = np.array(T_); n = unit(np.cross(H[:, 1] - H[:, 0], H[:, 2] - H[:, 0])); n *= np.sign(((H.mean(1) - [0, 0, .03]) * n).sum(1))[:, None]
    uv = np.concatenate([H[..., :2], np.ones(H.shape[:2] + (1,))], 2) @ fit; print("rotor", len(V) + len(H), "hub fit", np.abs(M_ @ fit - hu).max().round(3))
    return np.concatenate([V, H]).reshape(-1, 3), np.concatenate([K, np.repeat(n[:, None], 3, 1)]).reshape(-1, 3), np.concatenate([U, uv]).reshape(-1, 2)


F = light_rotor()


def collar(y0, y1, rad, ribs=3, S=10):
    """ribbed sleeve along y from y0 (in the body) to y1 (in the engine), its ribs on the painted rings of the sheet"""
    L = []; w = (y1 - y0) / ribs
    for k in range(ribs): L += [(y0 + w * k, rad, (k + .10) / 6), (y0 + w * (k + .5), rad, (k + .45) / 6), (y0 + w * (k + .75), rad * .82, (k + .75) / 6)]
    L.append((y1, rad, (ribs + .10) / 6)); an = np.arange(S + 1) * 2 * math.pi / S; V, U, K = [], [], []

    def q(y, r, v, t, sl): return (r * math.cos(an[t]), y, r * math.sin(an[t])), (.02 + .46 * abs((t * 2 / S) % 2 - 1), .5 + .5 * v), np.array([math.cos(an[t]), sl, math.sin(an[t])]) / math.hypot(1, sl)

    for (a, ra, va), (b, rb, vb) in zip(L, L[1:]):
        sl = -(rb - ra) / (b - a)
        for k in range(S):
            A, B, C_, D = q(a, ra, va, k, sl), q(a, ra, va, k + 1, sl), q(b, rb, vb, k + 1, sl), q(b, rb, vb, k, sl)
            for t in (A, B, C_, A, C_, D): V.append(t[0]); U.append(t[1]); K.append(t[2])
    return np.array(V), np.array(K), np.array(U)


Torso = T[0].reshape(-1, 3, 3)
samples = np.concatenate([Torso[:, 0] * (1 - u - v) + Torso[:, 1] * u + Torso[:, 2] * v for u in np.linspace(0, 1, 6) for v in np.linspace(0, 1, 6) if u + v < 1.01])
for node, fan, tex, name, s, rad in (("turbine", "turb", "engine", "gross", 1.4, .72), ("wing", "fan", "engine-small", "klein", .88, .46)):
    E = piece(name); r = N[i_of["r_" + node]]; f = N[i_of["r_" + fan]]; at = np.array(f["transform"][9:12]); Q = np.array(f["transform"][:9]).reshape(3, 3).T if node == "wing" else np.eye(3)
    P = E[0] * s @ Q.T + at - Q @ (np.array([0, -.13, 1.5]) * s); K = E[1] @ Q.T
    c = world(i_of["r_" + node])[:3, 3] - hip; near = samples[(np.hypot(samples[:, 0] - c[0], samples[:, 2] - c[2]) < rad) & (samples[:, 1] > 0)]
    skin = near[:, 1].max() if len(near) else 1.5; wall = P[np.hypot(P[:, 0], P[:, 2]) < rad * 1.3, 1].min(); y0 = max(skin - .9, .2) - c[1]
    print(node, "pivot", c.round(2), "skin y", skin.round(2), near[:, 1].min().round(2) if len(near) else None, "wall", (wall + c[1]).round(2))
    CO = collar(y0, wall + .25, rad)
    N[i_of["r_" + node]]["parts"] = [part(P, K, E[2], tex), part(*CO, "steel")]; N[i_of["l_" + node]]["parts"] = [part(P * FLIP, K * FLIP, E[2], tex), part(CO[0] * FLIP, CO[1] * FLIP, CO[2], "steel")]
    for side in "rl":
        i = i_of[f"{side}_{fan}"]; smp = next(c for c in m["rig"]["idle"] if c["node"] == i)["samples"]; a, b = (np.array(v[:9]).reshape(3, 3).T for v in smp[:2]); turn = np.sign((a.T @ b)[1, 0]); g = np.array([1, turn, 1.])
        N[i]["parts"] = [part(F[0] * .76 * s * g + [0, 0, -.1], F[1] * g, F[2], "rotor")]; print(side, fan, "turns", turn)
# --- the bomb's clamps: the original's bevelled shape in the steel sheet; the plasma ball and the jaws' glowing inside stay the original's
parts = []
for p in next(n for n in O if n["name"] == "recoil")["parts"]:
    if sum(p["emissive"][:3]) > 0: parts.append(p); continue
    P = np.array(p["positions"], float).reshape(-1, 3); K = np.array(p["normals"], float).reshape(-1, 3); T_ = P.reshape(-1, 3, 3); n = unit(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])) * WANT
    jaw = np.abs(T_[:, :, 1]).min(1) > 1.95; uv = np.zeros(T_.shape[:2] + (2,)); out = jaw & (n[:, 1] * T_[:, :, 1].mean(1) > .75)
    if jaw.any(): e = T_[jaw].reshape(-1, 3)[:, [0, 2]]; lo, hi = e.min(0), e.max(0)
    for t in range(len(T_)):
        if out[t]: uv[t] = (T_[t][:, [0, 2]] - lo) / (hi - lo) * .5
        else: uv[t] = np.array([.75, .25]) + np.clip(T_[t][:, np.argsort(np.abs(n[t]))[:2]] * .08, -.24, .24)
    parts.append(part(P, K, uv.reshape(-1, 2), "steel")); print("clamp", len(T_), "outer", out.sum())
N[i_of["recoil"]]["parts"] = parts
for k in ("recoil", "body", "head", "ab", "r_wing", "l_wing", "r_fan", "l_fan", "r_turbine", "l_turbine", "r_turb", "l_turb"): N[i_of[k]]["spinners"] = []
