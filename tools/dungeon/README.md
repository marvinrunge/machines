# Dungeon-Baukasten

Raster-Editor für Innenlevel (Bunker, Grabkammer, spätere Dungeons): Gänge, Räume, mehrere Ebenen mit Rampen, Türen,
Geheimwände, Auslöser, Türme, Gegner, Questpunkte. Dazu eine Prüfung (ist alles erreichbar?), ein Probelauf im Dunkeln und
eine 3D-Ansicht. Wunsch vom 2026-12-17, wiederverwendbar für jedes weitere Level.

- `index.html` ist die ganze Seite. Veröffentlicht als privates Artifact; die Dungeons liegen dort in der Datenbank,
  Sammlung `dungeons`, ein Dokument je Dungeon. Ohne Datenbank speichert die Seite im Browser.
- `examples.mjs` schreibt die beiden ersten Dungeons nach `examples/`: den Bunker, wie er heute im Spiel ist, und ein
  Beispiel mit Gängen. Der Stand in der Datenbank gehört dem Spieler, nicht überschreiben.

## Format (v 1)

`{ name, cols, rows, cell, height, drop, floors: [{ name, rows: ["##..#"] }], items: [...], note }`

- `cell` Meter je Kästchen, `height` Raumhöhe, `drop` Höhe von Ebene zu Ebene. `floors[0]` liegt oben. `base` (sonst 0) ist der
  Index von „Ebene 0“: Ebenen darüber stehen davor.
- Zeile 0 ist der Nordrand, x nach Osten. `#` Fels, `.` Boden.
- Objekt: `id`, `k` Art (Tabelle `KINDS`), `f` Ebene, `x`, `y`, bei Flächen `w`, `h`, dazu `name`, `note`.
  - `a`: Blickrichtung in Grad, 0 Ost, 90 Nord. Bei Rampen die Richtung bergab: 0 Ost, 1 Süd, 2 West, 3 Nord.
    Eine Rampe liegt auf `f` und `f + 1` zugleich.
  - `to`: was es auslöst. Auslöser beim Betreten (`wait` Sekunden später), Questpunkte beim Benutzen, Gegner, wenn sie
    besiegt sind. Wände und Türen öffnen sich, Gegner wachen auf; ein Gegner ohne Auslöser greift an, sobald er sieht.
  - `act`: je Ziel `open` oder `shut`. Fehlt es, schließt die Verbindung eine Tür, die offen steht (`d: open`; nicht bei Gegnern), und öffnet
    alles andere. Geschlossen heißt zu, bis ein anderer Auslöser öffnet. `again`: Auslöser gilt bei jedem Betreten.
  - `d` bei Türen: `auto`, `shot`, `locked`, `open`. `all`: alle Auslöser zusammen nötig.
  - `reach`: Reichweite in Metern, wenn sie von der Art abweicht.

## Ins Spiel

`to-deck.mjs` macht aus einer Zeichnung ein Deck des Spiels (`data/planets/<name>`), `tools/deck/deck.mjs` daraus Karte und
Szenario. Jedes Level hat ein kleines Skript und seine Zeichnung in `levels/`; beim Bunker:

    node tools/dungeon/bunker.mjs
    node tools/deck/deck.mjs data/planets/bunker/bunker.deck

- **Ebenen:** Ein Deck ist ein einziger Grundriss. Liegt in der Zeichnung etwas übereinander, bricht `to-deck.mjs` ab und nennt
  die Felder; das Skript des Levels schiebt sie dann auseinander (`Plan.move`, `mirror`, `dig`, `fill`, `ramp`). Die Höhen
  stehen im Abschnitt `GROUND` des Decks, Simulation und Ansicht folgen ihnen.
- **Ablauf:** Türen, Geheimwände, Auslöser, Hebel, Konsolen und Gegner stehen als Tags im Deck, `Dungeon.cs` spielt sie ab.
  Funde, Licht und Texte gehören dem Level (`Bunker.cs`).
- **Werkstatt** (Art `workshop`): die Reparaturstation aus dem Prolog. Benutzen öffnet den Hangar; anlegen geht nur in 14 m
  Umkreis (`Machines.Sim.Story.Workshop`). Wunsch vom 2026-12-18.
- **Breite:** Wo nur ein Feld (4 m) frei ist, passen L-7 und alte Grunts durch, Ike und Bob nicht (Raum-Tag `nogrunt`).
- **Decke:** 16 m, in Gängen bis 8 m Breite 8 m.
- Zwei gleiche Dinge auf einem Feld: Das ohne Verbindung fällt weg.

## Aus dem Spiel

`from-deck.mjs` macht es umgekehrt: aus einem Deck des Spiels eine Zeichnung, um ein Level anzusehen, das nicht im Editor
gezeichnet wurde (Wunsch vom 2026-12-18). Räume, Wände, Pfeiler, Türen, Deckung, Marker und Notlampen kommen mit; was das
Skript des Levels mit ihnen macht, nur so weit `HINTS` es sagt. `examples/grabkammer.json` ist die Grabkammer, in der
Datenbank als `grabkammer-spiel`.

    node tools/dungeon/from-deck.mjs data/planets/grabkammer/grabkammer.deck tools/dungeon/examples/grabkammer.json
