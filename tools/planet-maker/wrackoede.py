"""The crash planet of act 1 and 2 (Wracköde), made from the plan in docs/story/akt1-karte.svg.

    python tools/planet-maker/wrackoede.py [--base picture.png] [--base-metres 30]

Writes data/planets/wrackoede/: the planet's surface (.psf), its obstacles for the path search (.csp), its sky and light
(.env, the day-and-night desert's with a longer day), its heights on a 4 m grid (heights.bin, as tools/classic-export writes them) and which ground lies
where on an 8 m grid (materials.png: 0 sand, 1 pale sand, 2 rock). A picture of the heights with the plan's places
drawn on it goes to docs/story/akt1-hoehen.png.

Every place of the plan is shaped here by numbers (the crater's width and depth, the mesa's height, the canyon's
course ...), so the map can be changed and made again. --base takes a grey picture (a heightmap drawn by hand or by an
image model, white high) as the ground under the places: it is stretched over the planet and scaled to --base-metres.

Coordinates: the plan's pixels (0..1000) times 3.04 are the planet's metres; x runs east, y south, as on the plan.
"""
import argparse
import math
import re
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
NAME = "wrackoede"
OUT = REPO / "data" / "planets" / NAME
DAYNIGHT = REPO / "data" / "original" / "models" / "planet" / "daynight"
# The day: the sun from 12 degrees below the horizon to 50 above and down again in 40 minutes, the match starting in
# the afternoon with the sun at 20 degrees and sinking (EnvOrbit rises over the first half of the period, then sets).
SUN = {"min elevation": -12, "max elevation": 50, "period": 2400, "start time": 1781}
# The moon keeps the same day and stands highest (20 degrees) at midnight: above 13.5 degrees it lights the night a
# little blue, as on the day-and-night desert, where it kept a day of its own and often left the night black.
MOON = {"min elevation": 5, "max elevation": 20, "period": 2400, "start time": (1781 + 1200) % 2400}
VISIBILITY = 1000          # metres: the desert's 400 hid the far side of the valley; the dust still veils it
# Dusty air: by day the fog, the skyline and the horizon take the sand's colour, the sky overhead is a pale, worn blue,
# the sun's light is warm and the shade is lit by the dust it scatters. Keys are the sun's height in degrees, as in
# daynight.env; dawn, dusk and night keep the original's colours.
DUST = {
    "fog colours": {5.63: (0.62, 0.47, 0.28), 6: (0.71, 0.56, 0.37), 7: (0.80, 0.65, 0.46)},
    "skyline colours": {5.63: (0.55, 0.42, 0.25), 6: (0.63, 0.50, 0.33), 7: (0.72, 0.58, 0.41)},
    "sky colours 00": {7: (1.00, 0.84, 0.62)},
    "sky colours 20": {6: (0.36, 0.50, 0.66), 9: (0.42, 0.50, 0.60)},
    "sun light directional": {7: (0.92, 0.80, 0.62), 9.5: (1.00, 0.88, 0.70)},
    "sun light ambient": {7: (0.36, 0.29, 0.20), 9.5: (0.30, 0.24, 0.16)},
}

TILES = 38                 # tiles of 80 m along a side: 3040 m
TILE = 80.0
SPACING = 4.0              # metres between heights (the nav grid's cell, too)
SIZE = TILES * TILE
N = int(SIZE / SPACING) + 1  # heights along a side
PX = SIZE / 1000.0         # metres per pixel of the plan
MATERIAL_CELL = 8.0
STEEP_DEGREES = 32.0       # steeper ground is an obstacle

SAND, PALE, ROCK = 0, 1, 2

# ---- the plan (pixels of akt1-karte.svg) ------------------------------------------------------------------------
POD = (200, 825)
POD_ROLL, POD_PITCH = 4.0, 1.5                             # degrees the pod leans: its east side down, its door (north) down
TRAIL = ((170, 860), (420, 620), (640, 400))            # quadratic curve of the crash's debris
GRAVEYARD = (360, 520, 170, 115)                         # ellipse: centre, radii
UPLAND = [(60, 85), (530, 75), (575, 170), (490, 320), (430, 392), (220, 398), (60, 430)]
# Shortened 2026-12-18 (user: "Der Canyon ist sehr lang und sieht langweilig aus"): some 620 m instead of 1,140 m.
CANYON = [(300, 425), (288, 392), (262, 355), (252, 315), (265, 280), (285, 262), (290, 245)]
CAVE = (291, 237)
# The canyon's middle (act 1, Act1.Canyon.cs): a rockfall across it, leaving a narrow way along its west wall (plan pixels:
# the heap's centre, its radius and height in metres), an old tower on top of it. Act1.Rockfall keeps its middle in metres,
# for the blocks the game lays on it (Game.StoryAct1.Rockfall.cs).
ROCKFALL = (254, 318, 24, 11)
CRATER = (760, 250, 160)                                 # centre, radius
# The one way down into the crater (act 1, the wreck): a cut from the plain south of the rim, through the rim (the breach),
# straight down to the crater's floor south-east of the stern, where the stern field lies (an ellipse: centre, radii).
# Everything else of the crater stays closed: the bow and the hull's middle are never reached.
CRATER_WAY = ((720.4, 467.1), (751.6, 365.1))
WAY_HALF, WAY_SIDES = 2.8, 9.0                           # the way's floor either side of its middle, and its sides, in plan pixels
STERN_FIELD = (758.2, 354.6, 21, 17)
MESA = [(790, 500), (900, 470), (930, 560), (880, 610), (800, 600)]
MESA_RAMP = ((832, 690), (852, 600))                     # from the ground up to the mesa's south edge
RIM_RIDGE = ((850, 485), (795, 418))                     # from the mesa's top down to the crater's rim
PIT = (690, 790, 120, 90)                                # the old open-pit mine: centre, radii
PIT_RAMP = ((588, 728), (676, 790))
HULL = (615, 607)
# Act 2's torn-off hull section (sim/Machines.Sim/Story/Act2.Hull.cs) lies here, its outer walls in metres (west, north, east,
# south), on the nav grid's 4 m lines; its break faces west. The ground under it and round it lies level (make, below).
HULL_BOX = (1844.0, 1828.0, 1900.0, 1860.0)
BLUE = (860, 845)                                        # the test scenario's other side, on the plain in the south-east
KNOLLS = [(140, 585, 18, 16), (525, 455, 13, 12), (470, 905, 20, 14), (905, 760, 16, 20), (560, 330, 20, 22),
          (380, 700, 11, 9), (120, 470, 15, 12)]
SPIRES = [(545, 520, 5, 28), (175, 650, 4, 22), (600, 905, 5, 26), (930, 650, 4, 24), (470, 420, 4, 30)]
BORDER = {"north": 78, "east": 952, "south": 945, "west": 66}  # where the walkable land ends


# ---- helpers ------------------------------------------------------------------------------------------------------
def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, sigma):
    """Gaussian blur by FFT (sigma in cells)."""
    if sigma <= 0:
        return a
    h, w = a.shape
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    kernel = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    pad = int(3 * sigma)
    padded = np.pad(a, pad, mode="reflect")
    hp, wp = padded.shape
    fy = np.fft.fftfreq(hp)[:, None]
    fx = np.fft.fftfreq(wp)[None, :]
    kernel = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    out = np.real(np.fft.ifft2(np.fft.fft2(padded) * kernel))
    return out[pad:pad + h, pad:pad + w]


def noise(rng, cells_per_feature, shape):
    """Smooth value noise in -1..1 with features about cells_per_feature wide."""
    h, w = shape
    coarse = rng.uniform(-1, 1, (int(h / cells_per_feature) + 3, int(w / cells_per_feature) + 3))
    big = np.array(Image.fromarray(coarse.astype(np.float32), mode="F").resize(
        (int(coarse.shape[1] * cells_per_feature), int(coarse.shape[0] * cells_per_feature)), Image.BICUBIC))
    return big[:h, :w]


def fbm(rng, metres, shape, octaves=4):
    total, amp, norm = np.zeros(shape), 1.0, 0.0
    cells = metres / SPACING
    for _ in range(octaves):
        total += amp * noise(rng, max(cells, 2), shape)
        norm += amp
        amp *= 0.5
        cells /= 2
    return total / norm


def ledges(t, steps, sharpness=4.0):
    """0..1 to 0..1 in steps: flat ledges joined by steep risers, as sandstone weathers."""
    scaled = np.clip(t, 0, 1) * steps
    whole = np.floor(scaled)
    rise = np.clip((scaled - whole - 0.5) * sharpness + 0.5, 0, 1)
    return np.clip((whole + rise) / steps, 0, 1)


def ridged(rng, metres, shape):
    """Sharp-crested ridges in 0..1."""
    return 1 - np.abs(fbm(rng, metres, shape, 3))


