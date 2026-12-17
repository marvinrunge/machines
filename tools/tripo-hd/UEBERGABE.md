# Übergabe: HD-Remake Stück für Stück (Stand 2026-12-07)

Vom Desktop-PC (MARVINS-PC) an den Laptop. Das Ziel ist, auf dem Laptop mit Gemini weiterzumachen, weil auf dem PC kein
Gemini-Zugang da ist.

## Worum es geht

Jede Maschine, die in HD neu gemacht wird, wird in die Stücke zerlegt, die ihr altes Rig bewegt: Rumpf, Beine,
Waffen, Arme, Flügel, Ketten, Räder. Jedes Stück wird einzeln von Gemini neu gezeichnet und dann einzeln
modelliert. So passt das HD-Modell aufs alte Skelett und behält die alten Animationen.

Der Nutzer dazu am 2026-12-06:
- „Das brauchen wir perspektivisch für alle Einheiten die wir in HD neu machen“
- „z.B. Reaper auch die Beine einzeln etc.“

Augenkästen bleiben die des Originalspiels (siehe Memory „eye-boxes-use-existing-faceplates“).

## Was fertig ist (in diesem Commit)

- `tools/tripo-hd/part_sheets.py` zerlegt eine Maschine. Pro Stück macht es:
  - ein GLB mit der Overhauled-Textur über `export_overhauled.py`;
  - ein 2x2-Blatt mit vorne, Seite, hinten und anderer Seite über `sheet_glb.py`.
  - Mit `--gemini` zeichnet `gemini.py` (Vertex) das Blatt neu.
  - Gleiche Stücke bekommen ein gemeinsames Blatt, zum Beispiel die vier Beine des Reapers oder beide Kanonen.
  - `--list` zeigt für alle Maschinen aus `classic/models.txt`, wie sie zerlegt würden.
- Prompts: `tools/tripo-hd/prompts/hull.txt` für den nackten Rumpf, ohne Augen und mit geschlossenen Sockeln, und
  `prompts/part.txt` für Teile, bei denen die Gelenke an Ort und Stelle bleiben.
- `export_overhauled.py` nimmt Knoten jetzt auch als `#<index>` (für doppelte Namen wie `recoil`).
- `README.md`, Abschnitt „Routes“: Die erste Route beschreibt das Ganze.

Aufrufe:

```
python tools/tripo-hd/part_sheets.py --list
python tools/tripo-hd/part_sheets.py AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2            # nur Blätter (Blender)
python tools/tripo-hd/part_sheets.py AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2 --gemini   # plus Gemini
python tools/tripo-hd/part_sheets.py <id> --only hull --gemini --note "..."
```

Die Ausgabe landet in `renders/hd-parts/<id>/<stück>/` (piece.glb, sheet.png, prompt.txt, gemini-<n>.png). `renders/`
ist nicht in Git; der Reaper-Test (Rumpf, ein Bein, eine Kanone) ist mit dem ersten Aufruf in einer Minute neu gemacht.

## Was der Laptop braucht

1. Den Branch `story-akt1` mit diesem Commit (`git pull`).
2. Den Ordner `classic/` im Repo (auf dem PC ein Link auf `G:/Projekte/machines/classic`; er ist nicht in Git). Gebraucht
   werden `classic/models.txt`, `classic/models/red/*.json`, `classic/remake/models/red/*.json` und
   `classic/hd/models/texture4/`.
3. Blender 5.2. Liegt es nicht unter `G:\Program Files\Blender Foundation\Blender 5.2\blender.exe`, die Umgebungsvariable
   `BLENDER` auf die exe setzen.
4. Gemini, eins von beiden:
   - **Vertex (so ist `gemini.py` gebaut):** `gcloud auth application-default login`, dann die Projekt-ID in
     `GOOGLE_CLOUD_PROJECT` oder in `renders/prologue/tripo/vertex-project.txt`. Modell gemini-3-pro-image, etwa 0,14 $ pro
     Blatt, die Kosten stehen in `spend.json`.
   - **AI-Studio-Key (`GEMINI_API_KEY`):** Der Key auf dem PC hat kein Guthaben mehr (HTTP 402). Ein Key mit Guthaben
     geht auch, dann braucht `gemini.py` aber noch einen Weg über den Key. Den gibt es noch nicht.

## Was der Nutzer als Nächstes will (2026-12-07)

Er findet, dass er zu viele Anweisungen geben muss, damit es gut wird. Seine Punkte:
- Die Beine sind noch etwas falsch gedreht.
- Das Design soll einheitlich sein.
- Beim Reaper soll der Oberkörper auch am Rand rot sein statt gelb.
- Der Stil soll wie beim fertigen HD-Grunt 2 sein.

Vorgeschlagen, noch nicht gebaut und noch nicht abgesegnet:

