---
name: hd-ueberholung
description: Prinzipien und Ablauf, um eine Maschine von Machines im HD-Look neu zu bauen (Grunt, Reaper, Dozer, L-7 …). Lesen, bevor eine Maschine oder ein Teil davon für classic/built neu gezeichnet, modelliert, eingepasst, umgefärbt oder geprüft wird.
---

# HD-Überholung einer Maschine

Gesammelt am 2026-12-18 aus dem, was beim Grunt 2 und 3, Reaper 2 und 3 und L-7s Spinne funktioniert hat, und aus
den Wünschen des Nutzers. Einzelheiten und Aufrufe stehen in `tools/tripo-hd/README.md` und `UEBERGABE.md`. Dieser
Skill hält fest, **was** gilt und in welcher Reihenfolge. Ein fertiges Modell ist
`classic/built/models/<rasse>/<id>.json` und erscheint im Arbeitsstand sofort im HD-Look und in der Story.

**Zwei Wege zum Modell.** Dieser Skill beschreibt den Weg über Gemini, Meshy und Tripo und die Regeln, die für jede
HD-Maschine gelten. Kantige Maschinen aus Platten und Kästen baut und texturiert Claude selbst in Blender, siehe
`hd-selbstbau` (Nutzer 2026-12-22, Commander 5: „Ich finde dieses Vorgehen jetzt super“). Dort gilt ein eigener Lack:
halb glänzend mit blankem dunklem Metall statt durchgehend matt.

## Die Regeln

1. **Bewegliche Teile bleiben einzelne Teile.** Das neue Modell reitet auf dem alten Rig und seinen Animationen.
   Jedes Teil, das der Rig bewegt (Rumpf, Arme, Klauen, Waffen, Beine, Kettenbleche), muss am Ende als eigener
   Knoten mit dem alten Drehpunkt dastehen. Was sich dreht (die Gatling dreht den ganzen `gun`-Knoten), gehört in
   den drehenden Knoten, was stillsteht in dessen Eltern.
2. **Zuerst schauen, was es schon gibt.** Bevor etwas gezeichnet oder generiert wird:
   - **Augenkasten nie neu zeichnen.** Alle Augenkästen des Spiels haben dieselbe Bauart (Kasten, schwarzes Fenster,
     zwei Antennenblätter), sie unterscheiden sich nur in den Maßen (17 Formen, Studio: `faceplates.png` und
     `faceplates.json`). In HD gibt es sie schon: `aggressor-2-assassin-fplat` (Form E), `aggressor-3-assassin-fplat`
     (F, auch auf dem Grunt 3), `administrator-5-commander-fplat` (O). Einen davon nehmen und auf die Maße des
     Originalkastens bringen (die Antennen als Klingen von `fin_spinners.py`). Die Augen selbst bleiben die des
     Originals. L-7s Spinne trägt so den Kasten des Reaper 2.
   - **Geschwister vergleichen.** Die Stufen einer Maschine teilen oft Teile (Reaper 2 nahm Becken, alle Beine und
     die Gatling vom Reaper 3). Rig und Maße mit der fertigen Stufe vergleichen, bevor etwas Neues entsteht.
   - **Ketten** werden nie generiert, siehe unten.
