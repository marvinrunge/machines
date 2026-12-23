"""The bomb's light is the electric ball's blue, not amber: rewrites emission.png and the lamps in fest.png after every lack step (from hand-overseer/licht.py)."""
import sys, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"; s = open(H + "hand-alle/werk/hand-overseer/licht.py", encoding="utf8").read(); s = s[:s.index("def puls(p)")].replace("hand-overseer/", "hand-boss/"); exec(s)


def blau(p):
    """white in the middle of the cup, blue towards its rim"""
    r = np.sqrt(((p[:, 0] + .08) ** 2 + (p[:, 2] - .12) ** 2)); m = np.where(np.abs(p[:, 1]) > 1.5, 1 - ss(.10, .62, r), .3); b, w = np.array((.10, .45, 1.)), np.array((.85, .96, 1.)); return b + (w - b) * m[:, None]


go("bombe", "administrator-2-boss-bomb-hand", blau, (.03, .10, .28))
