"""The ground of the team mode Arena: two lanes round a middle ground, the same for both teams.

    <python with numpy> tools/planet-maker/arena.py [--plan picture.png]

Blender's own python will do ("C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"): numpy is all
it needs. Writes data/planets/arena/: the surface (.psf), the obstacles for the path search (.csp), the sky and light (.env),
the heights on a 2 m grid (heights.bin), which ground lies where on a 4 m grid (materials.png), the lake's level (water.txt)
and whose sky and pictures it takes (sky.txt); data/maps/arena.scn (rocks, wrecks, palms) and data/maps/arena.arena.json (the
places of the mode, sim/Machines.Sim/Survival/ArenaMap.cs). --plan draws the plan.

Everything open is a union of circles and capsules (OPEN, below); how far a point lies outside it decides at once where the
cliffs rise and which cells are closed, so what blocks is what one sees. Only the western half is made; the eastern is
its mirror image, cell by cell. North (small y) lies a canyon, south the shore of a lake: the lanes are equally long and
broad, and told apart by what stands beside them.

Coordinates: metres, x east, y south, as in the scenario files.
"""
import argparse
import json
import math
import struct
import zlib
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
NAME = "arena"
OUT = REPO / "data" / "planets" / NAME
MAPS = REPO / "data" / "maps"
SEED = 41

TILE = 80.0
TILES_X, TILES_Y = 16, 12
WIDTH, DEPTH = TILES_X * TILE, TILES_Y * TILE       # 1280 x 960 m
SPACING = 2.0                                       # metres between heights
CELL = 4.0                                          # the nav grid's cell, and the material map's
MID_X, MID_Y = WIDTH / 2, 440.0                     # the mirror line, and the line between the two lanes
STEEP_DEGREES = 32.0                                # no open ground may be steeper
WATER = -2.0                                        # the lake's level
WALL_AT = 3.6                                       # the walls rise this far outside the open ground: a nav cell is closed
                                                    # by its middle, and its corners lie up to 2.8 m from that

GRASS, GRAVEL, SAND, ROCK = 0, 1, 2, 3

# ---- the places (the western half; the eastern is its mirror image) --------------------------------------------------
CORE = (160.0, 440.0)
CORE_TOWERS = [(196.0, 386.0), (196.0, 494.0)]
SHOP_RADIUS = 55
# The canyon lane's way, from before the core to the mirror line; the shore lane's is the same, folded over MID_Y.
WAY = [(214, 408), (262, 338), (335, 266), (430, 221), (530, 204), (640, 201)]
LANE_HALF = 27.0                                    # half a lane's breadth
GATE = (246.0, 296.0)                               # its door towards the enemy
TOWERS_AT = (130.0, 255.0)                          # metres along the way from the middle: the outer and the inner tower
TOWER_BESIDE = 14.0                                 # metres from the way, on the side of the cliff or the lake
POINT = (640.0, 318.0)
POINT_RADIUS = 16
LAIR = (640.0, 440.0)
LAIR_OPEN = 53.0
YARD = (430.0, 440.0)

# The open ground: (points, half breadth, height at each point); a single point is a circle. Folded over MID_Y.
OPEN = [
    ([CORE], 80, [9]),
    ([(200, 440)], 54, [9]),
    (WAY, LANE_HALF, [8, 5, 2, 0.5, 0, 0]),
    ([GATE], 35, [6]),
    ([(338, 268), (366, 330), (396, 390), YARD], 19, [2, 3.5, 5, 5]),         # back passage: lane to yard
    ([YARD], 54, [5]),
    ([(562, 206), (558, 262), (596, 312), POINT], 19, [0, 2.5, 6, 6]),        # front passage: lane to point
    ([POINT], 41, [6]),
    ([(606, 326), (536, 352), (470, 408), YARD], 18, [6, 5.5, 5, 5]),         # point to yard
    ([YARD, (530, 446), LAIR], 19, [5, 4, 2]),                                # yard to lair
    ([POINT, (640, 380), LAIR], 16, [6, 4, 2]),                               # point to lair
    ([LAIR], LAIR_OPEN, [2]),
]

# Rocks standing in the lake, to look at: x, y, across, deep, height over the water, turn.
STACKS = [(470, 768, 27, 20, 17, 20), (493, 779, 15, 17, 9, 100), (600, 752, 14, 10, 6, 60), (560, 822, 32, 25, 25, 75),
          (583, 830, 17, 14, 12, 10), (415, 800, 20, 24, 13, 140)]
STACKS_SUNK = 7