def dune_train(rng, x_m, y_m, shape, wavelength, height, turn_degrees, bend):
    """Dunes whose crests run across the wind (from the west, turned by turn_degrees): a long windward slope, a short
    lee, rounded crests that bend and break where the noise says."""
    turn = np.radians(turn_degrees)
    across = x_m * np.cos(turn) + y_m * np.sin(turn)
    along = -x_m * np.sin(turn) + y_m * np.cos(turn)
    across = across + bend * fbm(rng, wavelength * 4, shape, 3) + 0.3 * wavelength * fbm(rng, wavelength * 1.5, shape, 2)
    f = (across / wavelength) % 1.0
    windward = 0.72
    profile = np.where(f < windward, (1 - np.cos(np.pi * f / windward)) / 2, (1 + np.cos(np.pi * (f - windward) / (1 - windward))) / 2)
    # Crests come and go along their length, so the dunes stand apart rather than as endless walls.
    broken = smoothstep(-0.35, 0.35, fbm(rng, wavelength * 2.5, shape, 3) + 0.0 * along)
    return height * profile * broken


def dune_field(rng, x_m, y_m, shape):
    """Everything that makes the open ground sandy: big dunes in patches, small ones nearly everywhere, low swells and
    hummocks. Lee sides stay below 25 degrees, so machines drive over them."""
    big_patches = smoothstep(-0.25, 0.45, fbm(rng, 700, shape, 3))
    small_patches = 0.4 + 0.6 * smoothstep(-0.5, 0.5, fbm(rng, 400, shape, 3))
    relief = dune_train(rng, x_m, y_m, shape, 180, 9.0, -15, 70) * big_patches
    relief += dune_train(rng, x_m, y_m, shape, 55, 2.4, 10, 25) * small_patches
    relief += 2.5 * fbm(rng, 260, shape, 4) + 0.6 * fbm(rng, 40, shape, 2)
    return relief


def bezier(p0, p1, p2, steps=200):
    t = np.linspace(0, 1, steps)[:, None]
    return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)


def polyline_distance(px, py, points):
    """Distance in plan pixels from every point to a polyline, and the position along it (0..1)."""
    pts = np.asarray(points, dtype=float)
    best = np.full(px.shape, np.inf)
    along = np.zeros(px.shape)
    lengths = np.hypot(*(pts[1:] - pts[:-1]).T)
    total = lengths.sum()
    start = 0.0
    for (ax, ay), (bx, by), length in zip(pts[:-1], pts[1:], lengths):
        dx, dy = bx - ax, by - ay
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        d = np.hypot(px - (ax + t * dx), py - (ay + t * dy))
        closer = d < best
        best = np.where(closer, d, best)
        along = np.where(closer, (start + t * length) / total, along)
        start += length
    return best, along


def polygon_signed_distance(px, py, polygon):
    """Signed distance in plan pixels to a polygon: negative inside."""
    pts = list(polygon) + [polygon[0]]
    distance, _ = polyline_distance(px, py, pts)
    inside = np.zeros(px.shape, dtype=bool)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        crosses = ((ay > py) != (by > py)) & (px < (bx - ax) * (py - ay) / np.where(by - ay == 0, 1e-9, by - ay) + ax)
        inside ^= crosses
    return np.where(inside, -distance, distance)


def segment_ramp(px, py, start, end, half_width):
    """Where a straight ramp runs: its mask (1 in the middle, soft edges) and the position along it (0..1)."""
    d, t = polyline_distance(px, py, [start, end])
    return smoothstep(half_width + 3, half_width, d), t


