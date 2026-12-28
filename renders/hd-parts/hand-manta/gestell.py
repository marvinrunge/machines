"""The Manta walker's own rig: skeleton and cycles. The names of the legs and the cycles are the Gorilla's (AGGRESSOR_5_NINJA, the game's only walker on two back-bent legs: hip, thigh, shin, toe);
its paths are not used, its feet drag along the ground at the ends of each step. The legs are solved from planted feet instead: a foot on the ground runs back at exactly VMAX, flat.
Axes: x forward, y right, z up; matrices map columns. VMAX: the top speed at which nothing slides (RigView plays the walk at speed / top speed)."""
import numpy as np
LIFT = {"werfer": .62, "turm": (.40, 0, .27)}      # where a mount's weapon nods
VMAX = 6.0; A = 2.1; S = .56; D = 2 * A / (S * VMAX); N = 40      # top speed, half the step, the share a foot stands, seconds a cycle, samples
HIP = np.array([0, 0, 5.6]); LEGY = 1.75; HK = np.array([-1.28, 0, -2.32]); KA = np.array([1.28, 0, -2.53]); SOLE = .75; TIP = 1.50      # hip axle, leg out, hip to knee, knee to ankle, ankle over ground, ankle to the toes' tips
HEAD = (0, 0, .84); EYES = (2.42, 0, .66); MOUNTS = {"l_gun": (1.95, -1.78, .70), "r_gun": (1.95, 1.78, .70), "auto1": (-.62, -3.12, 1.36), "auto2": (-.62, 3.12, 1.36), "auto3": (-.55, 0, 1.96)}      # the waist over the axle; the rest in the head's axes
Rx = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Rz = lambda a: np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
Ry = lambda a: np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]])      # a > 0 swings what hangs down forwards, and lifts the toes
row = lambda R, t: [round(float(v), 6) for v in np.r_[R[:, 0], R[:, 1], R[:, 2], t]]
ang = lambda v: np.arctan2(v[0], -v[2]); L1, L2 = np.linalg.norm(HK), np.linalg.norm(KA); SIDES = (("r", 1), ("l", -1)); LIMBS = ["hip"] + [a + b for a in ("r_", "l_") for b in ("thigh", "shin", "toe")]


def leg(hR, hT, sy, ankle, F):
    """thigh, shin and foot in their parents' axes for the ankle at that point of the ground's axes, the foot turned as F"""
    p = hR.T @ (ankle - hT) - np.array([0, sy * LEGY, 0]); h = np.hypot(p[1], p[2]); phi = np.arctan2(p[1], -p[2]); d = np.hypot(p[0], h); q = np.array([p[0], 0, -h]); a = ang(q) - np.arccos(np.clip((L1 ** 2 + d ** 2 - L2 ** 2) / (2 * L1 * d), -1, 1))
    k = L1 * np.array([np.sin(a), 0, -np.cos(a)]); t1 = a - ang(HK); t2 = ang(q - k) - ang(KA); T = Rx(phi) @ Ry(t1); K = Ry(t2 - t1); return (T, np.array([0, sy * LEGY, 0])), (K, HK), ((hR @ T @ K).T @ F, KA), d / (L1 + L2), np.degrees(t2 - t1)


def step(u, a, lift=.62, toe=24):
    """a foot's place along its line (a .. -a on the ground, then back through the air, leaving and meeting the ground at its speed), height and pitch at phase u"""
    if u < S: return a * (1 - 2 * u / S), 0., 0.
    v = (u - S) / (1 - S); k = (1 - S) / S; x = 3 * v * v - 2 * v ** 3 - k * (v - 3 * v * v + 2 * v ** 3); bump = lambda q: np.sin(np.pi * np.clip(q, 0, 1)) ** 1.5; pitch = np.radians(-toe * bump(v / .62) + 11 * bump((v - .55) / .45)) * min(1, a / 1.5)
    return -a + 2 * a * x, max(lift * min(1, a) * np.sin(np.pi * v), TIP * abs(np.sin(pitch)) + SOLE * (np.cos(pitch) - 1)), pitch


def pose(hR, hT, feet):
    """feet: side -> (x, y, lift, pitch, yaw)"""
    o = {"hip": (hR, hT)}; info = []
    for n, sy in SIDES: x, y, z, p, w = feet[n]; o[n + "_thigh"], o[n + "_shin"], o[n + "_toe"], r, b = leg(hR, hT, sy, np.array([x, y, SOLE + z]), Rz(w) @ Ry(p)); info.append((r, b))
    return o, info


