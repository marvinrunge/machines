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
WIDTH, DEPTH = 136, 96

# Open floor, [x0, x1) x [y0, y1), with each room's name (the deck's ZONES, tag room).
ROOMS = [
    ("lift", "Aufzug", 12, 24, 6, 18),
    ("vorraum", "Vorraum", 6, 46, 18, 48),
    ("gang", "Gang", 46, 76, 28, 40),
    ("halle", "Halle", 76, 126, 20, 70),
    ("kammer_a", "Archiv", 78, 90, 72, 88),
    ("kammer_b", "Waffenkammer", 95, 107, 72, 88),
    ("kammer_c", "Lager", 112, 124, 72, 88),
]

# Cells set on top of the floor: door slots (a letter across a way) and pillars (h, 8 m high).
DOORS = [
    # letter, name, kind, state, x0, x1, y0, y1
    ("A", "archiv", "blast", "locked", 80, 88, 70, 72),
    ("B", "waffen", "blast", "locked", 97, 105, 70, 72),
    ("C", "lager", "blast", "locked", 114, 122, 70, 72),
]
PILLARS = [(88, 92, 36, 40), (88, 92, 52, 56), (110, 114, 36, 40)]
# Low cover, 2 m.
COVER = [(22, 28, 30, 33), (34, 37, 22, 28), (56, 60, 28, 31), (66, 70, 37, 40), (84, 87, 26, 32), (98, 104, 44, 47), (118, 121, 28, 34),
         # The chambers' furniture: the archive's console, the armoury's rack, the store's crates.
         (82, 86, 86, 88), (99, 103, 86, 88), (116, 120, 86, 88), (112, 114, 76, 80), (122, 124, 80, 84),
         # The generator by the lift, against the entrance hall's west wall.
         (6, 10, 20, 24)]

MARKERS = [
    # name, x, y, angle, tags
    ("spawn_l7", 18, 14, 90, "hero"),
    ("spawn_ike", 15, 9, 90, "hero"),
    ("spawn_bob", 21, 9, 90, "hero"),
    # The lift back up.
    ("exit", 18, 8, 270, "exit"),
    # The generator, fed with BMU for light.
    ("generator", 12, 22, 180, "engine"),
    # The towers, and the old Grunts in the passage and the hall.
    ("flame", 38, 41, 225, "tower"),
    ("gatling", 112, 58, 225, "tower"),
    ("grunt_a", 62, 34, 180, "enemy"),
    ("grunt_b", 72, 34, 180, "enemy"),
    ("grunt_c", 98, 34, 180, "enemy"),
    ("grunt_d", 100, 60, 225, "enemy"),
    # What lies in the chambers.
    ("recorder", 84, 84, 90, "find console"),
    ("weapon", 101, 84, 90, "find shelf holds=auto_cannon"),
    ("cache", 118, 84, 90, "find"),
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
        fill(x0, x1, y0, y1, "h")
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
        "// Legend as data/planets/prolog/prolog.deck: # wall (8 m)  . floor  c cover (2 m)  h high stack (8 m)  A-Z door slot.",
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
        *(f"{name} {x0} {y0} {x1} {y1} room height=8 title={title.replace(' ', '_')}" for name, title, x0, x1, y0, y1 in ROOMS),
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