# ---- the heights --------------------------------------------------------------------------------------------------
def make(base_picture=None, base_metres=30.0, seed=7):
    rng = np.random.default_rng(seed)
    shape = (N, N)
    y_m, x_m = np.mgrid[0:N, 0:N] * SPACING
    px, py = x_m / PX, y_m / PX

    # The open desert: long swells, small dunes whose crests run north to south (the wind comes from the west).
    h = 6.0 * fbm(rng, 900, shape) + 1.5 * fbm(rng, 200, shape, 3)
    warp = 25 * fbm(rng, 400, shape, 2)
    phase = (x_m + warp) / 55.0
    dune = (phase - np.floor(phase))
    dune = np.where(dune < 0.75, dune / 0.75, (1 - dune) / 0.25)  # gentle windward, steep lee side
    dune_strength = 0.5 + 0.5 * fbm(rng, 300, shape, 2)
    h += 1.5 * dune * dune_strength
    # Dune fields and hummocks over the open ground, from their own dice so the places keep their shapes. Near the
    # pod they lie low: its hollow stays a place to build on.
    sand_rng = np.random.default_rng(seed + 1000)
    shelter = 0.3 + 0.7 * smoothstep(40, 90, np.hypot(px - POD[0], py - POD[1]))
    h += shelter * dune_field(sand_rng, x_m, y_m, shape)
    if base_picture:
        picture = Image.open(base_picture).convert("F").resize((N, N), Image.BICUBIC)
        base = np.asarray(picture) / 255.0
        h += (base - base.mean()) * base_metres

    materials = np.full(shape, SAND, dtype=np.uint8)
    # Rock edges wander: the places' outlines are drawn on coordinates bent by noise.
    # The bend is large and small at once: bays and promontories hundreds of metres across, notches of tens of metres,
    # so that no edge runs straight for long (the outlines' own dice: the places keep their spots).
    outline_rng = np.random.default_rng(seed + 3000)
    bend_x, bend_y = 18 * fbm(rng, 180, shape, 5), 18 * fbm(rng, 180, shape, 5)
    wx, wy = px + bend_x, py + bend_y
    # The rim and the upland bend more: their long edges would run straight otherwise. The crater, the mesa and the
    # mine keep the smaller bend, so they stay where the plan has them and meet their ramps and roads.
    ex = wx + 40 * fbm(outline_rng, 650, shape, 3) + 5 * fbm(outline_rng, 45, shape, 2)
    ey = wy + 40 * fbm(outline_rng, 650, shape, 3) + 5 * fbm(outline_rng, 45, shape, 2)

    # The rim: a sea of tall dunes in the south and west, cliffs 45 to 95 m high in the north and east, with peaks and
    # saddles along their crest.
    edge_noise = 18 * fbm(rng, 250, shape, 3)
    west = BORDER["west"] - px + edge_noise / PX
    south = py - BORDER["south"] + edge_noise / PX
    north = BORDER["north"] - ey + edge_noise / PX
    east = ex - BORDER["east"] + edge_noise / PX
    sea = np.maximum(west, south)
    big_dune = (phase * 0.45) % 1.0
    big_dune = np.where(big_dune < 0.7, big_dune / 0.7, (1 - big_dune) / 0.3)
    h += smoothstep(-10, 60, sea) * (24 + 16 * big_dune)
    cliff = np.maximum(north, east)
    crest = 70 + 10 * fbm(rng, 150, shape, 3) + 22 * fbm(outline_rng, 500, shape, 3) + 10 * (ridged(outline_rng, 220, shape) - 0.5)
    h += smoothstep(-6, 22, cliff) * crest
    h += 8 * smoothstep(-14, -4, cliff) * (cliff < -4)
    materials[cliff > -5] = ROCK

    # The upland in the north-west: rock 46 m above the plain (more on its hills, less in its hollows), its edge an
    # escarpment of layered rock with scree at its foot.
    upland = polygon_signed_distance(ex, ey, UPLAND)
    top = 46 + 6 * fbm(rng, 250, shape, 3) + 6 * ridged(rng, 160, shape) + 10 * fbm(outline_rng, 500, shape, 3)
    h += smoothstep(11, -11, upland) * top
    h += 9 * smoothstep(18, 2, upland) * (upland > 2)
    materials[upland < 8] = ROCK

    # The canyon through it: a floor at the plain's height, 35 to 50 m wide between stepped walls, ending at the
    # burial chamber's cave.
    # Its walls are layered later (strata); here they get their course: wider and narrower stretches, buttresses and
    # bays where the rock split along its joints, and a slope steep enough for the layers to stand as cliffs.
    rock_rng = np.random.default_rng(seed + 2000)
    d, t = polyline_distance(px, py, CANYON)
    width = 6 + 2 * t + 1.5 * fbm(rock_rng, 180, shape, 2)
    floor = 1.0 + 3.0 * t
    joints = 2.2 * fbm(rock_rng, 36, shape, 3) + 1.2 * (ridged(rock_rng, 70, shape) - 0.5)
    wiggle = 1.5 * fbm(rng, 60, shape, 2)
    walls = smoothstep(width, width + 20, d + wiggle + joints)
    inside = d < width + 23
    h = np.where(inside, floor + (h - floor) * walls, h)
    materials[inside & (walls < 0.08)] = SAND
    cave = np.hypot(px - CAVE[0], py - CAVE[1])
    h = np.where(cave < 12, np.minimum(h, floor - 8 * smoothstep(12, 4, cave)), h)
    # The rockfall in its middle: a heap of blocks from the east wall, as steep as a cliff, its west foot leaving a narrow way.
    fall = np.hypot(px - ROCKFALL[0], py - ROCKFALL[1]) * PX
    fall_rng = np.random.default_rng(seed + 2500)  # its own draws, so nothing else of the planet changes
    blocks = 1.6 * fbm(fall_rng, 12, shape, 2) + 1.2 * (ridged(fall_rng, 9, shape) - 0.5)
    heap = ROCKFALL[3] * smoothstep(ROCKFALL[2], ROCKFALL[2] * 0.45, fall + 2.5 * blocks)
    h = np.where(fall < ROCKFALL[2] + 6, np.maximum(h, h + heap), h)
    materials[(fall < ROCKFALL[2]) & (heap > 1.5)] = ROCK

    # The graveyard: a wide pale plain, almost flat.
    gx, gy, grx, gry = GRAVEYARD
    e = np.hypot((wx - gx) / grx, (wy - gy) / gry)
    flat = smoothstep(1.05, 0.8, e)
    # It keeps a third of the sand's small relief, so it does not lie like a floor.
    h = h * (1 - flat) + (1.2 + 0.35 * (h - blur(h, 25)) + 0.4 * fbm(rng, 80, shape, 2)) * flat
    materials[e < 0.95] = PALE

    # The pod's hollow and the trail of the crash: a shallow basin and a scorched groove towards the crater.
    r = np.hypot(px - POD[0], py - POD[1])
    h -= 3.0 * smoothstep(45, 0, r)
    materials[r < 40] = PALE
    trail, _ = polyline_distance(px, py, bezier(*TRAIL))
    h -= 1.5 * smoothstep(18, 4, trail)

    # Knolls and spires of rock, for cover and for the skyline.
    for kx, ky, radius, height in KNOLLS + SPIRES:
        k = np.hypot(wx - kx, wy - ky)
        h += ledges(smoothstep(radius, radius * 0.5, k), 2) * height
        materials[k < radius * 0.9] = ROCK

    # The crater: 970 m across, 60 m deep below the plain, its rim 26 m above it, its walls inside steep and stepped all
    # round, so that nothing climbs down to the wreck but by the one way cut through its south rim (below): the rest of it
    # is only seen, from the rim and from afar. Its ejecta fall away
    # outside. The ship came down from the south-west: a groove of scorched debris runs up to the rim and ends there.
    cx, cy, cr = CRATER
    q = np.hypot(wx - cx, wy - cy) / cr + 0.04 * fbm(rng, 120, shape, 3)
    inner = -60 + 86 * ledges(smoothstep(0.76, 1.0, q), 4) + 4 * np.clip(q / 0.76, 0, 1) ** 2
    outside = 26 * np.power(np.maximum(q, 1), -3.5)
    h = np.where(q < 1, inner + 0.15 * h, h + outside)
    materials[(q > 0.72) & (q < 1.1)] = ROCK
    groove, along = polyline_distance(px, py, [(470, 545), (cx - 40, cy + 40)])
    descent = 1.0 - 4 * smoothstep(0.3, 0.6, along)
    trench = smoothstep(26, 14, groove) * smoothstep(0.2, 0.45, along) * (q > 1.02)
    h = h * (1 - trench) + np.minimum(h, descent) * trench

    # The way down (act 1's wreck): from the plain it falls evenly (about 10 degrees) through a breach in the rim to the
    # crater's floor south-east of the stern; its sides stand as cliffs, so nothing leaves it but at either end.
    d, t = polyline_distance(px, py, CRATER_WAY)
    way = smoothstep(WAY_HALF + WAY_SIDES, WAY_HALF, d)
    (ax, ay), (bx, by) = CRATER_WAY
    top = float(h[int(round(ay * PX / SPACING)), int(round(ax * PX / SPACING))])
    bottom = float(h[int(round(by * PX / SPACING)), int(round(bx * PX / SPACING))])
    h = h * (1 - way) + (top + (bottom - top) * t) * way
    materials[way > 0.9] = SAND

    # The mesa with the radio mast: 62 m high, stepped all round with scree at its foot, one ramp up from the south,
    # a ridge down to the crater's rim.
    m = polygon_signed_distance(wx, wy, MESA)
    top = 62 + 1.5 * fbm(rng, 60, shape, 2)
    mesa = smoothstep(10, -6, m)
    h = np.maximum(h, h * (1 - mesa) + top * mesa)
    h += 8 * smoothstep(16, 8, m) * (m > 8)
    materials[m < 9] = ROCK
    ramp, t = segment_ramp(px, py, *MESA_RAMP, 4)
    h = np.maximum(h, np.where(ramp > 0, (h * (1 - t) + 62 * t) * ramp + h * (1 - ramp), h))
    ridge, t = segment_ramp(px, py, *RIM_RIDGE, 6)
    ridge_height = 62 * (1 - t) + 27 * t
    h = np.maximum(h, ridge_height * ridge + h * (1 - ridge))

    # The old open-pit mine: three terraces 10 m apart, a haul road from the north-west rim to its floor.
    ox, oy, orx, ory = PIT
    e = np.hypot((wx - ox) / orx, (wy - oy) / ory)
    terraces = -10 * smoothstep(1.0, 0.96, e) - 10 * smoothstep(0.71, 0.67, e) - 10 * smoothstep(0.40, 0.36, e)
    pit = smoothstep(1.05, 1.0, e)
    level = np.where(e < 1, 0.6 + 0.2 * fbm(rng, 40, shape, 2), h)
    h = h * (1 - pit) + (level + terraces) * pit
    road, t = segment_ramp(px, py, *PIT_RAMP, 4)
    road_height = -30 * smoothstep(0.1, 1.0, t) + 0.6
    h = np.where((road > 0) & (e < 1.08), road_height * road + h * (1 - road), h)
    materials[(e < 1.0) & (e > 0.36) & (road == 0)] = ROCK

    # The rock is layered sandstone: wherever rock stands steep, it breaks into horizontal beds of different thickness,
    # each a cliff over a ledge, at the same heights all over the valley. Ramps, roads, the mine's terraces and the
    # floors stay as they are. Fallen blocks lie at the foot of the cliffs.
    keep = (pit > 0.5) | (road > 0) | (ramp > 0) | (ridge > 0) | (trench > 0.5) | (way > 0.9)
    h, materials = layered_rock(h, materials, keep, rock_rng, shape)

    # Soften what was stamped, a little, so that nothing is a step of one cell.
    h = 0.75 * h + 0.25 * blur(h, 1.0)

    # The pod's pad: the ground under the pod and round it lies on one plane, leaning as the pod came to rest
    # (sim/Machines.Sim/Story/Act1.cs; the view sets the pod on it, Game.StoryAct1), its east side lower and its door
    # (north) a little lower than its back, so that the trio inside drives on the pod's own floor.
    pod = np.array(POD, dtype=float) * PX
    dx, dy = x_m - pod[0], y_m - pod[1]
    row, col = int(round(pod[1] / SPACING)), int(round(pod[0] / SPACING))
    plane = float(h[row, col]) - dx * math.tan(math.radians(POD_ROLL)) + dy * math.tan(math.radians(POD_PITCH))
    pad = smoothstep(34, 24, np.hypot(dx, dy))
    h = h * (1 - pad) + plane * pad

    # Act 2's hull section: the ground under it level at its own mean, so the bay's floor is the ground (the view lays its
    # plating on it), blending into the sand within 14 m of its walls.
    x0, y0, x1, y1 = HULL_BOX
    beyond = np.maximum(np.maximum(x0 - x_m, x_m - x1), np.maximum(y0 - y_m, y_m - y1))
    level = float(h[beyond <= 0].mean())
    pad = smoothstep(14, 4, beyond)
    h = h * (1 - pad) + level * pad

    # The bunker's entrance (grave_bunker): level at its point's height under the lift cabin behind its door, or the sand
    # stands through the cabin's floor; blending into the plain within 10 m.
    level = float(h[int(round(BUNKER_AT[1] / SPACING)), int(round(BUNKER_AT[0] / SPACING))])
    h = h * (1 - bunker_pad(x_m, y_m)) + level * bunker_pad(x_m, y_m)
    return h.astype(np.float32), materials


def strata(h, rng):
    """Heights snapped into beds of sandstone 6 to 13 m thick: in each bed most of the rise is a steep band at its top
    (a hard layer, standing as a cliff), the rest a gentle ledge (a soft layer, weathered back)."""
    thickness = rng.uniform(6.0, 13.0, 60)
    cliff = rng.uniform(0.18, 0.4, 60)          # the share of each bed that stands as cliff
    bounds = -120 + np.concatenate([[0], np.cumsum(thickness)])
    i = np.clip(np.searchsorted(bounds, h, side="right") - 1, 0, len(thickness) - 1)
    f = np.clip((h - bounds[i]) / thickness[i], 0, 1)
    c = cliff[i]
    ledge_rise = 0.08
    g = np.where(f < 1 - c, f * ledge_rise / (1 - c), ledge_rise + (f - (1 - c)) * (1 - ledge_rise) / c)
    return bounds[i] + thickness[i] * g


def layered_rock(h, materials, keep, rng, shape):
    slope = slope_degrees(h)
    rock = blur((materials == ROCK).astype(float), 2.0)
    weight = smoothstep(16, 30, slope) * np.clip(rock * 1.5, 0, 1) * (~keep)
    weight = blur(weight, 1.0)
    # The beds lie nearly level: their edges rise and fall a metre or two over a hundred, so no ledge is drawn with a ruler.
    sag = 1.8 * fbm(rng, 140, shape, 3)
    layered = h * (1 - weight) + (strata(h + sag, rng) - sag) * weight
    # Blocks at the foot: next to cliffs, not on them, as lumps of a few metres.
    cliffs = slope_degrees(layered) > 40
    near = blur(cliffs.astype(float), 3.0)
    foot = smoothstep(0.06, 0.25, near) * (~cliffs) * (~keep)
    lumps = np.clip(fbm(rng, 14, shape, 2) * 2.2 - 0.25, 0, 1) ** 0.6
    layered += foot * lumps * rng.uniform(2.5, 4.5)
    materials = materials.copy()
    materials[(foot * lumps) > 0.3] = ROCK
    return layered, materials


