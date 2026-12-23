"""The Boss 2's engines out of the Boss 1's: big (scaled) and small (scaled, its axis leaning forwards), same texture. After every bau of duese."""
import numpy as np
D = "C:/Projekte/machines/renders/hd-parts/hand-boss/duese/bau/"; I = np.eye(3); K = np.array([(.422618, 0, -.906308), (0, 1, 0), (.906308, 0, .422618)])      # rows: where the axes go, as in the fan's node
for name, s, A, to in (("gross", 1.41, I, (-.0359, -.0595, 2.095)), ("klein", .92, K, (1.4198, -.0419, .6686))):      # to: the fan's node, its rotor sits there
    d = np.array(to) - (np.array((0, -.132, 1.4315)) * s) @ A
    for g in ("duese", "arm"):
        z = np.load(D + g + ".npz"); p = (z["p"] * s) @ A + d; np.savez(D + g + "-" + name + ".npz", p=p, n=z["n"] @ A, uv=z["uv"]); print(name, g, d.round(3), p.min(0).round(2), p.max(0).round(2))
