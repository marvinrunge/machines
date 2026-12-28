# Plan: neue Icons, farblos erzeugt und im Spiel eingefärbt

Wunsch des Nutzers vom 2026-12-23: „Können wir auch die unit icons neu generieren? Am besten auch farblos und dann
dynamisch einfärben wenn möglich. Mache erstmal einen plan wie man das lösen kann.“ Stand 2026-12-23: Schritt 1 (Probe) gebaut,
`UnitIcons.cs` und `UnitIconStudio.cs`, Bögen in `renders/concepts/icons`; der Nutzer wählt den Blickwinkel A oder B.

## Heute

- 54 Maschinen- und 36 Gebäudebilder mit 38×38 Pixeln, je einmal für Rot, Blau, Grün und Gelb gemalt. Sie kommen aus der
  Spielkopie (`gui/machines`, `gui/construc`) über `ClassicPanel.MachineBitmap` und `DrawBitmap`.
- Dazu 18 + 13 kleinere Navigatorbilder (24×23) und 53 Bilder für das Radar der Ich-Ansicht (`Radar.cs`).
- Neue Maschinen (Colossus, Widow, Marshal …) haben keines. Dort steht nur Text wie „BAL5“.
- Der Wired-Hangar fotografiert seine Bilder schon selbst (`HangarIcons.cs`), aber je Rasse und bei jedem Spielstart neu.

## Lösung: Fotos der HD-Modelle, nach Farbanteilen zerlegt

Der Lack-Shader weiß an jeder Stelle, was Hauptfarbe, Zweitfarbe, Metall oder Energie ist. Licht addiert sich. Deshalb
lässt sich jedes Foto in Anteile zerlegen und später mit beliebigen Farben wieder zusammensetzen.

Je Einheit entstehen zwei PNG mit 256×256 (reicht auch für 4K, dort sind es rund 170 Pixel):

| Datei | R | G | B | A |
|---|---|---|---|---|
| `<id>-farbe.png` | Licht auf Hauptfarbe | Licht auf Zweitfarbe | Licht auf Metall | Energieleuchten |
| `<id>-fest.png` | Rest in festen Farben: Glanz, Schmutz, Reifen, Augen, Warnstreifen, Waffenleuchten (RGB) | | | Umriss |

Im Spiel rechnet ein kleiner 2D-Shader:
`Haupt × R + Zweit × G + Metall × B + Energie × A + Rest`. Die Farben kommen aus `LackShader.Presets`, also auch aus
`classic/built/race-colours.json`. Eine geänderte Rassenfarbe oder später eine freie Spielerfarbe wirkt sofort und
braucht kein neues Bild.

Zu beachten:
- Die Aufnahme braucht lineare Farben ohne Tonwertkurve. Die Kurve kommt erst nach dem Mischen, sonst stimmen die Farben nicht.
- Der Lack mischt je Farbe drei Töne (dunkel, Grund, hell). Mit einem Anteil je Farbe ist das eine Näherung. Der Test in
  Schritt 1 vergleicht sie mit einem direkten Foto.
- Mipmaps, damit kleine Größen nicht flimmern.

### Verworfen
- **Graubild mit einer Farbe übermalen:** färbt auch Reifen, Metall und Augen, eine Zweitfarbe geht nicht.
- **Fertige Fotos je Rasse:** einfach, aber nicht dynamisch.
- **Gemini malt die Icons:** Form und Waffen weichen vom Modell ab, und saubere Farbmasken liefert es nicht. Gut wäre es
  höchstens für Hintergründe.

## Bildgestaltung

- Alle Einheiten aus derselben Richtung schräg von vorn, dasselbe Licht, eng beschnitten: Kopf und Waffen groß.
- Bewaffnungen müssen sich bei 38 Pixeln unterscheiden lassen. Je Einheit darf die Kamera deshalb abweichen
  (kleine Liste mit Drehung, Höhe, Ausschnitt).
- Dünne dunkle Kontur und Randlicht, sonst verschwinden die schwarzen Teile auf dunklem Grund.
- Hintergrund getrennt vom Bild und je Gruppe anders (Kampf, Verwaltung, Technik, Gebäude), wie es die alten Bilder mit
  Orange und Nachtblau andeuten. Er gehört zum Entwurf der neuen Seitenleiste und bleibt austauschbar.
- Stufe und Waffe als Zeichen im Spiel darübergelegt, nicht ins Bild gemalt.

## Schritte

1. **Probe:** sechs Einheiten (Grunt 1, Reaper 3 mit Plasma, Knight 5, Ballista 4, Commander 5, Colossus), zerlegt und in vier
   Rassen gemischt, neben altem Icon und direktem Foto, in 38, 86 und 171 Pixeln. **Der Nutzer entscheidet über
   Blickwinkel und Stil.**
2. **Aufnahme für alle:** `UnitIcons.cs` mit `MACHINES_ICONS=1` (nur geänderte Modelle) und `=all`, nach dem Muster von
   `MiniMaps.cs`. Ablage `classic/built/icons/`.
3. **Einbau:** Seitenleiste, Bauschlange, Navigator (gleiche Bilder, kleiner), Radar der Ich-Ansicht, Wired-Hangar. Nur im
   HD-Look, Original und Overhauled behalten die alten Bilder. Fehlt ein neues Bild, kommt das alte.
4. **Gebäude und letzte Maschinen:** die Gebäude, Commander 7, Manta, Hummel und Phantom folgen, wenn ihre Modelle fertig
   sind. Bis dahin altes Bild. Ein Modell ohne Lackkarten lässt sich nicht zerlegen.
5. **Prüfung:** jede Einheit in vier Rassen auf einem Bogen, Vergleich mit dem Modell, Lesbarkeit bei 1080p, Ladezeit.

`einspielen.py` nennt bei geänderten Modellen, welche Icons neu aufgenommen werden müssen.

## Stand 2026-12-23

- Der Nutzer wählte „nah dran, aber ein paar random Blickwinkel, am besten ähnlich dem Original“. Je Einheit stehen Drehung, Höhe
  und Ausschnitt in der Tabelle `Looks` in `UnitIconStudio.cs`, abgelesen an den alten Icons.
- 72 Einheiten liegen in `classic/built/icons`, benannt wie die alten Bilder (`agg1bolt`). Einheiten ohne altes Bild folgen
  demselben Namensmuster. Eine Bewaffnung ohne eigenes Icon zeigt das einer anderen Bewaffnung derselben Maschine.
- Neu aufnehmen: Szene `res://scenes/UnitIconStudio.tscn` mit `MACHINES_ICONS=all` oder Teilen der Modellnamen
  (`MACHINES_ICONS=5_BALLISTA`), dazu `MACHINES_ICONS_SHEET=<png>` für einen Bogen neben den alten Icons. Dauert für alle etwa 30 s.
- Im Spiel: `UnitIcons.For(name, race)` mischt ein fertiges Bild je Rasse. Benutzt von der neuen Schublade (`PanelArt.Icon`), der
  alten Seitenleiste (Story, Wired) und dem Radar der Ich-Ansicht. Der Wired-Hangar fotografiert seine Maschinen weiter selbst.
- Offen: Gebäude, Commander 7, Manta, Hummel, Phantom.
- Leuchten (Nutzer: „ein bisschen Bloom“): Die Probebühne nimmt bei ausgeschaltetem Licht auf, was von selbst leuchtet, zeichnet es
  weich und legt es als `-schein.png` daneben (RGB feste Farben, A Energie in Rassenfarbe). `UnitIcons.Mix` addiert es; Stärke
  und Weite stehen in `UnitIcons.Halo`.