# ---- what the game reads --------------------------------------------------------------------------------------
def slope_degrees(h):
    gy, gx = np.gradient(h, SPACING)
    return np.degrees(np.arctan(np.hypot(gx, gy)))


def obstacles(h):
    """Rectangles of 4 m cells that machines cannot cross: the steep ground and the land beyond the rim."""
    slope = slope_degrees(h)
    cells = N - 1
    s = (slope[:-1, :-1] + slope[1:, :-1] + slope[:-1, 1:] + slope[1:, 1:]) / 4
    y_m, x_m = (np.mgrid[0:cells, 0:cells] + 0.5) * SPACING
    px, py = x_m / PX, y_m / PX
    outside = (px < BORDER["west"] - 14) | (px > BORDER["east"] + 4) | (py < BORDER["north"] - 4) | (py > BORDER["south"] + 14)
    # The crater's inside is closed whatever its walls' slope here and there, but for its one way down and the stern field
    # at its foot (act 1's wreck): the bow and the hull's middle are only seen, never reached.
    way, _ = polyline_distance(px, py, CRATER_WAY)
    fx, fy, frx, fry = STERN_FIELD
    field = np.hypot((px - fx) / frx, (py - fy) / fry) < 1
    crater = (np.hypot(px - CRATER[0], py - CRATER[1]) < CRATER[2] * 0.9) & (way > WAY_HALF + 0.5) & ~field
    blocked = (s > STEEP_DEGREES) | outside | crater
    rectangles, open_runs = [], {}
    for y in range(cells):
        runs, x = [], 0
        row = blocked[y]
        while x < cells:
            if row[x]:
                start = x
                while x < cells and row[x]:
                    x += 1
                runs.append((start, x))
            else:
                x += 1
        next_open = {}
        for run in runs:
            if run in open_runs:
                next_open[run] = open_runs.pop(run)
            else:
                next_open[run] = y
        for (x0, x1), y0 in open_runs.items():
            rectangles.append((x0, y0, x1, y))
        open_runs = next_open
    for (x0, x1), y0 in open_runs.items():
        rectangles.append((x0, y0, x1, cells))
    return rectangles, blocked


def write(h, materials):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "heights.bin", "wb") as f:
        f.write(struct.pack("<iif", N, N, SPACING))
        f.write(h.astype("<f4").tobytes())

    per_tile = int(TILE / SPACING)
    lines = [f"PLANET_SIZE {TILES} {TILES}", f"TILE_SIZE {TILE:g}", "TILE_CELLS 4 4", "TILE_BOUNDS -40 -40 40 40",
             "BACKGROUND_FILE m_desert.bg", ""]
    for ty in range(TILES):
        for tx in range(TILES):
            block = h[ty * per_tile:(ty + 1) * per_tile + 1, tx * per_tile:(tx + 1) * per_tile + 1]
            lines += [f"// Tile({tx},{ty})", "ROTATION 0", f"HEIGHT {float(block.mean()):.3f}", "TILE lod\\ariz00.lod", ""]
    (OUT / f"{NAME}.psf").write_text("\n".join(lines), "ascii")

    rectangles, blocked = obstacles(h)
    lines = [f"// Made by tools/planet-maker/{Path(__file__).name}: ground steeper than {STEEP_DEGREES:g} degrees and the land beyond the rim.",
             f"DOMAIN 0 0 0 {SIZE:g} {SIZE:g}", ""]
    for x0, y0, x1, y1 in rectangles:
        a, b, c, d = x0 * SPACING, y0 * SPACING, x1 * SPACING, y1 * SPACING
        lines += ["OBSTACLE 4 20", f"{a:g} {b:g}", f"{c:g} {b:g}", f"{c:g} {d:g}", f"{a:g} {d:g}", ""]
    (OUT / f"{NAME}.csp").write_text("\n".join(lines), "ascii")
    (OUT / f"{NAME}.env").write_text(environment(), "ascii")
    # Its sky is the day-and-night desert's, its ground painted with the desert's pictures (ClassicAssets.OwnPlanets.cs).
    (OUT / "sky.txt").write_text("daynight\n", "ascii")

    cells = int(SIZE / MATERIAL_CELL)
    step = int(MATERIAL_CELL / SPACING)
    grid = materials[:cells * step:step, :cells * step:step].copy()
    steep = slope_degrees(h)[:cells * step:step, :cells * step:step] > 28
    grid[steep] = ROCK
    Image.fromarray(grid, mode="L").save(OUT / "materials.png")
    return rectangles, blocked


def environment():
    """The day-and-night desert's sky, light and fog (daynight.env) with a longer day, a higher noon and clearer air."""
    text = (DAYNIGHT / "daynight.env").read_text("ascii")
    for name, values in (("sun orbit", SUN), ("moon orbit", MOON)):
        start = text.index(f'"{name}"\n{{')
        end = text.index("}", start)
        orbit = text[start:end]
        for key, value in values.items():
            orbit, count = re.subn(rf"({key}:\s*)-?[\d.]+", rf"\g<1>{value}", orbit)
            assert count == 1, (name, key)
        text = text[:start] + orbit + text[end:]
    text, count = re.subn(r"(max visibility:\s*)[\d.]+", rf"\g<1>{VISIBILITY}", text)
    assert count == 1
    for name, entries in DUST.items():
        start = text.index(f'colour table:\t"{name}"\n{{')
        end = text.index("}", start)
        table = text[start:end]
        for key, (r, g, b) in entries.items():
            # A line "key (r, g, b[, a])": the colour is set, an alpha kept.
            pattern = rf"(\n\s*{re.escape(f'{key:g}')}\s+\()[\d.]+,\s*[\d.]+,\s*[\d.]+"
            table, count = re.subn(pattern, rf"\g<1>{r:.2f}, {g:.2f}, {b:.2f}", table)
            assert count == 1, (name, key)
        text = text[:start] + table + text[end:]
    return (f"// daynight.env, changed by tools/planet-maker/{Path(__file__).name}: the sun's and the moon's day, the "
            "visibility and dusty colours.\n" + text)


def wreck_effects(h, heading):
    """The wreck's smoke column from its break, the gloom its smoke lays in the crater and its fires, where
    tools/blender/mothership_wreck.py found them on the hull (game/assets/story/props/mothership_wreck.spots.json, the
    prop's own frame): turned and set as the scenario sets the prop (game/scripts/Props.cs, Artefact)."""
    import json
    spots_file = REPO / "game" / "assets" / "story" / "props" / "mothership_wreck.spots.json"
    if not spots_file.exists():
        return []
    spots = json.loads(spots_file.read_text("utf-8"))
    cx, cy = CRATER[0] * PX, CRATER[1] * PX
    ground = float(h[int(round(cy / SPACING)), int(round(cx / SPACING))])
    turn = -math.radians(heading)

    def world(local):
        x, up, z = local[:3]
        wx = x * math.cos(turn) + z * math.sin(turn)
        wz = -x * math.sin(turn) + z * math.cos(turn)
        return f"{cx + wx:.1f} {cy + wz:.1f} {ground + up:.1f} 0"

    lines = ["DUMB fx_wreck_smoke", f"AT {world(spots['smoke'])}",
             f"DUMB fx_gloom_{CRATER[2] * PX * 0.95:.0f}", f"AT {cx:.1f} {cy:.1f} {ground:.1f} 0"]
    for width in sorted({int(f[3]) for f in spots["fires"]}):
        lines.append(f"DUMB fx_fire_{width}")
        lines += [f"AT {world(f)}" for f in spots["fires"] if int(f[3]) == width]
    return lines


# The pieces strewn round the pod (the first night's cover and finds): story props at a size of their own (name@size),
# their footprint (across, deep) and height in metres, how deep they are sunk, and how many.
DEBRIS = [
    ("debris_panel@big", "debris_panel", 12, 9, 1.6, 0.4, 9),
    ("debris_beam@big", "debris_beam", 22, 3.6, 3.6, 1.2, 7),
    ("crate_large@big", "crate_large", 6, 4.4, 4, 0.8, 8),
    ("generator@big", "generator", 9, 9, 6.5, 1.5, 3),
    ("pipe_run@big", "pipe_run", 11, 5.5, 2.8, 0.6, 5),
    ("barrel@big", "barrel", 2, 2, 2.8, 0.5, 10),
]


# Act 1's places (sim/Machines.Sim/Story/Act1.cs, metres): the pod (the trio starts in it), the way out of its door to the
# north, the three cells. The debris keeps clear of them.
ACT1_KEEP = [(608, 2508), (608, 2478), (608, 2456), (705, 2425), (512, 2392), (772, 2548)]