# ---- helpers ---------------------------------------------------------------------------------------------------------
def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, sigma):
    """Gaussian blur, one axis after the other (sigma in cells)."""
    reach = max(1, int(3 * sigma))
    kernel = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma) ** 2)
    kernel /= kernel.sum()
    for axis in (0, 1):
        padded = np.pad(a, [(reach, reach) if k == axis else (0, 0) for k in (0, 1)], mode="edge")
        a = sum(w * np.take(padded, np.arange(a.shape[axis]) + i, axis=axis) for i, w in enumerate(kernel))
    return a


def noise(rng, metres, x, y):
    """Smooth noise in about -1..1 with features about that many metres wide, read at the points."""
    grid = rng.uniform(-1, 1, (int(DEPTH / metres) + 6, int(WIDTH / metres) + 6))
    gx, gy = x / metres + 1.5, y / metres + 1.5
    ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)

    def weights(f):     # a cubic B-spline: smooth to the second derivative, so no crease follows the grid
        return ((1 - f) ** 3 / 6, (3 * f ** 3 - 6 * f ** 2 + 4) / 6, (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) / 6, f ** 3 / 6)
    wx, wy = weights(gx - ix), weights(gy - iy)
    total = np.zeros(x.shape)
    for j in range(4):
        for i in range(4):
            total += wx[i] * wy[j] * grid[np.clip(iy + j - 1, 0, grid.shape[0] - 1), np.clip(ix + i - 1, 0, grid.shape[1] - 1)]
    return total * 1.8


def fbm(rng, metres, x, y, octaves=4):
    total, amp, norm = np.zeros(x.shape), 1.0, 0.0
    for _ in range(octaves):
        total += amp * noise(rng, metres, x, y)
        norm += amp
        amp *= 0.5
        metres = max(metres / 2, SPACING)
    return total / norm


def ridged(rng, metres, x, y):
    return 1 - np.abs(fbm(rng, metres, x, y, 4)) * 1.6


def polyline(x, y, points):
    """Distance to a polyline, and the position along it (whole numbers at its corners)."""
    if len(points) == 1:
        return np.hypot(x - points[0][0], y - points[0][1]), np.zeros(np.shape(x))
    best, along = np.full(np.shape(x), np.inf), np.zeros(np.shape(x))
    for k, ((ax, ay), (bx, by)) in enumerate(zip(points[:-1], points[1:])):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.hypot(x - ax - t * dx, y - ay - t * dy)
        closer = d < best
        best, along = np.where(closer, d, best), np.where(closer, k + t, along)
    return best, along


def way_length(points):
    return sum(math.dist(a, b) for a, b in zip(points[:-1], points[1:]))


def on_way(from_middle):
    """The point of the canyon lane's way that far from its middle, and the way's direction there, towards the middle."""
    left = from_middle
    for (bx, by), (ax, ay) in zip(WAY[:0:-1], WAY[-2::-1]):
        length = math.dist((ax, ay), (bx, by))
        if left <= length:
            t = left / length
            return (bx + (ax - bx) * t, by + (ay - by) * t), ((bx - ax) / length, (by - ay) / length)
        left -= length
    raise ValueError(from_middle)


