---
name: hd-selbstbau
description: Eine HD-Maschine von Machines selbst in Blender bauen und selbst texturieren, ohne Meshy oder Tripo (so entstand der Commander 5 am 2026-12-22). Lesen, bevor eine Maschine oder ein Teil von Hand mit dem Baukasten gebaut, bemalt, mit Schatten versehen oder nachgebessert wird. Für generierte Modelle gilt hd-ueberholung.
---

# HD-Maschine selbst bauen und texturieren

Der Nutzer am 2026-12-22 zum Commander 5: „Ich finde dieses Vorgehen jetzt super.“ Das Netz ist aus Platten geschrieben,
die Texturen rechnet der Baukasten, es wird nichts generiert.

**Zuerst `hd-ueberholung` lesen.** Von dort gelten weiter: bewegliche Teile und Drehpunkte, Augenkasten übernehmen,
Ketten, erst Rot, höchstens 8000 Dreiecke, keine Hydraulik, nichts schwebt, Rassen, Commit nur auf sein Wort. Hier steht,
was beim Selbstbau anders ist. **Anders ist vor allem der Lack:** nicht durchgehend matt, sondern halb glänzend mit
blankem dunklem Metall.

## Wann dieser Weg

- Gut für kantige Maschinen aus Platten und Kästen: Commander, Resource Carrier, APC, Düsenkästen. Dreiecke sparsam
  (Commander 5: 5422 statt 7086), Teile sauber getrennt, jede Änderung ist eine Zeile, eine neue Farbe kostet keine Credits.
- Nicht erprobt ist die eigene Textur an stark gerundeten oder organischen Formen.
- Eine Maschine ganz auf einem Weg bauen. Fertige HD-Teile (Augenkasten, Waffen) dürfen bleiben.

## Vorlagen

1. **Das Original gibt Form und Farbe vor.** Eckpunkte und Drehpunkte aus dem Rig des Originals ablesen, Bilder aus
   dem Studio in beiden Fassungen (`Original`, `Overhauled`) danebenlegen. Welche Hälfte gelb ist, wo Schwarz sitzt, wo
   Flamme, Gitter und Lampen sitzen, bleibt wie dort. Farbtöne im Bild messen, nicht schätzen.
2. **Die freigegebene Gemini-Zeichnung** zeigt, wie Platten und Fugen aussehen könnten.
3. **Ein vorhandenes Meshy-Modell ist nur Messlatte:** Größe, Dreieckszahl und wie Metall im Spiel wirkt. Beim Commander 5
   waren die grauen Teile der Pulskanone das Vorbild fürs Metall. Form und Netz nicht davon abnehmen.

## Werkzeuge

Alles liegt in `renders/hd-parts/rad/`, eine Maschine in `renders/hd-parts/<ordner>/bau/modell.py`. Skripte und die
beiden Commander-5-Dateien sind im Git, gebackene Karten, Bilder und Probemodelle nicht: Auf einem anderen Rechner zuerst
neu bauen. `c5_probe.sh` braucht dort `c5rumpf/hd-jetzt.json`, eine Kopie des committeten roten Commander 5. Pfade sind auf
`C:/Projekte/machines` und Blender 5.2 fest.

| Datei | Aufgabe |
|---|---|
| `baukasten.py` | `Kit` (Netz, Abwicklung, Backen) und `paint()` (Texturen) |
| `teile.py`, `teile_mehr.py` | Gitter, Lamellen, Lampen, Lüfter, zweiteilige Klappen `flap2`, Klingen, gebogene Umrisse `curve` |
| `modell.sh <größe> <ordner>` | baut und backt, 1024 zum Probieren, 2048 am Ende |
| `einbau.py <ID> <knoten>=<ordner/bau/teil>:<textur>[:flip][:glow]` | setzt die Teile auf den Rig, schreibt in `classic/built/models/red` |
| `weit_ao.py` | weiche Schatten je Teil |
| `studio.sh <TYP> <präfix> <LOOK> <az_el>…` | Bilder aus dem Studio nach `rad/bild/` |
| `vergleich.py`, `nahbild.py` | beschriftete Vergleiche und Ausschnitte |

Vorbilder: `c5rumpf/bau/modell.py` und `c5duese/bau/modell.py`, der Lack dazu in `c5_farbe.py`, der ganze Lauf in
`c5_lauf.sh`, `c5_probe.sh` und `c5_alles.sh`. Diese vier sind fest auf den Commander 5 geschrieben: für eine neue Maschine
kopieren und Namen anpassen. Die einmaligen Umbau-Skripte (`c5_zwei`, `c5_farben`, `c5_flammen`, `c5_metall`, `c5_metall2`,
`c5_klappen`) nicht noch einmal laufen lassen. `c5_alles.sh` kostet 20 Meshy-Credits, weil es auch die Meshy-Fassung erneuert.

Achsen: Meter im Raum des Knotens, x vorn, y rechts, z oben, linkshändig.

## Form