def hip(ph):
    """the machine's weight rolls over the standing foot: the right one stands from phase 0, its middle is S / 2"""
    w = 2 * np.pi * (ph - S / 2); return Rz(-.045 * np.cos(2 * np.pi * ph)) @ Rx(.022 * np.cos(w)) @ Ry(-.014 * np.cos(2 * w + .6)), HIP + np.array([.05, .17 * np.cos(w), -.27 + .085 * np.cos(2 * w)])


def walk(ph):
    f = {}
    for n, sy in SIDES: x, z, p = step((ph + (sy < 0) * .5) % 1, A); f[n] = (x, sy * (LEGY - .10), z, p, 0)
    return pose(*hip(ph), f)


def turn(ph, way, a=.24):
    """on the spot: the ground turns under the standing foot, the ankle's drum gives; way 1 turns left (towards -y)"""
    f = {}; w = 2 * np.pi * (ph - S / 2)
    for n, sy in SIDES: g, z, p = step((ph + (sy < 0) * .5) % 1, 1.); t = -way * a * g; c = Rz(t) @ np.array([0, sy * LEGY, 0]); f[n] = (c[0], c[1], z * .6, 0, t)
    return pose(Rx(.02 * np.cos(w)), HIP + np.array([0, .13 * np.cos(w), -.16 + .04 * np.cos(2 * w)]), f)


def start(u):
    """from standing into the walk's first moment: the right foot goes in front, the left stays and falls behind"""
    e = u * u * (3 - 2 * u); k = np.sin(np.pi * u); R1, T1 = hip(0); w = 2 * np.pi * S / 2; R0 = Rz(-.045 * e) @ Rx(.022 * np.cos(w) * e - .02 * k) @ Ry(-.014 * np.cos(-2 * w + .6) * e); y = LEGY - .10 * e
    return pose(R0, HIP * (1 - e) + T1 * e + np.array([0, -.14 * k, -.03 * k]), {"r": (A * e, y, .45 * k, 0, 0), "l": (step(.5, A)[0] * e, -y, 0, 0, 0)})


def rest(): return pose(np.eye(3), HIP, {n: (0, sy * LEGY, 0, 0, 0) for n, sy in SIDES})


def cycles(ix):
    """ix: node name -> number"""
    out, worst = {}, {}
    for name, dur, n, f in (("rest", .96, 2, lambda u: rest()), ("walk", D, N + 1, lambda u: walk(u % 1)), ("turnLeft", 1.7, N + 1, lambda u: turn(u % 1, 1)), ("turnRight", 1.7, N + 1, lambda u: turn(u % 1, -1)), ("startWalking", .75, 20, start), ("stopWalking", .75, 20, lambda u: start(1 - u))):
        P, I = zip(*(f(i / (n - 1)) for i in range(n))); I = np.array(I); worst[name] = (I[..., 0].max().round(3), I[..., 1].min().round(), I[..., 1].max().round()); out[name] = {"duration": round(dur, 4), "tracks": [{"node": ix[q], "samples": [row(*p[q]) for p in P]} for q in LIMBS]}
    return out, worst


def world(o, n):
    R, T = o["hip"]
    for q in ("thigh", "shin", "toe"): r, t = o[f"{n}_{q}"]; T = R @ t + T; R = R @ r
    return R, T


if __name__ == "__main__":
    print("walk", round(D, 2), "s; reach of the leg's length, least and most knee turn:", cycles({q: i for i, q in enumerate(LIMBS)})[1])
    for i in range(0, N, 4): print(i, [(world(walk(i / N)[0], n)[1].round(2).tolist(), round(np.degrees(np.arcsin(world(walk(i / N)[0], n)[0][2, 0])))) for n in "rl"])
    for n in "rl": print("start's end", n, world(start(1.)[0], n)[1].round(2), "walk's begin", world(walk(0)[0], n)[1].round(2))
    v = [(world(walk((i + 1) / N)[0], "r")[1][0] - world(walk(i / N)[0], "r")[1][0]) / (D / N) for i in range(int(S * N) - 1)]; print("ground speed", round(min(v), 3), round(max(v), 3))
    # between two samples the game blends the parts' transforms: how far does a standing foot leave its place then
    e = []
    for i in range(int(S * N) - 1):
        a, b, m = walk(i / N)[0], walk((i + 1) / N)[0], walk((i + .5) / N)[0]; h = {q: ((lambda M: M @ np.diag(1 / np.linalg.norm(M, axis=0)))((a[q][0] + b[q][0]) / 2), (a[q][1] + b[q][1]) / 2) for q in LIMBS}; e.append(np.abs(world(h, "r")[1] - world(m, "r")[1]).max())
    print("off its place between samples, at most", round(max(e), 4), "m")