# What a prop of the plain takes and leaves (user 2026-12-15: "Alle Teile sollten kaputt machbar sein. Und einige davon
# sollen dann BMU droppen ... die Kisten und Fässer ein bisschen was ... die Kisten ein bisschen mehr ... Generatoren
# sollten auch was"): hit points and the BMUs its wreck pays the trio (GameWorld.DropDebris), by the prop's kind. A Grunt
# has some 60 hit points and armour, its wreck pays 17. What is not listed (the pod's walls, the relics, the mast, the
# console, the pit's rack and terminal) cannot be destroyed.
WORTH = {
    "barrel": (12, 2),
    "crate_small": (20, 3),
    "crate_large": (40, 5),
    "generator": (80, 8),
    "pipe_run": (60, 0),
    "debris_panel": (120, 0),
    "debris_beam": (120, 0),
}


def worth(name):
    """The COST, HP and ARMOUR words of a prop's ACTIVE line."""
    if (taken := WORTH.get(name.split("@")[0])) is None:
        return "COST 0 HP 30000 ARMOUR 100"
    hit_points, bmu = taken
    return f"COST {bmu} HP {hit_points} ARMOUR 0"


def debris_field(h, seed=11):
    """The crash's debris round the pod: pieces from 30 to 190 m off it, most towards the north-east (the way the ship
    came down), none on steep ground or closer than 9 m to another, sunk a little and turned at random; a few of them
    still burning. Active artefacts: machines go round them, and they stand in the way of sight."""
    rng = np.random.default_rng(seed)
    pod = np.array(POD, dtype=float) * PX
    slope = slope_degrees(h)
    trail = np.array([TRAIL[1][0] - TRAIL[0][0], TRAIL[0][1] - TRAIL[1][1]], dtype=float)
    lines, placed, burning = [], [], []
    for name, _, across, deep, height, sink, count in DEBRIS:
        half_x, half_y = across / 2, deep / 2
        lines.append(f"ACTIVE {name} {worth(name)} IDS 0 HEIGHT {height:g} BOUNDARY "
                     f"{half_x:g} {-half_y:g} {half_x:g} {half_y:g} {-half_x:g} {half_y:g} {-half_x:g} {-half_y:g}")
        done = tries = 0
        while done < count and tries < 4000:
            tries += 1
            # Towards the trail (north-east) twice as often as elsewhere.
            angle = rng.uniform(0, 2 * np.pi) if rng.random() < 0.45 else math.atan2(-trail[1], trail[0]) + rng.normal(0, 0.55)
            distance = rng.uniform(30, 190) ** 1.0
            point = pod + distance * np.array([math.cos(angle), -math.sin(angle)])
            row, col = int(round(point[1] / SPACING)), int(round(point[0] / SPACING))
            if not (0 < row < N - 1 and 0 < col < N - 1) or slope[row, col] > 14:
                continue
            if any(np.hypot(*(point - q)) < 9 + max(across, deep) / 2 for q in placed):
                continue
            if any(np.hypot(*(point - np.array(k))) < 8 + max(across, deep) / 2 for k in ACT1_KEEP):
                continue
            placed.append(point)
            ground = float(h[row, col])
            lines.append(f"AT {point[0]:.1f} {point[1]:.1f} {ground - sink:.2f} {rng.uniform(0, 360):.0f}")
            if name.startswith(("generator", "crate_large")) and rng.random() < 0.5:
                burning.append((point, ground + height * 0.6))
            done += 1
    # The pod itself is the game's Pod, set on its leaning pad by the story (Act1, Game.StoryAct1).
    if burning:
        lines.append("DUMB fx_fire_4")
        lines += [f"AT {p[0]:.1f} {p[1]:.1f} {z:.1f} 0" for p, z in burning]
    return lines


# The graveyard's relics (act 1, scene 4): the pods and machines of a seeding centuries older than the crash, half sunk in
# the pale plain. Story props at a size of their own: name@old is a story prop (pod_drop, as big as the trio's pod) that the view leans as
# it lies (game/scripts/Props.cs, Lean); relic@<kind> is an old machine, which act 1's view shows by its model
# (game/scripts/Game.StoryAct1.Day.cs, OldMachine): the demo's prototypes (the two-eyed and the four-eyed Grunt on tracks,
# the tall walker knelt down; tools/blender/recipes/grunt_proto.py and walker_proto.py) and
# the original's Dozer, Behemoth and Locator. Their footprint (across, deep) and height in metres, how deep they are sunk,
# and how many. Each kind is placed in turn from the same draws, so the prototypes split what were 6 old Grunts and 3
# Grunt 2s at the same spots: the walker's footprint is the Grunt 2's it took over, though it kneels wider.
# Of the old pods only the first is set down (user 2026-12-15: "Auf dem Friedhof sollten nicht so viele Pods sein. Nur
# 1 oder maximal 2"); all six are still drawn, so the other relics lie where they lay, clear of where the rest stood.
SHOWN_PODS = 1

RELICS = [
    ("pod_drop@old", 22, 22, 34, 10.0, 6),
    ("relic@grunt", 3.2, 3.2, 2.6, 0.7, 4),
    ("relic@grunt_quad", 3.2, 3.2, 2.6, 0.7, 2),
    # Where the four-eyed one on wheels lay (dropped, user 2026-12-04), two more four-eyed ones on tracks, from the same draws.
    ("relic@grunt_quad", 3.6, 3.6, 3.0, 0.9, 2),
    ("relic@walker", 3.6, 3.6, 3.0, 0.9, 1),
    ("relic@dozer", 6, 4.5, 3.5, 1.0, 2),
    ("relic@behemoth", 10, 8, 6, 1.8, 1),
    ("relic@locator", 3, 3, 2, 0.6, 1),
]

# The graveyard's finds (sim/Machines.Sim/Story/Act1.cs, metres): the four wrecks to strip, the old Locator, and the plain's
# middle (tests/Machines.Tests/Sim/OwnPlanetTests.cs). The relics keep clear of them; one old pod lies by the old Locator.
GRAVE_KEEP = [(1012, 1798), (1184, 1726), (930, 1652), (1252, 1588), (1094, 1524), (1094, 1581)]
OLD_LOCATOR_POD = (1094, 1497)


def graveyard_field(h, seed=23):
    """The graveyard's relics, strewn over its plain, most on its south side (not near its edge, nor on steep ground, 16 m
    apart at least), sunk deep and turned at random; the first old pod by the old Locator. Active artefacts, as the debris round the pod."""
    rng = np.random.default_rng(seed)
    gx, gy, grx, gry = (v * PX for v in GRAVEYARD)
    slope = slope_degrees(h)
    lines, placed, pit_done = [], [], set()
    for name, across, deep, height, sink, count in RELICS:
        half_x, half_y = across / 2, deep / 2
        lines.append(f"ACTIVE {name} {worth(name)} IDS 0 HEIGHT {height:g} BOUNDARY "
                     f"{half_x:g} {-half_y:g} {half_x:g} {half_y:g} {-half_x:g} {half_y:g} {-half_x:g} {-half_y:g}")
        done = tries = 0
        while done < count and tries < 4000:
            tries += 1
            if name.startswith("pod_drop") and done == 0:
                point = np.array(OLD_LOCATOR_POD, dtype=float)
            else:
                # Thickest on the plain's south side, the pod's, where its finds lie.
                angle, reach = rng.uniform(0, 2 * np.pi), math.sqrt(rng.uniform(0.0, 1.0))
                point = np.array([gx + 0.72 * grx * reach * math.cos(angle), gy + 0.2 * gry + 0.66 * gry * reach * math.sin(angle)])
                if any(np.hypot(*(point - np.array(k))) < 14 + max(across, deep) / 2 for k in GRAVE_KEEP):
                    continue
                if any(np.hypot(*(point - q)) < 16 + max(across, deep) / 2 for q in placed):
                    continue
            row, col = int(round(point[1] / SPACING)), int(round(point[0] / SPACING))
            if slope[row, col] > 8:
                continue
            placed.append(point)
            ground = float(h[row, col])
            turn = rng.uniform(0, 360)
            if not name.startswith("pod_drop") or done < SHOWN_PODS:
                lines.append(f"AT {point[0]:.1f} {point[1]:.1f} {ground - sink:.2f} {turn:.0f}")
            done += 1
        # The workshop's dead old machines on the mine's floor (pit_workshop), sunk only a little.
        for dx, dy, angle in ([] if name in pit_done else PIT_RELICS.get(name, [])):
            x, y = PIT_WORKSHOP_AT[0] + dx, PIT_WORKSHOP_AT[1] + dy
            lines.append(f"AT {x:.1f} {y:.1f} {float(h[int(round(y / SPACING)), int(round(x / SPACING))]) - 0.3:.2f} {angle}")
        pit_done.add(name)
    return lines


# The stern field at the foot of the way down (act 1, the wreck; sim/Machines.Sim/Story/Act1.cs, metres): where the way meets
# the floor, the three finds to take (the Dozer's blueprint by the hole in the stern, an electric charge, a Grunt 3 chassis),
# and the rounds of the survivors' three patrols. The wreckage strewn there keeps clear of them, and of the drag marks.
STERN_KEEP = [(2283, 1115), (2250, 1074), (2342, 1102), (2334, 1042)]
# The Schlepper's drag marks over the field into the hole in the stern (Act1.DragMarks, shown by the view).
STERN_DRAG = [(2283, 1115), (2262, 1092), (2222, 1078)]
STERN_ROUNDS = [[(2262, 1052), (2265, 1100), (2295, 1108), (2290, 1058)],
                [(2318, 1040), (2352, 1060), (2350, 1098), (2322, 1096)],
                [(2300, 1118), (2306, 1050)]]