3. **Ketten: nur die Seitenhülle wird neu.** Das Band läuft und würde generiert zu viele Dreiecke fressen. Für alle
   Kettenmaschinen gleich, wie beim Grunt 2 und 3:
   - Band: `belt_overhauled.py classic <id> 0.1 0.3` (Form der überarbeiteten Kette, Schrittweite 0,3 m, etwa
     600 Dreiecke für beide) und die Plattentextur `tread-plates` (`tread_plates.py`).
   - Seitenhülle: nur ihr Bild wird neu (Seitenansicht des Blechs). `paint_skirts.py` legt es auf das Blech, und
     `sculpt_skirts.py` arbeitet seine Konturen ins Netz ein (Konturen in `style/skirts`). Das Blech darf ein
     kleines Stück kleiner werden, damit etwas mehr Band zu sehen ist.
   - **Es gibt nur drei Kettenbleche im Spiel** (Original-Textur der Knoten l_trs/r_trs, Stand 2026-12-18). Jedes wird
     einmal in HD gebaut und für alle Maschinen damit nur skaliert:
     - `trks1_b`: Grunt 3 (HD fertig: `aggressor-3-grunt-skirts`), Builder 3 (gleich groß), Overseer 2 (x1,12),
       Tech Boy 3 (x0,56).
     - `co256`: Grunt 2, Dozer 1 (x1,75) und Geo Locator 2 (x2,0) haben genau dieselbe Form. Resource Carrier 2 und 5,
       Ballista 4 und Behemoth 5 tragen dieselbe Textur auf anderen Proportionen. Das HD-Blech des Grunt 2
       (`grunt-2-bleche-l_trs`) ist eine alte flache Box und wird durch `skirts-co256` ersetzt.
     - `ktrak1_b`: Knight 3.
     - Fertig seit 2026-12-18: `skirts-co256` und `skirts-ktrak1` (Texturen in classic/meshy/textures, alle Rassen; Felder
       in `style/skirts`). So entstanden: das Originalblech von der Seite (Zelle oben rechts des Kettenbogens von
       `part_sheets.py`) allein an Gemini (`renders/hd-parts/blech-prompt.txt`), die Zeichnung zurück in den Bogen
       (`<maschine>/blech/chosen.png`), `belt_overhauled.py`, `paint_skirts.py`, dann `sculpt_fields.py`: Felder aus
       Polygonen, Rechtecken, Ellipsen und Lamellenreihen mit eigener Höhe, von Hand nach der Zeichnung geschrieben.
       Orange vor dem Umfärben mit `amber_hue.py` auf Gelb schieben, sonst bleibt es in allen Rassen orange.
       Ein fertiges Blech an eine neue Maschine: `belt_overhauled.py`, `paint_skirts.py` mit dem gespeicherten
       `chosen.png` und `sheet-mask.png` des Blechs, `sculpt_fields.py` mit dem Texturnamen. Das Band bekommt
       `tread-plates` statt `tread`.
   - **Das Bild der Maschine ist ohne Ketten**, auch ohne Seitenhülle (Nutzer 2026-12-18: „du hast ja wieder die Ketten
     mitgezeichnet“). Erst nach dem Original zeichnen lassen, dann mit einem zweiten Gemini-Schritt die Kettenboxen
     entfernen (alles andere ausdrücklich behalten), das hielt beim Dozer gut. Die Seitenhülle bekommt ein eigenes
     Bild, nur ihre Seitenansicht. Eine Kettenbox allein als Bogen malt Gemini zum ganzen Kettenfahrzeug aus
     (Dozer, vier Fehlversuche).
4. **Farben: immer zuerst Rot.** Neu gezeichnet und generiert wird nur die rote Rasse. Darin steckt immer
   - **Hauptfarbe Rot** als Panzerung, matt, mit abgenutzten Kanten,
   - **viel Schwarz und dunkles Metall**, ungefähr so viel wie im Original (dort ist etwa die Hälfte schwarz),
   - **Sekundärfarbe Gelb bis Orange** in klar abgegrenzten Flächen, Lampen, Streifen und Markierungen.

   Schwarze Flächen des Originals bleiben schwarz, sein Gelb bleibt als eigene Fläche stehen. „Alles Gelbe wird
   rot“ hat den Reaper zu rot gemacht, und der Nutzer hat danach zweimal „mehr Schwarz und Sekundärfarbe“
   verlangt. Eine Farbänderung braucht kein neues Modell: `repaint_views.py`.
5. **Die anderen drei Rassen** entstehen aus den roten Karten:
   `tools/race-recolour.ps1 -Only <texturordner,…> -Force`, danach `race_built.py classic <ids…>`.
   - Rot wird zur Panzerfarbe der Rasse: Blau, Grün oder Gelb.
   - Das Gelb und Orange der roten Rasse (Farbton 35–62°) wird zur Sekundärfarbe der Rasse: bei Blau und Grün
     Rot, bei Gelb Dunkelblau. Tabelle in `tools/tripo-hd/style/races.txt`.
   - Unverändert bleiben Schwarz, Stahl, Rost, Schmutz, Ocker, die weißen Augen und Warnstreifen (Gelb und Schwarz
     in jeder Rasse).
   - Hält die Umfärbung ein gelbes Teil fälschlich für Warnstreifen (Radscheiben des Grunt 3, Antenne des
     Reaper 2), kommt sein Ordner in `$noStripes` in `race-recolour.ps1`.
   - Hält sie umgekehrt einen gelben Fleck mit Schmutzrand für Streifen (Halsfleck des Builder 3), bekommt der Ordner
     in `$stripeAreas` das Rechteck, in dem die echten Streifen liegen; außerhalb färbt sich Gelb normal um.
   - Orange, das halb im Rotbereich liegt, fleckt bei Gelb. Vorher `amber_hue.py` auf Farbton 43 schieben.