# ---- the ground ------------------------------------------------------------------------------------------------------
def west(spacing, offset=0.0):
    """The points of the western half's grid: up to and with the mirror line, or (offset 0.5) the middles of its cells."""
    corners = 1 if offset == 0 else 0
    j, i = np.mgrid[0:int(round(DEPTH / spacing)) + corners, 0:int(round(WIDTH / spacing)) // 2 + corners]
    return (i + offset) * spacing, (j + offset) * spacing


def whole(a, shared):
    """The whole ground from its western half: mirrored, the middle column kept once when it lies on the mirror line."""
    return np.concatenate([a, a[:, -2::-1] if shared else a[:, ::-1]], axis=1)


def fold(y):
    return MID_Y - np.abs(y - MID_Y)


def open_ground(x, y):
    """How far each point lies outside the open ground (negative inside), its edges wandering, and the floor's height there."""
    distance, floor, nearest = np.full(x.shape, 1e3), np.zeros(x.shape), np.full(x.shape, 1e3)
    for points, half, levels in OPEN:
        d, along = polyline(x, fold(y), points)
        d = d - half
        # A soft union, so that passages open into the lanes in rounded corners.
        k = 9.0
        blend = np.clip(0.5 + 0.5 * (distance - d) / k, 0, 1)
        distance = distance * (1 - blend) + d * blend - k * blend * (1 - blend)
        floor = np.where(d < nearest, np.interp(along, np.arange(len(levels)), levels), floor)
        nearest = np.minimum(nearest, d)
    rng = np.random.default_rng(SEED)
    # The rock's edge: bays and buttresses tens of metres long, notches of a few.
    edge = 4.5 * fbm(rng, 44, x, y, 3) + 1.6 * fbm(rng, 11, x, y, 2)
    return distance - 1.5 + edge * smoothstep(-14, 4, distance), floor


def lake_share(x, y):
    """1 where what lies beyond the shore lane's outer side is the lake, 0 where it is rock."""
    way = np.interp(x, [p[0] for p in WAY], [2 * MID_Y - p[1] for p in WAY])
    rng = np.random.default_rng(SEED + 5)
    # Its western end is a bay that rounds off towards the far side, its banks winding.
    bank = 640 - 350 * np.sqrt(np.clip(1 - (np.clip(y - 660, 0, None) / 262) ** 2, 0, 1)) + 46 * fbm(rng, 110, x, y, 4)
    return smoothstep(bank - 14, bank + 26, x) * smoothstep(-4, 14, y - way) * smoothstep(934, 900, y)


def make():
    """The western half's points, how far each lies outside the open ground, and the heights."""
    x, y = west(SPACING)
    d, level = open_ground(x, y)
    rng = np.random.default_rng(SEED + 1)

    # The floor: each place's height, blended over some twenty metres, with low swells; the core's own ground nearly even.
    floor = blur(whole(level, True), 11 / SPACING)[:, :x.shape[1]]
    calm = 1 - 0.75 * np.exp(-(np.hypot(x - CORE[0], y - CORE[1]) / 50) ** 2)
    floor = floor + calm * (0.9 * fbm(rng, 70, x, y, 3) + 0.25 * fbm(rng, 16, x, y, 2))

    # Rock: massifs between the ways, higher towards their middles; at the map's rim ridges that hide its edge.
    lake = lake_share(x, y)
    prow = smoothstep(200, 260, x) * smoothstep(200, 130, np.abs(y - MID_Y))      # what lies between the lanes
    outer = 1 - prow
    outer = np.where((np.abs(y - MID_Y) < MID_Y - 201) & (x > 300), 0, outer)
    outer = blur(whole(outer, True), 5)[:, :x.shape[1]]
    inner_top = 13 + 8 * smoothstep(6, 42, d) + 4 * fbm(rng, 60, x, y, 3)
    outer_top = 24 + 34 * smoothstep(10, 100, d) + 18 * (ridged(rng, 120, x, y) - 0.4) * smoothstep(12, 70, d)
    top = inner_top * (1 - outer) + outer_top * outer
    # Its upper edge goes up and down as the rock broke, a few metres over a few.
    top = top + 3.2 * fbm(rng, 17, x, y, 2) * smoothstep(2, 9, d) * smoothstep(40, 16, d)
    # The wall stands steep, in beds of harder and softer rock that sag a little along their length.
    foot = 7.5 + 3 * fbm(rng, 38, x, y, 2) + 2.5 * fbm(rng, 13, x, y, 1)
    rise = np.clip((d - WALL_AT) / foot, 0, 1)
    beds = rise * 3
    bed_no = np.floor(beds)
    ledges = np.clip((bed_no + np.clip((beds - bed_no - 0.3 - 0.25 * fbm(rng, 50, x, y, 2)) * 2.2, 0, 1)) / 3, 0, 1)
    wall = top * (0.3 * smoothstep(0, 1, rise) + 0.7 * ledges)
    # The tops are rounded and lumpy, and the ridges at the rim go on rising in a second step.
    wall = wall + smoothstep(8, 20, d) * 2.2 * fbm(rng, 26, x, y, 3)
    wall = wall + outer * smoothstep(26, 36, d + 8 * fbm(rng, 40, x, y, 2)) * 10
    wall = wall + outer * smoothstep(40, 90, d) * 26 * (ridged(rng, 90, x, y) - 0.45)
    land = floor + np.where(d > WALL_AT, wall, 0)

    # The lake: the beach runs down into it, its bed lies ten metres deep, and hills rise on its far side.
    bed = -1.3 - 0.19 * np.clip(d, 0, 55) + 0.4 * fbm(rng, 30, x, y, 2)
    far = smoothstep(DEPTH - 112, DEPTH - 40, y + 34 * fbm(rng, 120, x, y, 4))
    bed = bed + far * (56 + 20 * fbm(rng, 90, x, y, 3))
    beach = smoothstep(-24, 0, d) * lake
    shore = floor * (1 - beach) + (-1.3) * beach
    h = np.where(d > 0, land * (1 - lake) + bed * lake, shore)
    h = 0.7 * h + 0.3 * blur(whole(h, True), 0.6)[:, :x.shape[1]]
    return x, y, d, h


def slope_degrees(h, spacing=SPACING):
    gy, gx = np.gradient(h, spacing)
    return np.degrees(np.arctan(np.hypot(gx, gy)))


def ground_kinds(h_all):
    """Which ground lies on each 4 m cell: rock where it is steep, sand by the lake, gravel where many have driven, else grass."""
    x, y = west(CELL, 0.5)
    d, _ = open_ground(x, y)
    fy = fold(y)
    rng = np.random.default_rng(SEED + 2)
    step = int(CELL / SPACING)
    slope = slope_degrees(h_all)[1::step, 1::step][:, :x.shape[1]]
    height = h_all[1::step, 1::step][:, :x.shape[1]]
    kind = np.full(x.shape, GRASS, dtype=np.uint8)
    wander = 3.5 * fbm(rng, 26, x, y, 3)

    lane, _ = polyline(x, fy, WAY)
    kind[lane + wander < 10] = GRAVEL
    # The canyon's floor is gravel nearly from wall to wall, with grass in patches.
    patches = fbm(rng, 34, x, y, 3)
    kind[(y < MID_Y) & (x > 330 + 6 * wander) & (lane < LANE_HALF + 8) & (patches < 0.28)] = GRAVEL
    for points, _, _ in OPEN[4:11]:
        if len(points) > 1:
            trail, _ = polyline(x, fy, points)
            kind[trail + wander < 5.5] = GRAVEL
    kind[np.hypot(x - POINT[0], fy - POINT[1]) + wander < 19] = GRAVEL
    kind[np.hypot(x - LAIR[0], y - LAIR[1]) + 2 * wander < 40] = GRAVEL
    kind[np.hypot(x - CORE[0], y - CORE[1]) + wander < 30] = GRAVEL
    kind[np.hypot(x - GATE[0], fy - GATE[1]) + wander < 20] = GRAVEL
    # The shore: sand from the lake's bed up to the lane's inner side.
    kind[(y > MID_Y) & (x > 318 + 5 * wander) & (lane + wander < LANE_HALF + 60) & (y - MID_Y > 200 - 0.35 * (640 - x)) & (height < 3)] = SAND
    # The massifs' tops keep their grass; what is steep is rock.
    kind[slope > 27] = ROCK
    # Rock begins on the level a little before the wall: where two kinds met on the slope, their border would show the cells.
    kind[(d > WALL_AT - 5.8) & (d < WALL_AT + 6) & (lake_share(x, y) < 0.5)] = ROCK
    return kind


# ---- what stands on it -----------------------------------------------------------------------------------------------
# Cover, active: machines go round it, rounds stop at it. hrock1@<name> is the hills' own rock at another size
# (game/scripts/Game.cs, Artefacts), the others are the story's props (Props.cs): across, deep and high in metres, and how
# deep they are sunk.
COVER = {
    "hrock1@stone": (8.0, 6.0, 14.0, 1.0),      # standing stones round the lair
    "hrock1@block": (9.0, 7.0, 5.5, 0.6),
    "hrock1@slab": (13.0, 7.5, 7.0, 0.8),
    "generator@arena": (8.0, 8.0, 6.5, 1.0),    # wreckage of an older war
    "debris_beam@arena": (18.0, 4.0, 4.2, 1.0),
    "crate_large@arena": (6.0, 4.4, 4.2, 0.4),
}
# (x, y, turn) in the north-western quarter; each is set four times, folded over both middle lines.
COVER_AT = {
    "hrock1@stone": [(596.0, 411.0, 60), (612.0, 391.0, 35)],
    "hrock1@block": [(392, 217, 150), (604, 219, 80), (618, 291, 120), (300, 318, 45)],
    "hrock1@slab": [(455, 243, 172), (578, 338, 150)],
    "generator@arena": [(452, 404, 25)],
    "debris_beam@arena": [(500, 183, 8)],
    "crate_large@arena": [(404, 408, 60), (411.5, 402.5, 35)],
}
# Seen, never reached, and so not the same on both sides: a mast over the upper point, an old pod sunk in the lake before the
# shore's middle, and what tells the bases apart from afar: masts among palms behind the western, rock needles behind the eastern.
SIGHTS = [
    ("radio_mast", 640, 254, -1, 0),
    ("pod_drop@old", 652, 786, -15, 40),
    ("radio_mast", 72, 404, -2, 0),
    ("radio_mast", 60, 470, -8, 30),
    ("hrock1@15x13x44", 1208, 410, -3, 20),
    ("hrock1@13x11x34", 1222, 440, -3, 75),
    ("hrock1@14x12x39", 1206, 474, -3, 130),
]


def mirrored(point):
    return [WIDTH - point[0], *point[1:]]


def four(x, y, turn):
    """A thing in the north-western quarter and its three images."""
    return [(x, y, turn), (WIDTH - x, y, -turn % 360), (x, 2 * MID_Y - y, -turn % 360), (WIDTH - x, 2 * MID_Y - y, turn)]


def height_at(h, x, y):
    fx, fy = min(max(x / SPACING, 0), h.shape[1] - 1.001), min(max(y / SPACING, 0), h.shape[0] - 1.001)
    i, j = int(fx), int(fy)
    fx, fy = fx - i, fy - j
    return float((h[j, i] * (1 - fx) + h[j, i + 1] * fx) * (1 - fy) + (h[j + 1, i] * (1 - fx) + h[j + 1, i + 1] * fx) * fy)


def scattered(x, y, seed, number, apart, fits):
    """Points of the western half's grid drawn by chance where they fit, no two nearer than that."""
    rng, found = np.random.default_rng(seed), []
    spots = np.argwhere(fits)
    for j, i in spots[rng.permutation(len(spots))]:
        px, py = float(x[j, i] + rng.uniform(-1, 1)), float(y[j, i] + rng.uniform(-1, 1))
        if px < MID_X - apart / 2 and all(math.hypot(px - q[0], py - q[1]) >= apart for q in found):
            found.append((px, py))
            if len(found) == number:
                break
    return found, rng


def palms(x, y, d, h):
    """Palms on closed ground alone, where nothing drives: in groves on the massifs' tops, along the rim and round the lake."""
    slope = slope_degrees(whole(h, True))[:, :x.shape[1]]
    groves = fbm(np.random.default_rng(SEED + 4), 60, x, y, 2)
    fits = (d > 10) & (d < 100) & (slope < 24) & (h > WATER + 1.5) & (groves > -0.12) & (np.minimum(np.minimum(x, y), DEPTH - y) > 8)
    found, rng = scattered(x, y, SEED + 3, 190, 7, fits)
    return [(("palm01", "palm02", "palm03")[int(rng.choice(3, p=[0.4, 0.35, 0.25]))], px, py, float(rng.uniform(0, 360))) for px, py in found]


def boulders(x, y, d, h):
    """Blocks fallen from the cliffs, at their foot and up on the edge they broke from, all on closed ground."""
    slope = slope_degrees(whole(h, True))[:, :x.shape[1]]
    lake = lake_share(x, y)
    found, rng = scattered(x, y, SEED + 6, 120, 9, (((d > 3.6) & (d < 4.8)) | ((d > 9) & (d < 22) & (slope < 20))) & (lake < 0.1))
    shore, more = scattered(x, y, SEED + 7, 16, 16, (d > 5) & (d < 16) & (lake > 0.9))
    lines = []
    for px, py in found + shore:
        # Those at the foot stay small enough not to lie where machines go.
        foot = d[int(py / SPACING), int(px / SPACING)] < 5
        across = float(more.uniform(3, 6)) if (px, py) in shore else float(rng.uniform(4, 7.5)) if foot else float(rng.uniform(5, 11))
        # As deep as its lowest edge: on a slope the upper side sinks in, and nothing hangs in the air.
        reach = 0.4 * across
        low = min(height_at(h, px + reach * math.cos(a), py + reach * math.sin(a)) for a in np.arange(0, 2 * math.pi, math.pi / 4))
        # On the very edge of a cliff one would stick out of its face.
        if not foot and (px, py) not in shore and height_at(h, px, py) - low > 1.5:
            continue
        sunk = 0.2 * across + height_at(h, px, py) - low
        lines.append((f"hrock1@{across:.0f}x{across * rng.uniform(0.6, 0.9):.0f}x{across * rng.uniform(0.55, 0.95):.0f}", px, py, float(rng.uniform(0, 360)), sunk))
    return lines


def scenario(x, y, d, h_west, h):
    lines = [f"// The arena's ground (tools/planet-maker/{Path(__file__).name} makes this file): rocks, wrecks and palms. The mode sets its own",
             "// buildings (arena.arena.json); the pods and machines here are for looking round it as an ordinary match.",
             "RACES_DEFAULT", "\tRED PC", "\tBLUE AI", "ENDRACES_DEFAULT", "",
             "ARTEFACTS", "MODELS models\\planet\\hilly\\hilly.arf"]
    for name, (across, deep, high, sunk) in COVER.items():
        a, b = across / 2, deep / 2
        lines.append(f"ACTIVE {name} COST 0 HP 30000 ARMOUR 100 IDS 0 HEIGHT {high:g} BOUNDARY {a:g} {-b:g} {a:g} {b:g} {-a:g} {b:g} {-a:g} {-b:g}")
        lines += [f"AT {px:.2f} {py:.2f} {height_at(h, px, py) - sunk:.2f} {turn:g}" for at in COVER_AT[name] for px, py, turn in four(*at)]
    seen = {}
    for name, px, py, turn in palms(x, y, d, h_west):
        seen.setdefault(name, []).append((px, py, height_at(h, px, py), turn))
        # The eastern base's ridge stays bare: its needles are what one knows it by.
        if px > 150:
            seen[name].append((WIDTH - px, py, height_at(h, px, py), -turn % 360))
    for name, px, py, turn, sunk in boulders(x, y, d, h_west):
        z = height_at(h, px, py) - sunk
        seen.setdefault(name, []).extend([(px, py, z, turn), (WIDTH - px, py, z, -turn % 360)])
    for px, py, across, deep, over, turn in STACKS:
        name, z = f"hrock1@{across}x{deep}x{over + STACKS_SUNK}", WATER - STACKS_SUNK
        seen.setdefault(name, []).extend([(px, py, z, turn), (WIDTH - px, py, z, -turn % 360)])
    for name, px, py, lift, turn in SIGHTS:
        seen.setdefault(name, []).append((px, py, max(height_at(h, px, py), WATER) + lift, turn))
    for name in sorted(seen):
        lines.append(f"DUMB {name}")
        lines += [f"AT {px:.2f} {py:.2f} {z:.2f} {turn:.0f}" for px, py, z, turn in seen[name]]
    lines += ["ENDARTEFACTS", ""]
    for race, core, heading in (("RED", CORE, 0), ("BLUE", mirrored(CORE), 180)):
        side = 1 if heading == 0 else -1
        z = height_at(h, *core)
        lines += [f"RACE {race} none", f"CAMERA_POS {core[0]:g} {core[1] + 90:g} 80 -90 41 0 ZENITH", "CONSTRUCTIONS",
                  f"POD 1 {core[0]:g} {core[1]:g} {z:.2f} {heading} T_ION_ORBITAL_CANNON", "MACHINES",
                  f"AGGRESSOR 1 1 {core[0] + side * 48:g} {core[1] - 12:g} {z:.2f} GRUNT R_BOLTER",
                  f"CONSTRUCTOR 1 1 {core[0] + side * 48:g} {core[1] + 14:g} {z:.2f} DOZER", "NBMU 750", "NORE 0", "ENDRACE", ""]
    return "\n".join(lines)


def places():
    """The mode's places (sim/Machines.Sim/Survival/ArenaMap.cs), team B's the mirror image of team A's."""
    def place(point, turn=0):
        return {"x": round(point[0], 1), "y": round(point[1], 1), "turn": turn}

    towers = []
    for at in TOWERS_AT:
        (px, py), (dx, dy) = on_way(at)
        towers.append((px + dy * TOWER_BESIDE, py - dx * TOWER_BESIDE))     # to the left of the way: the cliff's side

    def lane(name, folded):
        def f(point):
            return (point[0], 2 * MID_Y - point[1]) if folded else tuple(point)
        way = [f(p) for p in WAY] + [f(mirrored(p)) for p in WAY[-2::-1]]
        return {"name": name, "way": [{"x": p[0], "y": p[1]} for p in way],
                "a": {"gate": place(f(GATE)), "towers": [place(f(t)) for t in towers]},
                "b": {"gate": place(f(mirrored(GATE)), 180), "towers": [place(f(mirrored(t)), 180) for t in towers]}}

    return {
        "teamA": "Red", "teamB": "Blue", "neutral": "Yellow",
        "baseA": {"core": place(CORE), "towers": [place(t) for t in CORE_TOWERS], "shopRadius": SHOP_RADIUS},
        "baseB": {"core": place(mirrored(CORE), 180), "towers": [place(mirrored(t), 180) for t in CORE_TOWERS], "shopRadius": SHOP_RADIUS},
        "lanes": [lane("Canyon", False), lane("Shore", True)],
        "points": [{"name": "North point", "x": POINT[0], "y": POINT[1], "radius": POINT_RADIUS},
                   {"name": "South point", "x": POINT[0], "y": 2 * MID_Y - POINT[1], "radius": POINT_RADIUS}],
        "boss": {"x": LAIR[0], "y": LAIR[1], "turn": 90, "leash": 55},
    }


# ---- writing ---------------------------------------------------------------------------------------------------------
def png(file, pixels):
    """A grey (rows x columns) or colour (rows x columns x 3) picture of bytes, without another library."""
    pixels = np.ascontiguousarray(pixels, dtype=np.uint8)
    rows, columns = pixels.shape[:2]
    raw = b"".join(b"\0" + pixels[r].tobytes() for r in range(rows))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    header = struct.pack(">IIBBBBB", columns, rows, 8, 0 if pixels.ndim == 2 else 2, 0, 0, 0)
    Path(file).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def rectangles(blocked):
    """The closed cells as rectangles: runs along the rows, alike runs below one another joined."""
    found, running = [], {}
    for row in range(blocked.shape[0] + 1):
        runs = set()
        if row < blocked.shape[0]:
            edges = np.flatnonzero(np.diff(np.concatenate([[0], blocked[row].astype(int), [0]])))
            runs = {(int(a), int(b)) for a, b in zip(edges[::2], edges[1::2])}
        for run in [r for r in running if r not in runs]:
            found.append((run[0], running.pop(run), run[1], row))
        for run in runs:
            running.setdefault(run, row)
    return sorted(found, key=lambda r: (r[1], r[0]))


ENVIRONMENT = """// Made by tools/planet-maker/arena.py: late morning over the hills. The sun stands over the lake, square to the line
// between the bases, and hardly moves (two degrees in the longest match): neither team is blinded, and both see the
// ground as brightly lit as the other does.
colour table:	"sun colours"
{
	0	(1.00, 0.95, 0.85)
}

colour table:	"sun directional"
{
	0	(0.98, 0.90, 0.76)
}

colour table:	"sun ambient"
{
	0	(0.50, 0.54, 0.60)
}

orbit:		"sun orbit"
{
	min elevation:	44
	max elevation:	47
	radius:		80000
	set heading:	90
	start time:	0
	period:		288000
}

satellite: "sun"
{
	mesh colour table:	"sun colours"
	dir colour table:	"sun directional"
	ambient colour table:	"sun ambient"
	orbit:			"sun orbit"
	mesh file:		"models/planet/hilly/sky/sun.x"
}

colour table:	"fog colours"
{
	0	(0.62, 0.70, 0.78, 0.9)
}

fog:
{
	max visibility:		1600
	colour table:		"fog colours"
	controller:		"sun"
}

colour table:	"sky colours 00"
{
	0	(0.78, 0.84, 0.88)
}

colour table:	"sky colours 10"
{
	0	(0.55, 0.70, 0.86)
}

colour table:	"sky colours 20"
{
	0	(0.24, 0.44, 0.70)
}

dynamic sky:
{
	mesh file:		"models/planet/hilly/sky/sky01.x"
	controller:		"sun"
	colour table @  0:	"sky colours 00"
	colour table @ 10:	"sky colours 10"
	colour table @ 40:	"sky colours 20"
}
"""


def write(h, kinds, blocked):
    OUT.mkdir(parents=True, exist_ok=True)
    rows, columns = h.shape
    (OUT / "heights.bin").write_bytes(struct.pack("<iif", columns, rows, SPACING) + h.astype("<f4").tobytes())
    per_tile = int(TILE / SPACING)
    lines = [f"PLANET_SIZE {TILES_X} {TILES_Y}", f"TILE_SIZE {TILE:g}", "TILE_CELLS 4 4", "TILE_BOUNDS -40 -40 40 40", "BACKGROUND_FILE none", ""]
    for ty in range(TILES_Y):
        for tx in range(TILES_X):
            block = h[ty * per_tile:(ty + 1) * per_tile + 1, tx * per_tile:(tx + 1) * per_tile + 1]
            lines += [f"// Tile({tx},{ty})", "ROTATION 0", f"HEIGHT {float(block.mean()):.3f}", "TILE lod\\none.lod", ""]
    (OUT / f"{NAME}.psf").write_text("\n".join(lines), "ascii")
    # Half a metre inside the cells' edges: the path search closes every cell a corner of which lies in an obstacle, and
    # on the edges themselves that would close a cell more on one side only.
    lines = [f"// Made by tools/planet-maker/{Path(__file__).name}: everything outside the open ground.", f"DOMAIN 0 0 0 {WIDTH:g} {DEPTH:g}", ""]
    for x0, y0, x1, y1 in rectangles(blocked):
        a, b, c, e = x0 * CELL + 0.5, y0 * CELL + 0.5, x1 * CELL - 0.5, y1 * CELL - 0.5
        lines += ["OBSTACLE 4 20", f"{a:g} {b:g}", f"{c:g} {b:g}", f"{c:g} {e:g}", f"{a:g} {e:g}", ""]
    (OUT / f"{NAME}.csp").write_text("\n".join(lines), "ascii")
    (OUT / f"{NAME}.env").write_text(ENVIRONMENT, "ascii")
    (OUT / "sky.txt").write_text("hilly\n", "ascii")
    (OUT / "water.txt").write_text(f"{WATER:g}\n", "ascii")
    png(OUT / "materials.png", kinds)


def steepest(h, cells):
    """The steepest edge of the ground drawn on each nav cell, in degrees."""
    step, (rows, columns) = int(CELL / SPACING), cells
    rise = np.zeros(cells)
    for axis, (down, right) in ((0, (step, step + 1)), (1, (step + 1, step))):
        edges = np.abs(np.diff(h, axis=axis)) / SPACING
        for j in range(down):
            for i in range(right):
                rise = np.maximum(rise, edges[j::step, i::step][:rows, :columns])
    return np.degrees(np.arctan(rise))


def draw_plan(file, h, kinds, blocked):
    step = int(CELL / SPACING)
    colours = np.array([[96, 128, 62], [150, 146, 138], [214, 186, 128], [104, 92, 80]], float)
    gy, gx = np.gradient(h, SPACING)
    shade = np.clip(0.95 + 0.35 * (gx * 0.4 - gy * 0.7), 0.35, 1.45)[:-1, :-1]
    picture = colours[kinds.repeat(step, 0).repeat(step, 1)] * shade[..., None]
    picture[h[:-1, :-1] < WATER] = (60, 100, 130)
    picture[blocked.repeat(step, 0).repeat(step, 1)] *= 0.74
    yy, xx = np.mgrid[0:picture.shape[0], 0:picture.shape[1]] * SPACING

    def disc(point, radius, colour, ring=0.0):
        r = np.hypot(xx - point[0], yy - point[1])
        picture[(r < radius) & (r >= ring)] = colour
    at = places()
    for lane in at["lanes"]:
        way, _ = polyline(xx, yy, [(p["x"], p["y"]) for p in lane["way"]])
        picture[way < 1.2] = (250, 240, 120)
        for side, colour in (("a", (220, 50, 40)), ("b", (50, 90, 230))):
            gate = lane[side]["gate"]
            picture[(np.abs(xx - gate["x"]) < 20) & (np.abs(yy - gate["y"]) < 20)] = colour
            for tower in lane[side]["towers"]:
                disc((tower["x"], tower["y"]), 5, colour)
    for base, colour in ((at["baseA"], (220, 50, 40)), (at["baseB"], (50, 90, 230))):
        disc((base["core"]["x"], base["core"]["y"]), 15, colour)
        disc((base["core"]["x"], base["core"]["y"]), base["shopRadius"] + 1, colour, base["shopRadius"] - 1)
        for tower in base["towers"]:
            disc((tower["x"], tower["y"]), 5, colour)
    for point in at["points"]:
        disc((point["x"], point["y"]), point["radius"] + 1, (255, 255, 255), point["radius"] - 2)
    disc(LAIR, 47, (240, 170, 40), 44)
    disc(LAIR, 6, (240, 170, 40))
    for name, spots in COVER_AT.items():
        for px, py, _ in (q for spot in spots for q in four(*spot)):
            disc((px, py), COVER[name][0] / 2, (40, 36, 34))
    png(file, np.clip(picture, 0, 255))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan")
    args = parser.parse_args()
    x, y, d, h_west = make()
    h = whole(h_west, True).astype(np.float32)
    blocked = whole(open_ground(*west(CELL, 0.5))[0] > 0, False)
    kinds = whole(ground_kinds(h), False)
    write(h, kinds, blocked)
    (MAPS / f"{NAME}.scn").write_text(scenario(x, y, d, h_west, h), "ascii")
    (MAPS / f"{NAME}.arena.json").write_text(json.dumps(places(), indent=1) + "\n", "ascii")
    print(f"open {100 * (1 - blocked.mean()):.0f} %, steepest open cell {steepest(h, blocked.shape)[~blocked].max():.0f} degrees, "
          f"heights {h.min():.0f} to {h.max():.0f} m, a lane's way {2 * way_length(WAY):.0f} m")
    if args.plan:
        draw_plan(args.plan, h, kinds, blocked)


if __name__ == "__main__":
    main()