# Pieces of the ship's stern strewn over the field: name@stern is a story prop at a size of its own (as the debris round the
# pod), its footprint (across, deep) and height in metres, how deep it is sunk, and how many lie inside the field for cover.
# The field's edge is closed by a fence of the same pieces end to end (STERN_FENCE), wherever beyond it lies the crater's
# closed floor rather than a cliff: no wall there is unseen (play test 2026-11-29: invisible walls everywhere).
STERN_DEBRIS = [
    ("debris_panel@stern", 12, 9, 1.6, 0.4, 2),
    ("debris_beam@stern", 22, 3.6, 3.6, 1.2, 1),
    ("generator@stern", 9, 9, 6.5, 1.5, 1),
    ("pipe_run@stern", 11, 5.5, 2.8, 0.6, 1),
    ("crate_large@stern", 6, 4.4, 4, 0.3, 4),
    ("barrel@stern", 2, 2, 2.8, 0.5, 5),
]
# The fence's pieces in the order they are laid end to end along each closed stretch of the edge, overlapping a little.
STERN_FENCE = ["debris_beam@stern", "crate_large@stern", "debris_panel@stern", "generator@stern", "pipe_run@stern",
               "debris_panel@stern", "crate_large@stern", "debris_beam@stern", "pipe_run@stern", "generator@stern"]


def segment_distance(p, a, b):
    a, b, p = np.array(a, dtype=float), np.array(b, dtype=float), np.array(p, dtype=float)
    t = np.clip(np.dot(p - a, b - a) / max(np.dot(b - a, b - a), 1e-9), 0, 1)
    return float(np.hypot(*(p - (a + t * (b - a)))))