6. **Form und Oberfläche**
   - **Höchstens 8000 Dreiecke** für die ganze Maschine. Grobe Richtwerte: Rumpf 2000–2600, Waffe 1000–1500,
     Bein 900. Verringern mit `reduce_piece.py`. Es verschweißt zuerst die UV-Nähte, sonst sieht das Netz
     „schäbbig“ aus.
   - **Keine Hydraulik:** keine Kolben, Zylinder oder Pumpen, weil der alte Rig sie nicht bewegen kann. Gelenke
     sind schlichte Scharniere, Zapfen oder Hülsen, und nur dort, wo sich Teile wirklich berühren. Ein Gelenk, das
     nach innen zeigen könnte, verschwindet hinter geschlossenen Platten.
   - **Details als Geometrie, nicht aufgemalt:** Platten, Fugen, Lüftungsschlitze und Rippen bekommen echte Form.
     Nur Farbstreifen, Warnstreifen und Embleme sind Farbe. Was im Original rund ist, bleibt rund.
   - **Symmetrische Teile spiegeln**, damit beide Seiten gleich aussehen: `mirror_middle.py` für den Rumpf,
     `mirror_thin.py` für dünne Teile wie Beine. Ein Zwillingsteil (linke Waffe, Bein) ist das gespiegelte andere.
   - **Matt:** Tripos Rauheit glänzt wie nasses Plastik, deshalb `matt_paint.py` auf jedes generierte Teil.
   - **Nichts schwebt:** Teile müssen sich berühren. Die Gatling hing 20 cm vor dem Arm (schon im Original) und
     bekam einen runden Hals in den Arm. Lücken aus mehreren Richtungen prüfen.
   - **Waffen** beginnen bei der Form des Overhauled-Modells (`MACHINES_LOOK=Overhauled`), nicht bei einer
     Gemini-Zeichnung, denn die erfindet Teile. Läufe sind rund, hohl und haben Tiefe; flache Waffen hat der Nutzer
     abgelehnt.
   - **Schmutzig, aber lesbar:** braune und dunkle Flecken, abgeschlagene Kanten mit Metall darunter, keine großen
     abgeriebenen Flächen.
7. **Keine billigen Vorversionen.** Erst zeigen, was man selbst vertreten würde. Bilder aus der Nähe selbst ansehen,
   bevor sie zum Nutzer gehen.
8. **Feinjustieren macht der Nutzer.** Die Lage von Augenkasten und Waffen setzt der Nutzer am Ende selbst, statt
   dass ich lange daran schiebe. Dafür hat der Showroom (`res://scenes/Showroom.tscn`, `tools/showroom.ps1`) einen Editor:
   G an der Maschine, deren HD-Fassung in classic/built liegt; Tab wählt das Teil, Pfeile und Bild↑↓ schieben (aus
   Sicht der Maschine), R schaltet auf Drehen, +/- ändert die Größe, ein l…/r…-Teil nimmt seinen Zwilling gespiegelt
   mit (M aus), Strg+S schreibt es in alle vier Rassen (Sicherung in `renders/showroom-backup`). Danach muss ich nichts
   nachziehen: `RigAdjust` verschiebt Netz, Sprites, Spinner, Kindteile samt Animationen und das Auge und macht die
   flache Teileliste neu.

## Ablauf

1. **Bestand.**
   - `part_sheets.py --list`: die beweglichen Teile der Maschine.
   - Studio: `MACHINES_LOOK=Classic|Overhauled|Hd MACHINES_STUDIO="<out>,<TYP>"`. Das ergibt Bilder und
     `<typ>-<n>-parts.json` mit Knoten, Drehpunkten und Maßen.
   - Klären, was wiederverwendet wird: Augenkasten, Geschwisterteile, Kettenband.
2. **Bild in Rot.**
   - Gemini zeichnet die Maschine nach den Hausregeln: `style/rules.txt`, Regeln je Maschine in
     `style/units/<id-anfang>.txt`, der Augenkasten bleibt das Original oder wird weggelassen.
   - **Ohne Ketten** (Regel 3).
   - Bei einzelnen Teilen mit `part_sheets.py --gemini` ist ein kleines Teil im Bogen winzig und wird
     detailarm. Das ganze Bild der Maschine ist dafür die bessere Vorlage.
   - Ansehen, mit `--fix "<eine Änderung>"` nachbessern, dabei nennen, was bleiben muss.
   - Zeichnungen dem Nutzer zeigen, **bevor** Credits für Modelle ausgegeben werden.
