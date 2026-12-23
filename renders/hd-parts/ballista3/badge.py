import numpy as np
def badges(a):
    """ellipses round the whitish badges inside the object (not the background)"""
    r = a[..., :3]; obj = r.min(2) < .9
    rows = np.zeros_like(obj); cols = np.zeros_like(obj)
    for y in range(obj.shape[0]):
        x = np.where(obj[y])[0]
        if len(x): rows[y, x[0] + 3:x[-1] - 3] = True
    for x in range(obj.shape[1]):
        y = np.where(obj[:, x])[0]
        if len(y): cols[y[0] + 3:y[-1] - 3, x] = True
    w = (r.min(2) > .6) & (r.max(2) - r.min(2) < .15) & rows & cols
    out = []
    if w.sum() < 50: return out
    y, x = np.where(w); # one cluster per view is enough here: take the biggest blob by a coarse grid
    g = {}
    for yy, xx in zip(y // 40, x // 40): g[(yy, xx)] = g.get((yy, xx), 0) + 1
    seed = max(g, key=g.get); keep = (abs(y // 40 - seed[0]) <= 3) & (abs(x // 40 - seed[1]) <= 4)
    y, x = y[keep], x[keep]; return [((x.min() + x.max()) / 2, (y.min() + y.max()) / 2, np.ptp(x) / 2 * 1.25 + 8, np.ptp(y) / 2 * 1.25 + 8)]