1. **Style-Guide** in `tools/tripo-hd/style/`:
   - Eine Regeldatei:
     - Panzerung in der Rassenfarbe.
     - Zweitfarbe dunkles Metall.
     - Gelb und Ocker nur klein, für Lichter und Warnstreifen.
     - Dazu Fasen, Nieten, Abnutzung und wie Gelenke aussehen.
   - Dazu Renderbilder der fertigen HD-Einheiten Grunt 1, Grunt 2 und Locator 1, die bei jedem Gemini-Aufruf als Vorbild
     mitgehen.
   - Korrekturen des Nutzers werden dort zu Regeln für alle Einheiten.
2. **Rumpf zuerst:** Teile bekommen den fertigen Rumpf als Vorlage mit. Teile werden in ihrer eigenen Ausrichtung
   gerendert, gerade statt schräg wie am Körper. Das behebt die Beine.
3. **Selbstprüfung:**
   - Ein zweiter, günstiger Gemini-Aufruf geht eine Checkliste durch: Passen die Ansichten zusammen? Stimmen Farben und
     Stil? Sind keine Augen drauf?
   - Dazu ein maschineller Vergleich des Umrisses mit der Vorlage.
   - Fällt ein Bild durch, gibt es einen neuen Versuch mit dem Fehler im Prompt, höchstens drei. Das beste Bild wird
     genommen.
4. **Prüfseite** wie das Storyboard: Vorlage neben Ergebnis, mit „OK“ oder „Nochmal“ und einem Kommentar. Ein Kommentar
   kann per Klick in den Style-Guide wandern. Alle Einheiten laufen in einem Stapel durch.
5. **Kosten:** grob 1 bis 3 $ pro Einheit.

Zuerst klären, ob Gemini läuft. Dann den Nutzer fragen, ob er den Vorschlag so will. Danach Style-Guide, gerade Teile
und Rumpf zuerst bauen und am Reaper (`AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2`) testen.

## Regeln für die Arbeit

- Commit und Push nur, wenn der Nutzer es sagt, und jedes Mal fragen.
- Die Dateien der Prolog-Sitzung und die rund 540 `.import`-Dateien, die sich nur in den Zeilenenden geändert haben,
  nicht committen.
- Blender-Skripte mit `--python-exit-code 1` starten, sonst melden Skriptfehler trotzdem 0.

## Grunt 3 (2026-12-16, im Spiel seit 2026-12-17)

`AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2`, Regeln in `style/units/AGGRESSOR_3_GRUNT.txt`. Gezeichnet sind Rumpf (`gemini-3`),
rechte Waffe (`gemini-2`), linke Waffe (Spiegelbild der rechten, dann `--fix` mit Schachbrett, `gemini-2`), Kette und
Augenkasten (`gemini-2`). Die eigenen Zeichnungen von linker Waffe und Augenkasten sind hinfällig (siehe Tripo-Runde).

- **Kette** (Nutzer: nur die Außentextur aus dem Bild, auf die bisherige überarbeitete Kette; dazu eine alternative
  Bandtextur nach dem Bild): `belt_overhauled.py classic <id> 0.1`, dann `paint_skirts.py` (neu: legt die Seitenansicht
  aus `l_tracks/chosen.png` auf die Bleche, Texturen `aggressor-3-grunt-skirts`).
- **Zweites Band:** `tread_plates.py` (neu) baut aus `l_tracks/band/gemini-1.png` die Textur `tread-plates`: breite
  Platten mit zwei Laschen, zwei statt vier Glieder je Kachel. Es passt auf jedes HD-Band; man tauscht nur den
  Ordner `tread` in den `maps`.
- Exporte: `renders/hd-parts/<id>/built-kette-a.json` (altes HD-Band) und `built-kette-b.json` (Platten). Beide sind
  nicht in `classic/built`, dort lagen sie nur für die Studio-Bilder (`ketten-vergleich.jpg`).
- **Tripo-Runde 2026-12-17** (Nutzer: Rumpf und rechte Waffe mit Tripo, links die rechte gespiegelt, Blech mit
  PBR-Karten, Rumpf in der Mitte spiegeln, das Rot matt). Multiview HD v3.5, Modelle in `hull/tripo`, `r_gun/tripo`.
  Reihenfolge: `classic/remake`-Export nach `classic/built/models/red` kopieren, `belt_overhauled.py classic <id> 0.1 0.3`
  (neu: Schrittweite, 592 statt 4416 Dreiecke), `paint_skirts.py … aggressor-3-grunt-skirts <normal.png>` (Tripos
  Normalen aus `l_tracks/pbr`), `tread/` durch `tread-plates/` ersetzen, `reduce_piece.py` (Rumpf 2600, Waffe 1500),
  `mirror_middle.py` (neu, Rumpf), `fit_piece.py` für hull, r_gun (beide `--turn 270`; l_gun entsteht mit, weil
  `pieces.json` dort `"same": "r_gun"` sagt) und fplat (Reaper-Kasten, `--turn 270 --name aggressor-3-grunt-fplat`),
  `fin_spinners.py … 7 …-antenna --flip --original` (Werte wie beim Reaper), zuletzt `matt_paint.py` (neu) auf hull,
  r_gun, fplat, skirts. Tripos Rauheit fürs Blech ist verworfen: glatt wie Glas und ohne Bezug zur Zeichnung.