3. **Modell.**
   - Zuerst entscheiden: selbst bauen (`hd-selbstbau`) oder generieren. Nicht beides in einem Teil mischen.
   - Bevorzugt Meshy T2.5 (Smart Topology, Low Poly, Zielwert passend zur 8000er-Grenze; `MESHY_API_KEY` aus der
     Umgebung, nie ausgeben; `tools/meshy/meshy_gen.py`). T2.5 nimmt ein Bild und liefert meist getrennte Teile.
   - Für Rumpf oder Teile, die Meshy schlecht baut, geht Tripo multiview mit vier Ansichten (Grunt 3, Reaper 3).
   - Dünne, offene oder runde Teile (Waffenkäfige, Gatling) baue ich selbst in Blender aus der Overhauled-Form.
     Tripo texturiert sie danach (`tripo_texture_model` mit `use_original_uv`).
4. **Zerlegen und zuordnen.**
   - In Blender: Separate → By Loose Parts.
   - Die Stücke den Rig-Knoten zuordnen. Ein ganzes Stück geht an den Knoten, in dessen Originalteil es liegt.
   - Prüfen, ob die Gruppen den beweglichen Teilen entsprechen. Was über ein Gelenk reicht, wird am Gelenk
     geschnitten.
   - Zusammensetzen und auf den alten Rig einpassen: `fit_piece.py`, bei gedrehten Teilen mit `--turn`. Danach
     `flat_parts.py`.
   - Ein Werkzeug für die Zuordnung ganzer Stücke gibt es noch nicht. `tools/blender/meshy_rig.py` schneidet
     Dreieck für Dreieck.
5. **Augenkasten, Ketten, Feinschliff.**
   - HD-Kasten einsetzen.
   - Kettenband und Seitenhülle wie unter Regel 3.
   - Spiegeln, `matt_paint.py`, Dreiecke zählen.
6. **Prüfen.**
   - Studio aus mehreren Richtungen: 35/25, 215/20, 0/0, von oben. Mit `MACHINES_STUDIO_RACES=1` alle Rassen, mit
     `MACHINES_STUDIO_WALK=<id>,40` beim Fahren oder Laufen. Null `ERROR`-Zeilen.
   - Auf Lücken achten, auf Teile, die aus der Silhouette stehen, und auf Teile, die sich beim Laufen durchdringen.
   - Ehrlich sagen, was nicht angesehen wurde: Gefecht, Schießen, Zielen.
7. **Nutzer.** Bilder schicken. Die Feinlage setzt der Nutzer selbst (Regel 8).
8. **Rassen**, wie unter Regel 5.
9. **Commit nur auf sein Wort, jedes Mal.**
   - Texturen liegen in Git LFS. Neue Texturordner unter `classic/meshy/textures` brauchen eine
     `!`-Zeile in `.gitignore` (CRLF-Datei).
   - Nur eigene Dateien und eigene Hunks committen. Die `.import`-Zeilenenden und fremde Änderungen bleiben draußen.

## Fallen, die schon Läufe gekostet haben

- **Nie aus verschiedenen KI-Läufen zusammenflicken** (Nutzer 2026-12-18: „komplett scheiße geworden. Mach das nie
  wieder so.“): Dozer-Rumpf aus Meshy Multi-Image mit abgeschnittenen Armen und gestopften Löchern, dazu die flachen
  Arme aus einem T2.5-Lauf. Stil und Stärke passen nicht, die Arme schweben, die Flicken schmieren.
- **Multi-Image verschweißt alles**: Meshy Multi-Image gibt es nur mit meshy-5 bis 7.5, nicht mit T2.5; das Netz ist ein
  Stück. Tripo Multiview ebenso.
- **Gemini**
  - Liegen neben dem Bogen weitere Bilder, verliert Gemini den Umriss.
  - Stilregeln stehen als kurze Zeilen in der Liste, nicht als Block am Ende.
  - Nicht nennen, was fehlt. Es wird sonst dazuerfunden.
  - Weiß auf weißem Hintergrund (Augen, Mündung) geht verloren.
- **Tripo**
  - Ein Modell-Upload braucht `Content-Type: application/octet-stream`.
  - Signierte URLs und Schlüssel nie ausgeben.
- **Blender:** Ein neues Bild erst auf Non-Color stellen, dann Pixel setzen. Sonst sind Normal- oder ORM-Karte leer.
- **Zurücklegen** von Farbe auf ein Modell-JSON braucht umgekehrt gewundene Dreiecke (`flip.js`). Sonst werden nur
  wenige Prozent bemalt.
- **Meshy** gibt Modelle auf etwa 0,95 m skaliert aus. `fit_piece.py` bringt sie auf die Originalmaße.
- **Zugang:** Gemini läuft über Vertex nur am Laptop. Python ohne numpy ist das Bundled-Python des Cloud SDK. Mit
  numpy rechnet das Python von Blender 5.2.