def stern_fence_runs(h):
    """The stretches of the open ground's edge in the crater (the stern field's rim and the sides of the way down) beyond
    which lies the crater's closed floor rather than a cliff: lists of (point, tangent, outward) every 2 m, in metres."""
    slope = slope_degrees(h)
    _, blocked = obstacles(h)
    cells = N - 1
    s = (slope[:-1, :-1] + slope[1:, :-1] + slope[:-1, 1:] + slope[1:, 1:]) / 4

    def closed(point):
        col, row = int(point[0] // SPACING), int(point[1] // SPACING)
        if not (0 <= row < cells and 0 <= col < cells):
            return False
        return bool(blocked[row, col]) and s[row, col] <= STEEP_DEGREES

    fx, fy, frx, fry = (v * PX for v in STERN_FIELD)
    curves = []
    # The field's rim, every 2 m round it.
    rim = []
    steps = int(2 * math.pi * math.sqrt((frx ** 2 + fry ** 2) / 2) / 2)
    for i in range(steps):
        t = 2 * math.pi * i / steps
        point = np.array([fx + frx * math.cos(t), fy + fry * math.sin(t)])
        tangent = np.array([-frx * math.sin(t), fry * math.cos(t)])
        tangent /= np.linalg.norm(tangent)
        rim.append((point, tangent, np.array([tangent[1], -tangent[0]])))
    curves.append((rim, True))
    # Each side of the way down, from its top to the field.
    (ax, ay), (bx, by) = [(x * PX, y * PX) for x, y in CRATER_WAY]
    along = np.array([bx - ax, by - ay])
    length = float(np.linalg.norm(along))
    along /= length
    across = np.array([-along[1], along[0]])
    half = (WAY_HALF + 0.5) * PX
    for side in (1, -1):
        edge = [(np.array([ax, ay]) + along * d + across * side * half, along, across * side) for d in np.arange(0, length, 2.0)]
        edge = [e for e in edge if np.hypot((e[0][0] - fx) / frx, (e[0][1] - fy) / fry) > 1]
        curves.append((edge, False))
    runs = []
    for samples, round_ in curves:
        # Not across the way's mouth: the rim's fence ends clear of the way's sides.
        flags = [closed(point + outward * 3) and (not round_ or segment_distance(point, (ax, ay), (bx, by)) > half + 8)
                 for point, _, outward in samples]
        if round_ and all(flags):
            runs.append(samples)
            continue
        # Start after an open sample so a run round the rim is not cut in two.
        start = next((i for i, f in enumerate(flags) if not f), 0) if round_ else 0
        order = list(range(start, len(samples))) + (list(range(0, start)) if round_ else [])
        run = []
        for i in order:
            if flags[i]:
                run.append(samples[i])
            elif run:
                runs.append(run)
                run = []
        if run:
            runs.append(run)
    return runs


def stern_field(h, seed=31):
    """The wreckage of the stern field: a fence of pieces end to end along its edge wherever the crater's closed floor lies
    beyond (the rim and the lower sides of the way down), and a few pieces inside it for cover (clear of its finds, of the
    patrols' rounds and of one another), sunk a little and turned at random; some of them burning. Active artefacts:
    machines go round them, and they stand in the way of sight."""
    rng = np.random.default_rng(seed)
    fx, fy, frx, fry = (v * PX for v in STERN_FIELD)
    way = [tuple(v * PX for v in p) for p in CRATER_WAY]
    sizes = {name: (across, deep, height, sink) for name, across, deep, height, sink, _ in STERN_DEBRIS}
    at = {name: [] for name in sizes}
    placed, burning = [], []

    def put(name, point, angle):
        _, _, height, sink = sizes[name]
        row, col = int(round(point[1] / SPACING)), int(round(point[0] / SPACING))
        ground = float(h[row, col])
        at[name].append(f"AT {point[0]:.1f} {point[1]:.1f} {ground - sink:.2f} {angle % 360:.0f}")
        return ground + height * 0.6

    # The fence: each piece along the edge, half a metre over the last, its middle a little beyond the edge.
    turn = 0
    for run in stern_fence_runs(h):
        points = np.array([p for p, _, _ in run])
        steps = np.r_[0, np.cumsum(np.hypot(*np.diff(points, axis=0).T))]
        done = -1.0
        while done < steps[-1] + 1:
            name = STERN_FENCE[turn % len(STERN_FENCE)]
            turn += 1
            across, deep, _, _ = sizes[name]
            middle = done + across / 2 - 0.5
            i = int(np.clip(np.searchsorted(steps, middle), 0, len(run) - 1))
            point, tangent, outward = run[i]
            point = point + tangent * (middle - steps[i]) + outward * (deep / 2 - 1)
            top = put(name, point, math.degrees(math.atan2(tangent[1], tangent[0])) + rng.uniform(-6, 6))
            placed.append((point, max(across, deep) / 2))
            if name.startswith(("generator", "crate_large")) and rng.random() < 0.4:
                burning.append((point, top))
            done = middle + across / 2 - 0.5

    # The pieces inside, for cover.
    for name, across, deep, height, sink, count in STERN_DEBRIS:
        size = max(across, deep) / 2
        done = tries = 0
        while done < count and tries < 4000:
            tries += 1
            angle = rng.uniform(0, 2 * np.pi)
            reach = math.sqrt(rng.uniform(0.05, 0.8))
            point = np.array([fx + frx * reach * math.cos(angle), fy + fry * reach * math.sin(angle)])
            if segment_distance(point, *way) < 16 + size:
                continue
            if any(np.hypot(*(point - np.array(k))) < 9 + size for k in STERN_KEEP):
                continue
            if any(segment_distance(point, a, b) < 6 + size for r in STERN_ROUNDS for a, b in zip(r, r[1:] + r[:1])):
                continue
            if any(segment_distance(point, a, b) < 4 + size for a, b in zip(STERN_DRAG, STERN_DRAG[1:])):
                continue
            if any(np.hypot(*(point - q)) < 5 + size + other for q, other in placed):
                continue
            placed.append((point, size))
            put(name, point, rng.uniform(0, 360))
            done += 1

    lines = []
    for name, across, deep, height, sink, _ in STERN_DEBRIS:
        half_x, half_y = across / 2, deep / 2
        lines.append(f"ACTIVE {name} {worth(name)} IDS 0 HEIGHT {height:g} BOUNDARY "
                     f"{half_x:g} {-half_y:g} {half_x:g} {half_y:g} {-half_x:g} {half_y:g} {-half_x:g} {-half_y:g}")
        lines += at[name]
    if burning:
        lines.append("DUMB fx_fire_4")
        lines += [f"AT {p[0]:.1f} {p[1]:.1f} {z:.1f} 0" for p, z in burning]
    return lines


# The old radio mast on the mesa (act 1, sim/Machines.Sim/Story/Act1.cs, metres): a lattice tower with its equipment cabinet
# between its legs (game/assets/story/props/radio_mast.glb, tools/blender/radio_mast.py), its front and the cabinet's panel
# to the south, where the Locator hacks it (Act1.Mast, 6 m south of the tower's middle).
MAST = (2614, 1651)
MAST_SIZE = (5, 5, 48)


def radio_mast(h):
    across, deep, height = MAST_SIZE
    row, col = int(round(MAST[1] / SPACING)), int(round(MAST[0] / SPACING))
    ground = float(h[row - 1:row + 2, col - 1:col + 2].min())
    return [f"ACTIVE radio_mast COST 0 HP 30000 ARMOUR 100 IDS 0 HEIGHT {height:g} BOUNDARY "
            f"{across / 2:g} {-deep / 2:g} {across / 2:g} {deep / 2:g} {-across / 2:g} {deep / 2:g} {-across / 2:g} {-deep / 2:g}",
            f"AT {MAST[0]:.1f} {MAST[1]:.1f} {ground:.2f} 0"]


# The prototypes' workshop on the floor of the old open-pit mine (act 1, sim/Machines.Sim/Story/Act1.Workshop.cs, metres): four
# repair stands in a row, an old Grunt in each, under a gantry crane along them (both DUMB: driven under and round, the old
# Grunts are machines of their own), and round them what was left when the workshop stopped: a generator, crates, barrels, a
# pipe run, the rack of old Bolters, a panel and two old Grunts and a four-eyed one lying dead. Each: name@pit (a story prop at a
# size of its own), whether it blocks, its footprint (across, deep) and height, how deep it is sunk, and where it stands
# from the old Grunt (east, along the map's y) with its turn in degrees. The relics are the graveyard's kinds (PIT_RELICS).
PIT_WORKSHOP_AT = (2172, 2412)
PIT_WORKSHOP = [
    ("repair_station@pit", False, 5, 5, 3.6, 0.0, [(0, -9.75, 0), (0, -3.25, 0), (0, 3.25, 0), (0, 9.75, 0)]),
    ("bay_crane@pit", False, 20, 11.8, 7.55, 0.0, [(0, 0, 90)]),
    ("generator@pit", True, 4, 3.7, 3.6, 0.1, [(9, -9, 12)]),
    ("crate_large@pit", True, 3, 2.1, 2.1, 0.0, [(11, 6, 20), (11.5, 9.2, 14), (-8, 16, 75)]),
    ("crate_small@pit", True, 1.4, 1.4, 1.5, 0.0, [(13, 3.5, 40), (-8.5, 8, 10), (6, -12, 65)]),
    ("barrel@pit", True, 0.85, 0.85, 1.4, 0.0, [(12.5, -6, 0), (13.4, -7, 0), (12.8, -8.2, 0), (-9, -7, 0)]),
    ("pipe_run@pit", True, 4, 0.7, 1.9, 0.1, [(1, -13, 0), (5, -13, 0)]),
    ("weapon_rack@pit", True, 3, 1, 2.4, 0.0, [(-9, 2, 90)]),
    ("clamp_terminal@pit", True, 1, 1, 2, 0.0, [(-6.5, -6.5, 90)]),
]
PIT_RELICS = {"relic@grunt": [(-4, -14, 130), (16, -2, 300)], "relic@grunt_quad": [(17, 11, 210)]}


# The old mining shed on the graveyard's north edge (act 1, Act1.Shed, metres): its big charges in crates and barrels round
# the spot where a Grunt takes one up (kept clear, 3 m round it), for the tomb's buried entrance at the canyon's end.
SHED_AT = (1010, 1300)
SHED = [
    ("crate_large@shed", True, 3, 2.1, 2.1, 0.0, [(4.5, -3, 15), (5, 0.6, 80), (-4.5, -4, 40)]),
    ("crate_small@shed", True, 1.4, 1.4, 1.5, 0.0, [(2.5, 4.2, 20), (-1.5, -5.2, 70)]),
    ("barrel@shed", True, 0.85, 0.85, 1.4, 0.0, [(-4.2, 3, 0), (-3.3, 4.2, 0), (-5.2, 4.1, 0)]),
    ("generator@shed", True, 4, 3.7, 3.6, 0.1, [(0, -8, 90)]),
]


def pit_workshop(h, at=None, props=None):
    wx, wy = at or PIT_WORKSHOP_AT
    lines = []
    for name, blocks, across, deep, height, sink, places in props or PIT_WORKSHOP:
        half_x, half_y = across / 2, deep / 2
        kind = "ACTIVE" if blocks else "DUMB"
        boundary = f"{half_x:g} {-half_y:g} {half_x:g} {half_y:g} {-half_x:g} {half_y:g} {-half_x:g} {-half_y:g}"
        # A DUMB artefact has no box: it shows its prop at the prop's own size (the across, deep and height given are those).
        lines.append(f"{kind} {name} {worth(name)} IDS 0 HEIGHT {height:g} BOUNDARY {boundary}" if blocks else f"{kind} {name}")
        for dx, dy, angle in places:
            x, y = wx + dx, wy + dy
            ground = float(h[int(round(y / SPACING)), int(round(x / SPACING))])
            lines.append(f"AT {x:.1f} {y:.1f} {ground - sink:.2f} {angle % 360:.0f}")
    return lines


# The graveyard's old computer (act 1, Act1.GraveComputer, metres): a console in the plain's middle by the old Locator's pod,
# its panel to the south, where the Locator hacks it for the old chassis' blueprints. Inside the keep round the plain's middle,
# so the relics stay clear of it.
GRAVE_COMPUTER = (1100, 1581)


def grave_computer(h):
    x, y = GRAVE_COMPUTER
    ground = float(h[int(round(y / SPACING)), int(round(x / SPACING))])
    return ["ACTIVE core_console@grave COST 0 HP 30000 ARMOUR 100 IDS 0 HEIGHT 2 BOUNDARY 2 -0.9 2 0.9 -2 0.9 -2 -0.9",
            f"AT {x:.1f} {y:.1f} {ground - 0.2:.2f} 180"]


# The entrance of the old bunker under the graveyard (game/assets/story/props/bunker_entry.glb, user 2026-12-15: a new
# building in the original's manner, variant A of its sheet): on the plain's north side, north of the old Locator's pod, its
# door and ramp to the south (turn 0). Behind the door stands a lift cabin (tools/blender/bunker_lift.py), which the trio
# drives into and takes down (sim/Machines.Sim/Story/Act1.Bunker.cs).
BUNKER_AT = (1094, 1420)


def bunker_pad(x_m, y_m):
    beyond = np.maximum(np.abs(x_m - BUNKER_AT[0]) - 6, np.abs(y_m - (BUNKER_AT[1] - 2)) - 6)
    return smoothstep(10, 2, beyond)


def grave_bunker(h):
    x, y = BUNKER_AT
    ground = float(h[int(round(y / SPACING)), int(round(x / SPACING))])
    # The entrance and its door are shown at their own size (game/scripts/Props.cs, OwnSize), their boxes only what is hit:
    # the entrance's body round the cabin behind its doorway, 5.9 m wide and 6.9 deep (its back, and two side pieces nothing
    # shows), and the door, two leaves 1.7 to 2.25 m in front of the point, to be shot open (tools/blender/bunker_door.py;
    # user 2026-12-15: "Ja, Tür abtrennen"). Set so deep that the doorway's sill and the cabin's floor lie on the ground.
    # The side pieces reach 2.1 m out: the way's 4 m cells beside the door have their middles at 2 m, and with those free one
    # slipped past the shut door aslant (play test 2026-12-16).
    at = f"AT {x:.1f} {y:.1f} {ground - 0.64:.2f} 0"
    solid = "COST 0 HP 30000 ARMOUR 100 IDS 0 HEIGHT 10.7 BOUNDARY"
    return [f"ACTIVE bunker_entry@grave {solid} 7.9 -11 7.9 -5.2 -7.9 -5.2 -7.9 -11", at,
            "ACTIVE bunker_door@grave COST 0 HP 30 ARMOUR 0 IDS 0 HEIGHT 4.5 BOUNDARY 2.98 1.7 2.98 2.25 -2.97 2.25 -2.97 1.7", at,
            f"ACTIVE bunker_side_e@grave {solid} 7.9 -5.2 7.9 2.1 2.95 2.1 2.95 -5.2", at,
            f"ACTIVE bunker_side_w@grave {solid} -2.95 -5.2 -2.95 2.1 -7.9 2.1 -7.9 -5.2", at]


# The looters' outpost inside the canyon's mouth (act 1, Act1.Outpost, metres): crates, barrels and a generator round their
# store of BMU (kept clear, 3 m round it), a panel leant on the wall as a roof, and their fire.
OUTPOST_AT = (884, 1189)
OUTPOST = [
    ("crate_large@camp", True, 3, 2.1, 2.1, 0.0, [(5, -2, 20), (6, 1.5, 75)]),
    ("crate_small@camp", True, 1.4, 1.4, 1.5, 0.0, [(-4.5, -3.5, 40), (3.5, 4.5, 10)]),
    ("barrel@camp", True, 0.85, 0.85, 1.4, 0.0, [(-4, 3.5, 0), (-5, 2.4, 0), (-3, 4.6, 0)]),
    ("generator@camp", True, 4, 3.7, 3.6, 0.1, [(8, -7, 160)]),
    ("debris_panel@camp", True, 6, 4.5, 0.8, 0.2, [(10, 3, 100)]),
]
OUTPOST_FIRE = (-7, -6)

# The way of the dead machines before the tomb (act 1, Machines.Sim.Story.Act1.Canyon): the first seeding's old machines laid
# out on both sides of the canyon's last stretch like gravestones, facing its middle, ever more of them towards the entrance.
# Kept clear of the old probe (Act1.Probe) and of the entrance's front.
ALLEY = ["relic@grunt", "relic@grunt_quad", "relic@grunt", "relic@walker", "relic@grunt_quad", "relic@locator", "relic@grunt",
         "relic@dozer", "relic@grunt_quad", "relic@grunt", "relic@walker", "relic@grunt"]
ALLEY_SIZES = {n: (a, d, ht, sk) for n, a, d, ht, sk, _ in RELICS}
ALLEY_KEEP = [(842, 831), (885, 718), (876, 755)]


def canyon_alley(h):
    """The dead machines along the canyon's last 200 m: one every 14 to 20 m, by turns on its east and west side, 12 m out."""
    pts = np.asarray(CANYON, dtype=float) * PX
    lengths = np.hypot(*(pts[1:] - pts[:-1]).T)
    total = lengths.sum()
    lines, by_kind = [], {}
    along, side, k = total - 200, 1, 0
    while along < total - 30 and k < len(ALLEY):
        i = int(np.searchsorted(np.cumsum(lengths), along))
        start = along - (np.cumsum(lengths)[i] - lengths[i])
        d = (pts[i + 1] - pts[i]) / lengths[i]
        normal = np.array([-d[1], d[0]]) * side
        p = pts[i] + d * start + normal * 12
        if all(np.hypot(*(p - np.array(q))) > 12 for q in ALLEY_KEEP):
            facing = math.degrees(math.atan2(-normal[1], -normal[0]))
            by_kind.setdefault(ALLEY[k], []).append((p, facing))
            k += 1
        side = -side
        # Closer together towards the entrance.
        along += 20 - 6 * (along - (total - 200)) / 200
    for name, places in by_kind.items():
        across, deep, height, sink = ALLEY_SIZES[name]
        lines.append(f"ACTIVE {name} {worth(name)} IDS 0 HEIGHT {height:g} BOUNDARY "
                     f"{across / 2:g} {-deep / 2:g} {across / 2:g} {deep / 2:g} {-across / 2:g} {deep / 2:g} {-across / 2:g} {-deep / 2:g}")
        for p, facing in places:
            ground = float(h[int(round(p[1] / SPACING)), int(round(p[0] / SPACING))])
            lines.append(f"AT {p[0]:.1f} {p[1]:.1f} {ground - sink * 0.6:.2f} {facing % 360:.0f}")
    return lines


def outpost(h):
    x, y = OUTPOST_AT[0] + OUTPOST_FIRE[0], OUTPOST_AT[1] + OUTPOST_FIRE[1]
    ground = float(h[int(round(y / SPACING)), int(round(x / SPACING))])
    return pit_workshop(h, OUTPOST_AT, OUTPOST) + ["DUMB fx_fire_2", f"AT {x:.1f} {y:.1f} {ground + 0.3:.1f} 0"]


def scenario(h):
    """A scenario to walk the planet: red with its pod where the plan has it, blue in the crater, ore by the pod."""
    def at(x, y):
        """Plan pixels to the planet's metres, with the ground's height there."""
        mx, my = x * PX, y * PX
        return f"{mx:.1f} {my:.1f} {float(h[int(round(my / SPACING)), int(round(mx / SPACING))]):.2f}"

    lines = ["// A first look at the crash planet of act 1 (Wracköde), made by tools/planet-maker/wrackoede.py.",
             "RACES_DEFAULT", "\tRED PC", "\tBLUE AI", "ENDRACES_DEFAULT", "", "MINERAL SITES"]
    for x, y in [(110, 745), (300, 905), (325, 745), (520, 820)]:
        lines.append(f"SITE 1 3000 {at(x, y)}")
    # The mothership's wreck in the crater (game/assets/story/props/mothership_wreck.glb, tools/blender/mothership_wreck.py),
    # its nose towards the north-east, where the ship was heading: seen from the rim and from afar, never reached.
    heading = math.degrees(math.atan2(-(CRATER[1] - POD[1]), -(CRATER[0] - POD[0])))
    lines += ["ENDSITES", "", "ARTEFACTS", "DUMB mothership_wreck", f"AT {at(CRATER[0], CRATER[1])} {heading:.1f}"]
    lines += wreck_effects(h, heading)
    lines += debris_field(h)
    lines += graveyard_field(h)
    lines += stern_field(h)
    lines += radio_mast(h)
    lines += pit_workshop(h)
    lines += pit_workshop(h, SHED_AT, SHED)
    lines += outpost(h)
    lines += canyon_alley(h)
    lines += grave_computer(h)
    lines += grave_bunker(h)
    lines += ["ENDARTEFACTS", "", "RACE RED none", f"CAMERA_POS {POD[0] * PX:.0f} {POD[1] * PX + 120:.0f} 80 -90 41 0 ZENITH", "CONSTRUCTIONS",
              f"POD 1 {at(*POD)} 0 T_ION_ORBITAL_CANNON", "MACHINES",
              f"GEO_LOCATOR 1 1 {at(POD[0] + 12, POD[1] - 10)} 45",
              f"AGGRESSOR 1 1 {at(POD[0] + 16, POD[1] + 4)} GRUNT R_BOLTER",
              f"AGGRESSOR 1 1 {at(POD[0] + 20, POD[1] - 4)} GRUNT R_ELECTRIC_CHARGE",
              f"CONSTRUCTOR 1 1 {at(POD[0] - 14, POD[1] + 6)} DOZER",
              "NBMU 750", "NORE 0", "ENDRACE", "",
              "RACE BLUE data/mdesertB.spl", f"CAMERA_POS {BLUE[0] * PX:.0f} {BLUE[1] * PX:.0f} 80 -90 41 0 ZENITH", "CONSTRUCTIONS",
              f"POD 1 {at(*BLUE)} 0 T_ION_ORBITAL_CANNON", "MACHINES",
              f"AGGRESSOR 2 1 {at(BLUE[0] - 15, BLUE[1] - 12)} GRUNT L_BOLTER",
              f"CONSTRUCTOR 1 1 {at(BLUE[0] - 20, BLUE[1] + 5)} DOZER SQUAD 2",
              "NBMU 750", "NORE 0", "ENDRACE", ""]
    target = REPO / "data" / "maps" / "akt1.scn"
    target.write_text("\n".join(lines), "utf-8")
    return target


def preview(h, materials, blocked):
    """A shaded picture of the heights, rock tinted, obstacles hatched red, the plan's places named."""
    gy, gx = np.gradient(h, SPACING)
    light = np.clip((-gx * 0.6 - gy * 0.6 + 1.0) / np.sqrt(gx * gx + gy * gy + 1), 0, 1.3) / 1.3
    level = (h - h.min()) / (h.max() - h.min())
    sand = np.array([226, 196, 146]) / 255
    pale = np.array([240, 222, 186]) / 255
    rock = np.array([160, 120, 88]) / 255
    colour = np.where((materials == ROCK)[..., None], rock, np.where((materials == PALE)[..., None], pale, sand))
    rgb = colour * (0.35 + 0.65 * light[..., None]) * (0.75 + 0.25 * level[..., None])
    b = np.zeros((N, N), dtype=bool)
    b[:-1, :-1] = blocked
    hatch = ((np.add.outer(np.arange(N), np.arange(N)) // 3) % 3 == 0) & b
    rgb[hatch] = rgb[hatch] * 0.5 + np.array([0.75, 0.1, 0.1]) * 0.5
    picture = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).resize((1000, 1000), Image.LANCZOS)
    draw = ImageDraw.Draw(picture)
    try:
        font = ImageFont.truetype("segoeuib.ttf", 15)
    except OSError:
        font = ImageFont.load_default()
    for text, (x, y) in [("Pod", POD), ("Friedhof", (GRAVEYARD[0], GRAVEYARD[1])), ("Canyon", (268, 335)),
                         ("Grabkammer", CAVE), ("Krater", (CRATER[0], CRATER[1])), ("Tafelberg", (860, 545)),
                         ("Tagebau", (PIT[0], PIT[1])), ("Abstieg", (722, 425)), ("Hüllenstück", HULL), ("Hochland", (130, 200))]:
        draw.text((x, y), text, fill=(20, 20, 20), font=font, anchor="mm", stroke_width=2, stroke_fill=(255, 255, 255))
    draw.text((10, 978), f"{NAME}: {SIZE:g} m, Höhen {h.min():.0f} bis {h.max():.0f} m, rot schraffiert: nicht befahrbar",
              fill=(20, 20, 20), font=font, stroke_width=2, stroke_fill=(255, 255, 255))
    target = REPO / "docs" / "story" / "akt1-hoehen.png"
    picture.save(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", help="a grey heightmap picture under the places (white high)")
    parser.add_argument("--base-metres", type=float, default=30.0, help="the base picture's range in metres")
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    heights, kinds = make(args.base, args.base_metres, args.seed)
    rects, blocked_cells = write(heights, kinds)
    scenario(heights)
    shown = preview(heights, kinds, blocked_cells)
    print(f"{OUT}: {N}x{N} heights from {heights.min():.1f} to {heights.max():.1f} m, {len(rects)} obstacles; preview {shown}")
