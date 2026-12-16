#!/usr/bin/env python3
"""
Writes the old bunker under the graveyard (docs/STORY.md, Akt 1 im Detail, "Der Bunker"): its deck
data/planets/bunker/bunker.deck from the rooms below, and the planet's flat tiles (.psf) and dark light (.env), as
grabkammer.py does for the tomb. Then `node tools/deck/deck.mjs data/planets/bunker/bunker.deck` makes the greybox (.csp),
the scenario (data/maps/bunker.scn) and the pictures in docs/story/deck. Edit this file, not the deck.

The lift lets the trio out in the south-west; the entrance hall with the flame tower; a passage to the east, held by two
old Grunts; the hall with the Gatling tower and two more; behind it, to the north, three chambers whose doors open once the
hall is taken: the flight recorder, a weapon, BMU.
Metres, x east, y north, from the south-west corner; the deck's scale 2 like the prologue's.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
NAME = "bunker"
WIDTH, DEPTH = 272, 192
# The rooms' height; twice the size it was first, like everything here (user 2026-12-16: "die ganze bunker map kann doppelt
# so groß sein, einfach skalieren"). What has a real size kept it: the cover's height, the furniture, the reach of the guns.
HEIGHT = 16

# Open floor, [x0, x1) x [y0, y1), with each room's name (the deck's ZONES, tag room).
ROOMS = [
    ("lift", "Aufzug", 24, 48, 12, 36),
    ("vorraum", "Vorraum", 12, 92, 36, 96),
    ("gang", "Gang", 92, 152, 56, 80),
    ("halle", "Halle", 152, 252, 40, 140),
    ("kammer_a", "Archiv", 156, 180, 142, 174),
    ("kammer_b", "Waffenkammer", 190, 214, 142, 174),
    ("kammer_c", "Lager", 224, 248, 142, 174),
]

# Cells set on top of the floor: door slots (a letter across a way) and pillars (wall, up to the ceiling).
DOORS = [
    # letter, name, kind, state, x0, x1, y0, y1
    ("A", "archiv", "blast", "locked", 160, 176, 140, 142),
    ("B", "waffen", "blast", "locked", 194, 210, 140, 142),
    ("C", "lager", "blast", "locked", 228, 244, 140, 142),
]
PILLARS = [(176, 184, 72, 80), (176, 184, 104, 112), (220, 228, 72, 80)]
# Low cover, 2 m.
COVER = [(44, 56, 60, 66), (68, 74, 44, 56), (112, 120, 56, 62), (132, 140, 74, 80), (168, 174, 52, 64), (196, 208, 88, 94), (236, 242, 56, 68),
         # The chambers' furniture: the archive's console, the armoury's rack, the store's crates.
         (166, 170, 172, 174), (200, 204, 172, 174), (234, 238, 172, 174), (224, 226, 152, 156), (246, 248, 160, 164), (224, 226, 162, 166),
         # The generator by the lift, against the entrance hall's west wall.
         (12, 16, 42, 46)]

MARKERS = [
    # name, x, y, angle, tags
    ("spawn_l7", 36, 28, 90, "hero"),
    ("spawn_ike", 31, 19, 90, "hero"),
    ("spawn_bob", 41, 19, 90, "hero"),
    # The lift back up.
    ("exit", 36, 15, 270, "exit"),
    # The generator, fed with BMU for light.
    ("generator", 18, 44, 180, "engine"),
    # The towers, and the old Grunts in the passage and the hall. The flame reaches 18 m: its tower stands before the passage's
    # mouth and covers all of it (who drives by fast at its edge still slips through).
    ("flame", 82, 68, 180, "tower"),
    ("gatling", 224, 116, 225, "tower"),
    ("grunt_a", 124, 68, 180, "enemy"),
    ("grunt_b", 142, 68, 180, "enemy"),
    ("grunt_c", 196, 68, 180, "enemy"),
    ("grunt_d", 200, 120, 225, "enemy"),
    # What lies in the chambers.
    ("recorder", 168, 170, 90, "find console"),
    ("weapon", 202, 170, 90, "find shelf holds=auto_cannon"),
    ("cache", 236, 170, 90, "find"),
]

LIGHTS = [
    ("lamps_lift", "lift", "on"),
    ("glow_vorraum", "vorraum", "emergency"),
    ("glow_gang", "gang", "emergency"),
    ("glow_halle", "halle", "emergency"),
    ("lamps_a", "kammer_a", "emergency"),
    ("lamps_b", "kammer_b", "emergency"),
    ("lamps_c", "kammer_c", "emergency"),
]


def grid():
    cells = [["#"] * WIDTH for _ in range(DEPTH)]

    def fill(x0, x1, y0, y1, c):
        for y in range(y0, y1):
            for x in range(x0, x1):
                cells[y][x] = c

    for _, _, x0, x1, y0, y1 in ROOMS:
        fill(x0, x1, y0, y1, ".")
    for x0, x1, y0, y1 in PILLARS:
        fill(x0, x1, y0, y1, "#")
    for x0, x1, y0, y1 in COVER:
        fill(x0, x1, y0, y1, "c")
    for letter, _, _, _, x0, x1, y0, y1 in DOORS:
        fill(x0, x1, y0, y1, letter)
    # The first row is the north edge.
    return ["".join(row) for row in reversed(cells)]


def deck():
    lines = [
        "// The old bunker under the graveyard (docs/STORY.md, Akt 1 im Detail, \"Der Bunker\"): written by tools/deck/bunker.py;",
        "// edit that, not this. One plane, 1 m a character, x east, y north; the first row of the grid is the north edge.",
        "// Legend as data/planets/prolog/prolog.deck: # wall  . floor  c cover (2 m)  A-Z door slot.",
        "",
        f"DECK {NAME} {WIDTH} {DEPTH} 2",
        "GRID",
        *grid(),
        "ENDGRID",
        "",
        "DOORS",
        *(f"{letter} {name} {kind} {state}" for letter, name, kind, state, *_ in DOORS),
        "ENDDOORS",
        "",
        "MARKERS",
        *(f"{name} {x} {y} {angle} {tags}" for name, x, y, angle, tags in MARKERS),
        "ENDMARKERS",
        "",
        "PROPS",
        "ENDPROPS",
        "",
        "ZONES",
        *(f"{name} {x0} {y0} {x1} {y1} room height={HEIGHT} title={title.replace(' ', '_')}" for name, title, x0, x1, y0, y1 in ROOMS),
        "ENDZONES",
        "",
        "LIGHTS",
        *(f"{name} {zone} {state}" for name, zone, state in LIGHTS),
        "ENDLIGHTS",
        "",
        "CAMS",
        "ENDCAMS",
        "",
        "RAILS",
        "ENDRAILS",
        "",
    ]
    return "\n".join(lines)


def psf():
    tile = 8
    tiles_x, tiles_y = WIDTH // tile, DEPTH // tile
    lines = [f"PLANET_SIZE {tiles_x} {tiles_y}", f"TILE_SIZE {tile}", "TILE_CELLS 2 2", f"TILE_BOUNDS -{tile // 2} -{tile // 2} {tile // 2} {tile // 2}",
             "BACKGROUND_FILE none", "", f"// The bunker: flat, every tile at height 0 ({WIDTH} x {DEPTH} m). Walls and doors come from {NAME}.deck.", ""]
    for ty in range(tiles_y):
        for tx in range(tiles_x):
            lines += [f"// Tile({tx},{ty})", "ROTATION 0", "HEIGHT 0", "TILE lodlack.lod", ""]
    return "\n".join(lines)


def env():
    # The prologue's dark deck light, as the tomb has it.
    text = (REPO / "data" / "planets" / "prolog" / "prolog.env").read_text("ascii")
    head = "// The old bunker under the graveyard: the prologue's deck light (prolog.env), dark enough that the sim counts it as night;\n" \
           "// the trio's lamps and the emergency lamps light it. Written by tools/deck/bunker.py.\n"
    body = text.split("\n", 3)[3] if text.startswith("//") else text
    return head + body


def main():
    folder = REPO / "data" / "planets" / NAME
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{NAME}.deck").write_text(deck(), "ascii")
    (folder / f"{NAME}.psf").write_text(psf(), "ascii")
    (folder / f"{NAME}.env").write_text(env(), "ascii")
    print(f"wrote {folder}: {NAME}.deck, .psf, .env; now: node tools/deck/deck.mjs data/planets/{NAME}/{NAME}.deck")


if __name__ == "__main__":
    main()
