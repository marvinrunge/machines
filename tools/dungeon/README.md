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

Noch kein Umwandler. Eine Ebene passt auf das Deck-Format (`tools/deck/deck.mjs`): Türen, Marker und Zonen gibt es dort, eine
Geheimwand wäre eine Tür, die `OpenDoors` öffnet. Mehrere Ebenen und Rampen kann ein Deck nicht, es ist eine einzige
ebene Fläche; dafür müssen Simulation und Ansicht erst erweitert werden.