- **Wenige große Platten.** Zu kleinteilig war der häufigste Einwand. Benachbarte Flächen mit `Kit.skin` zu einer
  gefalteten Platte verbinden, Fugen schmal halten (`inset` um .012 bis .022). Am Kopf: ein durchgehendes Band von der
  Stirn zum Nacken und je Viertel eine große Platte.
- Grundkörper mit `solid`, `loft` oder `hull` in Schwarz, darauf die farbigen Platten mit `skin`, `plate` und `panel`.
- Kleines (Schrauben, Lampen, Flammen) mit `low=False`: Es kommt nur in Normal- und Farbkarte und kostet keine Dreiecke.
  Was die Silhouette ändert (Lamellen, Klappen, Gitterringe), bleibt im Spielnetz.
- **Klappen zweiteilig**: oben dunkle Metallplatte mit Schrauben, abgesetzt darunter das Streifenfeld (`flap2`).
- Flammen und Bögen mit `curve`. Eckige Flammen sahen aus wie Ahornblätter.
- Symmetrisches mit `group(mirror=True)`, ein Zwillingsteil mit `:flip`.
- Leuchtende Kerne von Waffen füllen ihren Rahmen fast aus.

## Lack

Mit `paint(name, out, **FINISH)`. Ausgangspunkt ist der freigegebene `FINISH` in `c5_farbe.py`, je Maschine nur Farbtöne anpassen.

- **Das Spiel nimmt die Rauheit mal 1,7** und dämpft die Spiegelung (`ClassicAssets.MeshyRoughness`). Metall wirkt matt, wenn
  die Karte „richtig“ aussieht. Freigegebener Bereich nach „zu matt“ und danach „zu krass, halbieren“: dunkles Metall
  Rauheit .29 und Metall .72, Stahl .21/.85, Lack .35 bis .39/.10 bis .15.
- **Schwarz ist blankes, dunkles, abgenutztes Metall**, kein schwarzer Lack: Grundfarbe um .35, helle Schlieren schwach.
- **Kanten** deutlich und unregelmäßig blank gescheuert (`rim=.9`), Schrauben und Gitterringe heller Stahl.
- **Gelb warm**: (.93, .655, .235), am Original gemessen. Ein reineres Gelb wirkt zitronig.
- **Lampen** dunkel grundieren und über die Emissionskarte leuchten lassen, Energie um 2. Hell grundiert oder zu stark
  werden sie blass und sehen aus, als leuchteten sie nicht.
- Kein Emblem aufkleben. Es wird ganz am Ende aufgesprüht, dafür eine ruhige Fläche frei lassen.

## Schatten einbacken

- Fein (Fugen, Schrauben, etwa 40 cm) macht `Kit.run` selbst. Weich (1,5 m) macht
  `weit_ao.py -- <modell.json> 1.5 <ordner>:<textteil>=<knoten,knoten>…`, wobei der Textteil im Texturnamen vorkommen muss.
- **Jedes bewegliche Teil nur mit sich selbst**, nie an der zusammengesetzten Maschine (Nutzer 2026-12-22): Teile drehen
  sich, und in Wired werden Maschinen aus fremden Teilen kombiniert.
- Der Schatten gehört in die Farbe, weil das Spiel den Schattenkanal der ORM-Karte bei diesen Modellen nicht liest.
- Er hängt an der Abwicklung. Nach jedem Neubau des Netzes neu backen und neu malen; `Kit.run` löscht den alten deshalb.

## Ablauf

1. Original vermessen, Farben messen, Wiederverwendbares sammeln (Augenkasten, Waffen, Geschwister).
2. `modell.py` schreiben, mit 1024 bauen, `sicht.png` ansehen, nachbessern.
3. Mit 2048 bauen, `einbau.py`. Steht schon ein committetes Modell da, die Probe in eine eigene JSON legen und das alte
   Modell danach zurücksetzen (Muster `c5_probe.sh`).
4. `weit_ao.py`, neu malen, wieder einbauen.
5. Studio aus fünf Richtungen (35_25, 0_0, 215_20, 90_0, 180_0), null `ERROR`-Zeilen, dazu Ausschnitte aus der Nähe.
   Fehler sieht man erst dort: Lichtpunkte über Gittern, Kerben, Flecken.
6. Dem Nutzer einen Vergleich „Original | vorher | jetzt“ schicken. Was er zur Oberfläche sagt, geht über `FINISH` ohne
   Neubau, etwa eine Minute je Runde.
7. Rassen wie in `hd-ueberholung`. Handgebaute Texturen brauchen dafür eine Maske in `tools/tripo-hd/style/keep/<textur>.png`
   (`rad/bleibt.py`), damit Warnstreifen und Lampen ihre Farbe behalten.
8. Ehrlich sagen, was nicht geprüft ist: Gefecht, Bewegung, Wired.

## Wenn doch Meshy texturieren soll

`meshy.sh <ordner> - "" -neu` (10 Credits je Teil) mit vier Ansichten des Originals, vorher mit `spiegeln.py` gespiegelt, weil Meshy das
linkshändige Netz seitenverkehrt sieht. Danach `rein.py`. Meshys Farben nicht mit den eigenen mischen: Das Ergebnis war von
der eigenen Textur kaum zu unterscheiden.
