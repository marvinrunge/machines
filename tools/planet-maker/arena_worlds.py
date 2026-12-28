"""
The arena on other planets (user 2026-12-28: "Arena in mehreren Variationen: Gracko, Mond, Wüste wie in der Story"). The ground is
arena.py's to the metre, with the same cover and the same places, so a match is played alike on all of them; what differs is
the pictures on the ground, what stands on it, the sky and the light. None of them has water: the lake is a dry bed.

    python tools/planet-maker/arena_worlds.py

writes data/planets/<planet>/ and data/maps/<planet>.scn and .arena.json. The game knows the planets by name: their materials
(TerrainMaterials), stones and plants (Scenery), sky (PlanetLook, PhotoSky, AlienSky), weather and colours. Like the
arena's, the sun hardly moves and stands square to the line between the bases.
"""
import json

import numpy as np

import arena as base

SUN = """colour table:	"sun colours"
{{
	0	{colour}
}}

colour table:	"sun directional"
{{
	0	{light}
}}

colour table:	"sun ambient"
{{
	0	{ambient}
}}

orbit:		"sun orbit"
{{
	min elevation:	{low}
	max elevation:	{high}
	radius:		80000
	set heading:	90
	start time:	0
	period:		288000
}}

satellite: "sun"
{{
	mesh colour table:	"sun colours"
	dir colour table:	"sun directional"
	ambient colour table:	"sun ambient"
	orbit:			"sun orbit"
	mesh file:		"models/planet/{sky}/sky/sun.x"
}}

colour table:	"fog colours"
{{
	0	{fog}
}}

fog:
{{
	max visibility:		{seen}
	colour table:		"fog colours"
	controller:		"sun"
}}

"""

MOON = """colour table:	"moon colours"
{{
	0	(0.9, 0.7, 0.4, 1.0)
}}

orbit:		"moon orbit"
{{
	min elevation:	{at}
	max elevation:	{at}
	radius:		80000
	set heading:	250
	start time:	0
	period:		288000
}}

satellite: "zmoon"
{{
	mesh colour table:	"moon colours"
	orbit:			"moon orbit"
	mesh file:		"models/planet/{sky}/sky/moon.x"
}}

"""


def dome(mesh, bands):
    """The sky's colours at some heights above the horizon."""
    text = "".join(f'colour table:	"sky colours {at:02d}"\n{{\n	0	{colour}\n}}\n\n' for at, colour in bands)
    return text + f'dynamic sky:\n{{\n	mesh file:		"models/planet/{mesh}"\n	controller:		"sun"\n' + "".join(
        f'	colour table @ {at:2d}:	"sky colours {at:02d}"\n' for at, _ in bands) + "}\n"


# What each planet takes: whose sky and pictures, its light, which picture lies where arena.py has grass, gravel, sand and
# rock (OwnGrounds in ClassicAssets.OwnPlanets.cs), and what stands where the arena has palms: names, their share of the
# palms' places, and the least distance between two.
WORLDS = {
    "arena_gracko": {
        "sky": "gracko", "kinds": (0, 1, 2, 3), "instead": (("spike2", 0.5), ("spike", 0.5)), "share": 0.3,
        "env": SUN.format(sky="gracko", colour="(0.80, 0.55, 0.45)", light="(0.84, 0.66, 0.56)", ambient="(0.44, 0.38, 0.40)", low=30, high=32,
                          fog="(0.13, 0.06, 0.04, 0.75)", seen=900)
        + MOON.format(sky="gracko", at=11)
        + dome("gracko/sky/sky04.x", ((0, "(0.50, 0.45, 0.45)"), (1, "(0.50, 0.45, 0.45)"), (3, "(0.00, 0.00, 0.00)"))),
    },
    "arena_moon": {
        "sky": "m_moon", "kinds": (0, 1, 2, 3), "instead": (("rok4", 0.65), ("spike", 0.2), ("spike2", 0.15)), "share": 0.3,
        "env": SUN.format(sky="m_moon", colour="(0.80, 0.85, 0.85)", light="(0.60, 0.68, 0.86)", ambient="(0.37, 0.42, 0.55)", low=30, high=32,
                          fog="(0.02, 0.05, 0.05, 0.4)", seen=1600)
        + MOON.format(sky="m_moon", at=14)
        + dome("m_moon/sky/sky01.x", ((0, "(0.05, 0.06, 0.08)"), (1, "(0.10, 0.11, 0.14)"), (3, "(0.10, 0.11, 0.14)"))),
    },
    # As the story's crash planet (data/planets/wrackoede) with its sun low: its dusty air, its two suns, its giant and moons.
    "arena_desert": {
        "sky": "daynight", "kinds": (0, 1, 0, 2), "instead": (("baob", 1.0),), "share": 0.22,
        "env": SUN.format(sky="daynight", colour="(1.00, 0.70, 0.40)", light="(0.90, 0.60, 0.40)", ambient="(0.31, 0.26, 0.29)", low=20, high=22,
                          fog="(0.30, 0.19, 0.13)", seen=1000)
        + dome("daynight/sky/sky04.x", ((0, "(0.55, 0.36, 0.25)"), (20, "(0.16, 0.18, 0.27)"))),
    },
}


def planted(world):
    """In the palms' place: fewer, and each planet's own."""
    palms = base.palms
    names = [name for name, _ in world["instead"]]
    shares = np.array([share for _, share in world["instead"]])

    def instead(x, y, d, h):
        rng = np.random.default_rng(base.SEED + 11)
        return [(names[int(rng.choice(len(names), p=shares / shares.sum()))], px, py, turn)
                for _, px, py, turn in palms(x, y, d, h) if rng.random() < world["share"]]
    return instead


def main():
    x, y, d, h_west = base.make()
    h = base.whole(h_west, True).astype(np.float32)
    blocked = base.whole(base.open_ground(*base.west(base.CELL, 0.5))[0] > 0, False)
    kinds = base.whole(base.ground_kinds(h), False)
    palms, stacks, sights, water = base.palms, base.STACKS, base.SIGHTS, base.WATER
    for name, world in WORLDS.items():
        base.NAME, base.OUT, base.ENVIRONMENT = name, base.REPO / "data" / "planets" / name, "// Made by tools/planet-maker/arena_worlds.py.\n" + world["env"]
        lines = np.array(world["kinds"], dtype=np.uint8)[kinds]
        base.write(h, lines, blocked)
        (base.OUT / "sky.txt").write_text(world["sky"] + "\n", "ascii")
        (base.OUT / "water.txt").unlink()
        # The bed lies dry: the rocks that stood in the lake stand on it as they were, and the old pod half in its ground.
        base.palms = planted(world)
        base.SIGHTS = [(n, px, py, base.height_at(h, px, py) - 4 - max(base.height_at(h, px, py), water) if n.startswith("pod_drop") else lift, turn)
                       for n, px, py, lift, turn in sights]
        text = base.scenario(x, y, d, h_west, h).replace("arena.py makes", "arena_worlds.py makes").replace("rocks, wrecks and palms", "rocks, wrecks and what grows there")
        (base.MAPS / f"{name}.scn").write_text(text.replace("(arena.arena.json)", f"({name}.arena.json)"), "ascii")
        (base.MAPS / f"{name}.arena.json").write_text(json.dumps(base.places(), indent=1) + "\n", "ascii")
        base.palms, base.SIGHTS = palms, sights
        print(name, {line: text.count(f"DUMB {line}\n") for line in [n for n, _ in world["instead"]]})


if __name__ == "__main__":
    main()