- **Außenblech als Form** (Nutzer 2026-12-17: „die Konturen der Außenkappe der Ketten etwas ins Mesh“):
  `sculpt_skirts.py` (neu, nach `paint_skirts.py`) schneidet das Blech an den Konturen aus
  `style/skirts/aggressor-3-grunt-skirts.json` (Pixel der Albedo) und gibt Radkranz, Schale, Scheibe, Nabe, Rippenfeld
  und hinterem Blech eigene Höhen; nur außen, 18 → 636 Dreiecke je Blech. Letztes Argument 0.035 = beide Bleche ringsum 3,5 cm kleiner (Wunsch). Stand: `built-tripo-2.json`, 7968 Dreiecke.
  Falle: das Spiel liest `positions` der Reihe nach und beachtet `indices` nicht, also jedes Dreieck mit eigenen Ecken.
- **Im Spiel** (Nutzer 2026-12-17: „Ja, bring ihn in allen vier Rassenfarben ins Spiel“): `built-tripo-2.json` liegt als
  `classic/built/models/red/<id>.json`, `race-recolour.ps1 -Only aggressor-3-grunt-hull,…-r_gun,…-fplat,…-skirts -Force`
  und `race_built.py` sind gelaufen. Die Radscheiben hielt die Umfärbung für Warnstreifen und ließ sie gelb; die
  Texturen `aggressor-3-grunt-*` stehen deshalb in `$noStripes`: Blau und Grün haben rote Scheiben, Gelb dunkelblaue.
  Die ockerfarbenen Rumpfplatten bleiben in jeder Rasse ocker. Gesehen: Studio alle vier, Fahrt und ein Gefecht.

## Reaper 3: neue Farbaufteilung und sechseckiges Becken (2026-12-17)

- Nutzer: „die Textur ist mir noch ein wenig zu überladen mit Rot, lass uns die Sekundärfarben und Schwarz etwas mit
  einfließen lassen“ und „der Reaper-Rumpf sollte eigentlich 6eckig sein“ (gelesen als: die Platte unter dem Hals, im
  Original ein Sechseck, bei Tripo ein Viereck).
- Neu: `repaint_views.py` (sechs Ansichten des fertigen Stücks, Gemini färbt um, zurück auf dieselbe Textur; Netz und
  Relief bleiben) und `hex_pelvis.py` (Platte und Pyramide mit den Maßen des Originals). `gemini.py` nimmt dafür
  `GEMINI_ASPECT=3:2` und `GEMINI_SIZE=4K` (0,25 $ je Bild).
- Alles liegt in `renders/hd-parts/AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2/repaint/`: `neu/` (fertige Karten und roter
  Export), `before/` (alter Stand, alle Rassen), die Vorlagen und Prompts.
- Zum Einbauen: `neu/` nach `classic` kopieren, `.dds` daneben löschen, `race-recolour.ps1 -Only aggressor-3-assassin
  -Force`, `race_built.py`.

**Zweite Runde am selben Tag:** „Reaperbein in der Mitte spiegeln, sodass dieselbe Textur auf beiden Seiten ist, Rumpf
auch“; „die Gatling sieht mir noch zu platt aus, der Zylinder in der Mitte soll auch weg und die Läufe ein bisschen
weniger kantig“. 7.977 Dreiecke, steht und läuft im Studio, nur Rot.
- `mirror_thin.py <neu/red-vor-dem-spiegeln.json> <aus.json> aggressor-3-assassin-hull:-:0.905
  hip=aggressor-3-assassin-hull:+:0.8 aggressor-3-assassin-l1t:+:0.755 aggressor-3-assassin-pelvis:-:1` spiegelt direkt im
  Export und dünnt die Hälfte vorher aus. Der Hals braucht die +-Hälfte, die andere ist fast leer.
- `gatling_built.py` baut die Waffe in beide `gun`-Knoten (12 runde Seiten je Lauf, keine Nabe, gestufte Trommel, hohle
  Rückseite, 1.278 Dreiecke); dann `repaint_views.py sheet`, Gemini (`repaint/gatling/prompt.txt`, gewählt `paint-2`),
  `repaint_views.py lay` und `gatling_paint.py` (Läufe rundum aus einem Viertel, Relief, ORM).
- **Eingebaut am 2026-12-17** (Nutzer: „Sieht super aus“) in allen vier Rassen. Nach jedem Umbau an den
  Knoten `flat_parts.py <built.json>` laufen lassen, sonst bleibt die flache Teileliste (`parts`) die alte; dann
  `race-recolour.ps1 -Only aggressor-3-assassin-hull,aggressor-3-assassin-l1t,aggressor-3-assassin-pelvis -Force` und
  `race_built.py`. Die Gatling ist in allen Rassen dieselbe.
