#!/usr/bin/env python3
"""
Writes the tomb of the first prototype (docs/STORY.md, Akt 1 im Detail, "Die Grabkammer"): its deck
data/planets/grabkammer/grabkammer.deck from the rooms below, and the planet's flat tiles (.psf) and dark light (.env).
Then `node tools/deck/deck.mjs data/planets/grabkammer/grabkammer.deck` makes the greybox (.csp), the scenario
(data/maps/grabkammer.scn) and the pictures in docs/story/deck. Edit this file, not the deck.

The tomb, from the south (where the blown entrance lets the trio in) to the north:
  the entrance hall; the main corridor with a side passage to each side, each buried (a door blown with a small
  charge) and a side chamber behind it; the hall, with the power room to the east and the inner door to the north (its
  power fed with BMU, then hacked); the guardian's hall with four pillars; the vault behind a second door at its back.
Metres, x east, y north, from the south-west corner; the deck's scale 2 like the prologue's (the sim's size classes need
twice their room), so the ways are 10-12 m and the doors as wide as the ways.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
NAME = "grabkammer"
WIDTH, DEPTH = 160, 152

# Open floor, [x0, x1) x [y0, y1), with each room's name (the deck's ZONES, tag room).
ROOMS = [
    ("eingang", "Eingangshalle", 62, 98, 4, 30),
    ("gang", "Hauptgang", 74, 86, 30, 70),
    ("gang_w", "Seitengang West", 40, 74, 46, 56),
    ("kammer_w", "Seitenkammer West", 14, 40, 36, 66),
    ("gang_o", "Seitengang Ost", 86, 120, 46, 56),
    ("kammer_o", "Seitenkammer Ost", 120, 146, 36, 66),
    ("halle", "Halle", 58, 102, 70, 96),
    ("durchgang", "Durchgang zum Energieraum", 102, 112, 78, 88),
    ("energie", "Energieraum", 112, 142, 70, 96),
    ("waechter", "Halle des Waechters", 48, 112, 98, 130),
    ("gruft", "Gruft", 68, 92, 132, 148),
]

# Cells set on top of the floor: door slots (a letter across a way) and pillars (h, 8 m high).
DOORS = [
    # letter, name, kind, state, x0, x1, y0, y1
    ("W", "rubble_w", "blast", "locked", 64, 66, 46, 56),
    ("O", "rubble_o", "blast", "locked", 94, 96, 46, 56),
    ("I", "inner", "blast", "locked", 74, 86, 96, 98),
    ("V", "vault", "blast", "locked", 76, 84, 130, 132),
]
PILLARS = [(60, 66, 105, 111), (94, 100, 105, 111), (60, 66, 117, 123), (94, 100, 117, 123)]
# Low cover, 2 m: fallen stone and old consoles.
COVER = [(20, 26, 44, 47), (128, 134, 58, 61), (64, 68, 78, 81), (92, 96, 86, 89), (120, 124, 74, 77)]

MARKERS = [
    # name, x, y, angle, tags
    ("spawn_l7", 80, 14, 90, "hero"),
    ("spawn_ike", 72, 11, 90, "hero"),
    ("spawn_bob", 88, 11, 90, "hero"),
    # Where the trio leaves: the blown entrance in the hall's south wall.
    ("exit", 80, 7, 270, "exit"),
    # The side passages' rubble, where a small charge is set (west, east), and what lies in each chamber.
    ("charge_w", 68, 51, 180, "charge"),
    ("charge_o", 92, 51, 0, "charge"),
    ("cache_w", 22, 58, 0, "find"),
    ("lore_w", 30, 40, 0, "find"),
    ("part_o", 138, 50, 0, "find"),
    # The power room's generator, fed with BMU, and the inner door's panel in the hall.
    ("generator", 134, 83, 180, "generator"),
    ("inner_panel", 70, 93, 90, "terminal"),
    # The guardian, asleep in its hall until the inner door opens; the vault's finds.
    ("guardian", 80, 122, 270, "guardian"),
    ("record", 80, 144, 270, "find"),
    ("upgrade", 74, 140, 270, "find"),
    # Prototype 0, the old Locator spider (L-7's bigger chassis), lying on the vault's east side.
    ("spider", 86, 140, 200, "find"),
    # The workshop (Workshop.cs): the prologue's repair station in the guardian's hall, west of the vault's door; it opens the hangar.
    ("workshop", 53, 126, 0, "repair"),
]

LIGHTS = [
    # The tomb is dark; only the generator's room and the vault keep a faint red glow until the power comes back.
    ("lamps_halle", "halle", "off"),
    ("lamps_waechter", "waechter", "off"),
    ("glow_energie", "energie", "emergency"),
    ("glow_gruft", "gruft", "emergency"),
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
        "// The tomb of the first prototype (docs/STORY.md, Akt 1 im Detail, \"Die Grabkammer\"): written by tools/deck/grabkammer.py;",
        "// edit that, not this. One plane, 1 m a character, x east, y north; the first row of the grid is the north edge.",
        "// Legend as data/planets/prolog/prolog.deck: # wall (8 m)  . floor  c cover (2 m)  h high stack (8 m)  A-Z door slot.",
        "// The walls are placeholders: the rusty style of the original's \"control\" planet comes later, as wall pieces.",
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
             "BACKGROUND_FILE none", "", f"// The tomb: flat, every tile at height 0 ({WIDTH} x {DEPTH} m). Walls and doors come from {NAME}.deck.", ""]
    for ty in range(tiles_y):
        for tx in range(tiles_x):
            lines += [f"// Tile({tx},{ty})", "ROTATION 0", "HEIGHT 0", "TILE lodlack.lod", ""]
    return "\n".join(lines)


def env():
    # The prologue's dark deck light, warmer: rust and old copper under a dead sky.
    text = (REPO / "data" / "planets" / "prolog" / "prolog.env").read_text("ascii")
    head = "// The tomb of the first prototype: the prologue's deck light (prolog.env), dark enough that the sim counts it as night;\n" \
           "// the trio's lamps and the generator's glow light it. Written by tools/deck/grabkammer.py.\n"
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
