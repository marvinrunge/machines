# Übergabe: HD-Remake Stück für Stück (Stand 2026-12-07, Laptop)

Zuerst vom Desktop-PC (MARVINS-PC) an den Laptop übergeben, weil auf dem PC kein Gemini-Zugang da ist. Auf dem Laptop
ist am 2026-12-07 der Vorschlag gebaut worden, dem der Nutzer zugestimmt hat („Ja, so bauen“). Dieser Stand ist noch
nicht committet.

## Worum es geht

Jede Maschine, die in HD neu gemacht wird, wird in die Stücke zerlegt, die ihr altes Rig bewegt: Rumpf, Beine,
Waffen, Arme, Flügel, Ketten, Räder, Schwebekörper. Jedes Stück wird einzeln von Gemini neu gezeichnet und dann
einzeln modelliert. So passt das HD-Modell aufs alte Skelett und behält die alten Animationen.

Der Nutzer dazu:
- 2026-12-06: „Das brauchen wir perspektivisch für alle Einheiten die wir in HD neu machen“, „z.B. Reaper auch die
  Beine einzeln etc.“
- 2026-12-07: Er muss zu viele Anweisungen geben. Die Beine waren falsch gedreht, das Design soll einheitlich sein,
  beim Reaper soll der Oberkörper auch am Rand rot sein statt gelb, der Stil wie beim fertigen HD-Grunt 2.

Augenkästen: Bis zum 2026-12-07 blieben sie die des Originalspiels (Memory „eye-boxes-use-existing-faceplates“ auf
dem Desktop). Der Nutzer an dem Abend: „Augenboxen auch neu texturieren und etwas an das Design anpassen“. Seitdem
ist der Augenkasten ein eigenes Stück (Art `eye box`, Stück `fplat`): Sein Kasten wird neu gezeichnet und bekommt das
Bild als Textur auf seine alte Form, die Augen selbst bleiben die des Originals (das Spiel findet und beleuchtet
sie). Siehe „Augenkästen“ unten.

## Was es gibt

`tools/tripo-hd/part_sheets.py <id>` zerlegt eine Maschine und macht pro Stück ein GLB mit der Overhauled-Textur
(`export_overhauled.py`) und ein 2x2-Blatt (`sheet_glb.py`). Mit `--gemini` wird jedes Blatt neu gezeichnet und
geprüft. Gleiche Stücke teilen sich ein Blatt (die vier Beine des Reapers, beide Kanonen, beide Schwebekörper).

Seit 2026-12-07 dazu:

- **Gerade Teile.** Ein Stück, das schräg an der Maschine steht (Reaper-Bein an der Ecke), wird für sein Blatt
  gerade gedreht. `pieces.json` merkt sich den Winkel (`turn`).
- **Hausstil.** `style/rules.txt` steht in jedem Prompt. Die Dateien in `style/units` ergänzen Regeln (eine pro
  Zeile) für alle Maschinen, deren Kennung mit dem Dateinamen beginnt: `ADMINISTRATOR.txt` für die ganze Klasse,
  `ADMINISTRATOR_5_COMMANDER.txt` für den Commander 5 in allen Bewaffnungen. Korrekturen des Nutzers werden dort zu Regeln. `<Art>: <Regel>` (hull, leg, weapon, hover pod …)
  gilt nur für Stücke dieser Art; `check: orange 0.4, yellow 0.3` erlaubt der Maschine eine zweite Farbe, die
  Prüfung urteilt dann nach den Regeln der Maschine.
- **Selbstprüfung.** Jedes neue Bild wird gemessen (`check_sheet.py`: Umriss jeder Ansicht gegen die Vorlage, Anteile
  von Rot, Orange, Gelb) und von einem günstigen Modell angesehen (`judge.py`, gemini-3.8-flash: gleiche Ansichten,
  Ansichten passen zusammen, Stil, keine Augen, kein Text, passt zum Rumpf). Fällt es durch, gehen die Fehler in den
  nächsten Prompt, höchstens drei Versuche (`--tries`). Das beste wird `<stück>/chosen.png`, sein Befund `check.json`.
- **Rumpf zuerst.** Der Rumpf wird zuerst gezeichnet; die Prüfung vergleicht jedes Teil mit der Vorderansicht des
  Rumpfs.
- **Wappenplatten** (Logo der Rasse, Spirale des Commanders) bleiben von den Blättern weg (`--skip`).
- **Prüfseite.** `review.py` sammelt Vorlage und gewähltes Bild jedes Stücks nach `renders/hd-parts/review`
  (`index.html`, `data.json`, `img/`). Der Ordner wird als Artifact „HD-Teile Prüfung“ veröffentlicht
  (`publish_files`, danach `declare_capabilities` mit `db` und `user`). Dort sagt der Nutzer zu jedem Stück „OK“ oder
  „Nochmal“ und kann kommentieren.

Aufrufe (auf dem Laptop mit dem Python des Cloud SDK, siehe unten):

```
python tools/tripo-hd/part_sheets.py --list
python tools/tripo-hd/part_sheets.py <id>                       # nur Blätter (Blender)
python tools/tripo-hd/part_sheets.py <id> --gemini              # Blätter, neu zeichnen, prüfen
python tools/tripo-hd/part_sheets.py <id> --gemini --only l1t --keep-sheets --note "..."
python tools/tripo-hd/part_sheets.py <id> --gemini --recheck    # nichts neu zeichnen, nur neu messen und wählen
python tools/tripo-hd/part_sheets.py <id> --only hull --pick 5  # gemini-5 von Hand zum gewählten Bild machen
python tools/tripo-hd/review.py                                  # Prüfseite füllen, danach veröffentlichen
```

Die Ausgabe landet in `renders/hd-parts/<id>/<stück>/`: `piece.glb`, `sheet.png` mit `sheet-mask.png`, `prompt.txt`,
`gemini-<n>.png` mit `-measure.json`, `-judge.json`, `-check.json`, dazu `chosen.png` und `check.json`. `renders/` ist
nicht in Git.

## Was die Prüfseite zurückgibt

Die Datenbank des Artifacts hat die Sammlung `verdicts`, ein Dokument pro Stück (`<id>__<stück>`):
`picture` (das Bild, um das es geht, zum Beispiel `gemini-2`), `verdict` (`ok` oder `again`), `comment`, `scope`.
Eine Sitzung liest sie mit `db_list` und geht so damit um:

- `ok`: Das Bild ist freigegeben, es geht weiter zum Modellieren (Tripo oder Meshy, siehe README).
- `again` mit `scope` `picture`: neu zeichnen mit dem Kommentar als `--note`.
- `again` oder `ok` mit `scope` `unit`: den Kommentar als Regel (englisch, eine Zeile) nach
  `style/units/<id>.txt`, dann die betroffenen Stücke neu zeichnen.
- `scope` `all`: als Regel nach `style/rules.txt`. Das betrifft alle Einheiten, also vorher kurz sagen, was sich
  ändert.

Ein Urteil gilt nur für das Bild, zu dem es gegeben wurde. Nach einem neuen Bild ist das Stück auf der Seite wieder
offen.

## Was beim Bauen herausgekommen ist

- **Nur das Blatt geht an Gemini.** Mit dem Rumpfbild oder Stilbildern daneben hat Gemini den Umriss nicht mehr
  gehalten (eine Beinansicht kam als Rumpf zurück). `--show-hull` und `--show-style` schicken sie trotzdem mit.
  `style/refs` enthält ein Bild des HD-Grunt 2, es wird nicht mitgeschickt.
- **Die Regeln stehen als kurze Zeilen in der Liste des Prompts.** Als eigener Block am Ende hat Gemini aus ihnen ein
  neues Teil gezeichnet und das Blatt fallen lassen.
- **Auch Fehler und `--note` gehen als Listenpunkt hinein.** Als Block hinter der Liste kamen dritte Versuche als
  beschriftete Illustration zurück (Commander-Kanone, Commander-Rumpf).
- **Gemini dichtet gern etwas an.** Am Commander: ein Gesicht mit Augen in der Haube, eine Finne und ein Kolben an
  der Kanone. Die Prompts sagen deshalb, dass nichts Neues über den Umriss hinausragt; der Prüfer findet solche
  Zusätze, die Umrissmessung nur grobe.
- **Weiße Bemalung ist kein Hintergrund.** `sheet_glb.py` schreibt deshalb den exakten Umriss mit
  (`sheet-mask.png`), gegen den gemessen wird.
- **Der Prüfer ist streng.** Er bemängelt oft, dass die beiden Seitenansichten gleich aussehen oder Details zwischen
  den Ansichten leicht abweichen. Das Urteil des Nutzers auf der Prüfseite zählt, nicht `ok` in `check.json`.
- **Die Grenzwerte** in `check_sheet.py` (Umriss 80 %, Orange 5 %, Gelb 12 %) sind an Reaper und Commander
  gesetzt, nicht breit erprobt.

## Stand der Einheiten

Siehe die Prüfseite. Gezeichnet sind der Reaper (`AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2`: Rumpf, Bein, Kanone),
der Commander (`ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2`: Rumpf, Kanone, Schwebekörper) und seit dem Nachmittag
des 2026-12-07 die schwächeren Einheiten seiner Linie (Nutzer: „Jetzt die schwächeren Commander Einheiten“, gelesen
als Commander 4, Overseer 3, Overseer 2; die fliegenden Bosse nicht):
- `ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2`: Rumpf (`gemini-1`), Raketenwerfer (`gemini-3` von Hand gewählt,
  dann `--fix`: die orangen Seitenplatten wieder rot, die Schlitze dunkel), Schwebekörper (`gemini-1`, dann `--fix`:
  die Seitenklappe in der vierten Ansicht flach mit Warnstreifen statt Hohlrahmen mit Leuchtkörper).
- `ADMINISTRATOR_3_OVERSEER_LR_PULSE_RIFLE_X2`: Rumpf (`gemini-1`), Bein (`gemini-3`, bestanden; die Chrombeine des
  Originals sind rot gepanzert, nach der Hausregel), Gewehr (`gemini-4`, vom Overseer 2 übernommen, bestanden).
- `ADMINISTRATOR_2_OVERSEER_LR_PULSE_RIFLE_X2`: Rumpf (`gemini-3`), Gewehr (`gemini-1`), Ketteneinheit (`gemini-2`,
  dann `--fix`: die Kuppel wieder gelb mit blauer Nabe, die orange Platte rot; bestanden).

Zu diesen drei sagte der Nutzer am Abend „Passt, weiter“. Danach ist der Rest der Klasse gezeichnet worden (meine
Wahl, er hatte keine Einheiten genannt), damit sie vollständig ist:
- `ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING`: Rumpf (`gemini-1`), Stachel (`gemini-3`), rechter Flügel (`gemini-4`).
  Der linke Flügel ist das Spiegelbild des rechten und nicht gezeichnet; `alike()` erkennt Spiegelbilder nicht.
- `ADMINISTRATOR_1_BOSS_T_WASP_METAL_STING`: nur der Stachel (`gemini-3`), der Rest ist die Wasp oben.
- `ADMINISTRATOR_2_BOSS_T_BEE_BOMB`: Rumpf (`gemini-2`), Turbine (`gemini-6`), Flügel (`gemini-4`), Bombenklammer
  (`gemini-3`). Die Plasmakugel der Bombe ist ein Effekt des Spiels (Textur `elec2_bt`) und bleibt das Original wie
  die Augen: Das Blatt der Klammer ist mit `--skip "<EMBLEMS>|elec2"` gerendert.
- Die Hilfsgeräte, je nur `r_gun`: Supercharger des Overseer
  (`ADMINISTRATOR_2_OVERSEER_L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED`, `gemini-5`), Supercharger der Commander
  (`ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_SUPERCHARGE_SUPER`, `gemini-1`; der des Commander 5 ist derselbe),
  Treachery (`ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_TREACHERY`, `gemini-5`). Sie sind ohne Rumpfbild
  gezeichnet, weil in diesen Ordnern kein Rumpf liegt.

Modelliert ist davon noch nichts. Die Urteile des Nutzers zu den Bossen und Hilfsgeräten stehen aus.

Die Regeln der Klasse sind dafür nach Maschinen sortiert: `ADMINISTRATOR.txt` hält nur noch die Farbgrenzen und
das Orange, Haube und Flammen stehen bei Overseer und Commander, die Düsenklappen bei den Commandern, Waffenregeln
in Dateien mit dem Namen der Bewaffnung (sonst gälte die Regel des Pulslasers auch für den Supercharger).

Was die Runde der Bosse gezeigt hat:
- Die Flügel kamen zuerst als Triebwerksgondel eines Flugzeugs mit Klappe zurück, weil der Prompt sie „one wing
  with its fan, flaps or turbine“ nannte. Er nennt jetzt nur, was das Blatt zeigt.
- Der zweite Versuch nach einem entgleisten ersten hält sich oft zu eng an die Vorlage: grelles Rot mit den
  aufgemalten Rissen des Originals, einmal als Zeichnung mit schwarzen Konturen. `--fix "Repaint the piece as a
  realistic render …"` hat das behoben.
- `--fix` kann eine Ansicht verderben, während es eine andere richtet (beim Treachery wurde eine Seitenansicht zur
  Rückansicht, dann zeigten beide Seiten in dieselbe Richtung). Für solche Fälle gibt es `fit_cells.py`: Es
  spiegelt eine Ansicht aus einer anderen (`mirror:4:2`) oder bringt eine zu groß gezeichnete Ansicht auf den Umriss
  der Vorlage (`fit:1`), ohne Gemini. Das Ergebnis als nächstes `gemini-<n>.png` ablegen, dann `--gemini --recheck`.
- Diese Runde war teuer: 6,12 $ für elf Teile, weil sechs davon drei bis sechs Bilder brauchten.

Das Gewehr der Overseer kam dreimal mit einem Arm oder zweiten Körper darunter zurück, den das Original nicht hat:
Der Prompt nannte jede Waffe „one weapon with its arm or mount“. Jetzt heißt es „with its arm or mount only where
the picture shows one“, dazu steht in `style/units/ADMINISTRATOR_2_OVERSEER.txt` und `…_3_OVERSEER.txt` eine kurze
Waffenregel (offener Käfig aus blauen Leuchtstäben, nichts hängt darunter); danach saß der erste Versuch. Beide
Overseer haben dasselbe Gewehr: ein gutes Bild lässt sich als `gemini-<n>.png` in den Ordner der anderen Einheit
legen und mit `--gemini --recheck --keep-sheets --only r_gun` dort prüfen und wählen.

Erfahrung aus dieser Runde: Beim Commander 4 war in allen drei Teilen der erste Versuch der beste, die Versuche 2
und 3 mit den Befunden des Prüfers waren schlechter oder entgleist. `--tries 2` reicht; was am besten Versuch noch
stört, behebt `--fix` zuverlässiger (vier von vier Malen in dieser Runde).

Rückmeldung des Nutzers zum Commander (2026-12-07), als Regeln in `style/units/ADMINISTRATOR.txt` (Orange,
Düsenklappen; die schwächeren Einheiten der Klasse sehen genauso aus) und `ADMINISTRATOR_5_COMMANDER.txt` (Kanone):
- Etwas mehr von seinem Orange soll wieder hinein, am Rumpf und an den Schwebedüsen.
- Die Keile unter den Schwebedüsen sind flache Klappen wie im Original, gern wieder mit dem Warnmuster. Gemini
  hatte dort Hydraulik gezeichnet.
- Die Halterung der Düse (der Arm) ist wohl in Ordnung.
- Die Kanone ist eine offene Laserwaffe, kein Chassis-Teil: Der dicke Kasten ist die Laservorrichtung wie im
  Original, der Rest war gut. Ursache war die Vorlage: Leuchtende Teile (schwarze Grundfarbe, Farbe im
  `emissive`) kamen als schwarzer Kasten heraus. `export_overhauled.py` zählt das Leuchten jetzt dazu, und
  `style/rules.txt` sagt, dass Leuchtendes offen und leuchtend bleibt.
- Stand der Kanone: `gemini-8` von Hand gewählt (`--pick 8`): offener Käfig mit leuchtenden Stäben, aber der
  Rippenblock ist dort rote Panzerung geworden. Von sechs Versuchen mit der Waffenregel sind vier entgleist (eine
  Pistole mit Magazin, ein Sockel); die Kanone ist das unsicherste Teil bisher.

Regel des Nutzers für alle Einheiten (2026-12-07): Hydraulikpumpen und Kolben sollen kaum oder gar nicht vorkommen,
„weil die muss man ja auch animieren und das können wir nicht“. Das steht in `style/rules.txt`, die Prompts laden
nicht mehr zu Kolben ein, und der Prüfer hat dafür eine eigene Aussage (`no_pistons`). An der Commander-Kanone und
am Reaper-Bein sind die Kolben mit `--fix` entfernt.

`--fix "<was>"` (mit `--gemini --only <stück>`) bessert das gewählte Bild in einem Punkt nach und lässt den Rest
stehen (`prompts/fix.txt`). Das trifft kleine Wünsche viel sicherer als ein neuer Versuch vom Blatt: beide
Nachbesserungen saßen beim ersten Mal.

## Vom Bild zum Modell (Probe am Commander 5, 2026-12-07 abends)

Der Nutzer antwortete auf die Frage „Modellschritt bauen oder nächste Klasse zeichnen?“ mit „Weiter“; das ist als Ja
zur Empfehlung (Modellschritt) gelesen worden. Gebaut und einmal durchlaufen:

```
python tools/tripo-hd/piece_model.py <id> [--only hull,r_hv]      # Ansichten schneiden, Meshy baut je Stück ein Netz
<Blenders python> tools/tripo-hd/fit_piece.py classic <id> <stück> renders/hd-parts/<id>/<stück>/meshy/model.glb
```

- `piece_model.py` schneidet `chosen.png` in vier Ansichten (`<stück>/views/`, die nimmt auch Tripos Multiview) und
  ruft `tools/meshy/meshy_multi.py` (meshy-7.1, 30 Credits je Stück; Rumpf 3000 Dreiecke, sonst 1000). Der
  Meshy-Schlüssel liegt auf dem Laptop in der Umgebung.
- `fit_piece.py` legt das Netz mit seinem Hüllquader auf den Hüllquader des Originalstücks (jede Achse für sich, so
  bleiben die Gelenke, wo die alte Animation sie erwartet), probiert die vier Drehungen um die Hochachse, schneidet
  es in die Rig-Knoten des Stücks und schreibt es nach `classic/built/models/red/<id>.json` (fehlt die Datei,
  beginnt sie als Kopie des Overhauled-Exports). Stücke mit demselben Blatt bekommen dasselbe Netz: Ecke für Ecke
  übertragen, oder gespiegelt an der Mitte der Maschine, wenn der Zwilling ein eigenes Netz hat (die zweite
  Schwebedüse). Wappenplatten des Originals bleiben in ihren Knoten.
- Ergebnis am Commander 5: Rumpf, Kanone und Schwebedüse saßen beim ersten Durchlauf, die Maßstäbe der drei Achsen
  wichen je Stück um höchstens 2 % voneinander ab (Meshy hält die Proportionen der Blätter). Bilder aus dem Studio
  des Spiels in `renders/hd-parts/<id>/studio*/`. Aufruf des Studios auf dem Laptop:
  `MACHINES_LOOK=Hd MACHINES_STUDIO="<ordner>,COMMANDER" [MACHINES_STUDIO_VIEW=215,20]
  C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
  --path game res://scenes/Studio.tscn`.
- Der Probe-Export liegt als `renders/hd-parts/ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2/built-probe.json`, nicht in
  `classic/built`: Dort würde ihn das Spiel im HD-Look und in der Story sofort zeigen, und der Nutzer hat ihn noch
  nicht gesehen. Zum Einsetzen nach `classic/built/models/red/<id>.json` kopieren, dann `race_built.py classic <id>`
  und `tools/race-recolour.ps1 -Only administrator-5-commander-hull,administrator-5-commander-l_gun,administrator-5-commander-r_hv`.

- Nachbessern am Netz: `tuck_piece.py classic <id> <stück> --axis x --beyond <wand> [--low] [--high] [--keep 0.15]`
  drückt zurück, was das neue Netz über eine Wand hinaus stehen hat. Am Commander 5 hatte Meshy unter der Rückwand
  ein Sims gebaut, 50 cm tief und fast drei Meter breit, wo das Original nur eine schmale Spitze der Hüfte hat
  (Nutzer nach dem Ansehen im Showroom: „hinten steht da ein bisschen was über am unteren Rücken“). Mit
  `hull --axis x --beyond -0.92 --high 3.8 --keep 0.15` steht es noch 7 cm vor. `fit_piece.py` setzt den Vermerk im
  Export zurück, danach also erneut aufrufen.
- Seit dem Ansehen im Showroom (2026-12-07 nachts) liegt der Probe-Export auch in `classic/built/models/red/`, nur
  in Rot; ob er dort bleibt, hat der Nutzer noch nicht gesagt. `built-probe.json` ist dieselbe Datei.

- Andere Meshy-Modelle (Nutzer 2026-12-07 nachts zum Probe-Commander: „Müll, wir müssen das neu machen, kann das
  Meshy mit nem anderen Modell besser?“; was genau er meint, ist noch offen). Doku gelesen und die Kanone mit je
  1000 Dreiecken zur Probe gebaut, Bilder in `renders/hd-parts/<id>/modellvergleich/`:
  - meshy-7.5 (seit 2026-12-04 das, was `latest` meint; „bessere Geometrie aus mehreren Ansichten“): bei 1000
    Dreiecken schlechter, die Rippen des Käfigs werden zu Zacken. Es ist für viele Flächen gebaut (remesht von sich
    aus nicht, 2 bis 3 mal so viele Flächen wie 7.1).
  - meshy-6 („saubere harte Flächen“, das einzige Texturmodell mit Leuchtkarte, nur ohne `texture_image_urls`,
    `meshy_multi.py --model meshy-6 --own-texture`): nimmt die vier Ansichten nicht als Vorn/Seite/Hinten, sondern
    baut aus der Vorderansicht eine flache Scheibe. Das Leuchten der Mündung malt es dafür sehr gut und liefert
    `emission.png`.
  - Die Smart-Topology-Modelle (meshy-t2, t2.5, t3-preview) nehmen nur ein Bild, keine vier Ansichten.
  - Nicht versucht: Retexture mit meshy-6 auf dem Netz von 7.1 (10 Credits, bringt eine Leuchtkarte, malt aber aus
    einem einzigen Stilbild neu), und mehr Dreiecke für die Kanone (der Käfig hat bei 1000 keine echten Rippen).

Offen an diesem Schritt:
- Leuchten: Meshy liefert Farbe, ORM und Normalen, kein Leuchten, die Kanone stand mit blassgrauem Kern da (Nutzer
  2026-12-07 nachts: „leider leuchten die Waffen gar nicht so wie geplant“). `glow_piece.py classic <id> <stück>
  [--front 0.5] [--energy 2.5] [--hue blue]` (Blender-Skript) liest das Leuchten aus der Farbkarte (hell und
  bläulich; blankes Metall ist grau), schreibt `emission.png` neben die Karten und trägt sie mit `emissionEnergy`
  in alle Teile des Exports ein, die diese Karten tragen (auch die zweite Kanone). `--front` lässt zusätzlich die
  Mündung leuchten: Sie ist im Bild weiß auf weißem Grund, und Meshy malt sie als dunkles Glas (dieselbe Falle wie
  bei den Augen). Am Commander 5 mit `l_gun --front 0.5` gemacht, im Studio angesehen
  (`renders/hd-parts/<id>/leuchten/`). Nach `fit_piece.py` erneut aufrufen. Nicht angesehen: beim Schießen und im
  Dunkeln.
- Gedreht gezeichnete Stücke (die Beine des Reapers und des Overseer 3) legt `fit_piece.py` noch nicht.
- Geprüft ist nur die Ruhepose in Rot. Rückstoß, Schweben, die anderen Rassen und die zweite Bewaffnung
  (Supercharger) sind nicht angesehen.
- Tripo als zweiter Weg: einmal an der Kanone versucht, siehe „Tripo-Probe“ unten. Seit 2026-12-07 nachts ist auf dem Laptop das Tripo Studio MCP
  eingerichtet (Plugin `tripo-studio-mcp@tripo-studio` 0.1.8 aus github.com/Tripo-Developer/Tripo-Studio-MCP,
  Server `tripo` = https://msapi.tripo3d.ai/mcp in der Nutzer-Konfiguration, per OAuth am Studio-Konto des Nutzers
  angemeldet; rechnet also über die Studio-Credits, nicht über das leere API-Konto). Die Werkzeuge
  (`mcp__tripo__…`) hat erst eine Sitzung, die danach gestartet wurde. Damit entfällt der Klick beim Hochladen:
  Bilder gehen über `tripo_create_image_upload_grant` und ein PUT hoch, die vier Ansichten aus `<stück>/views/`
  an `tripo_multiview_to_model` (front + left/right/back). Richtwerte aus dem Skill (keine Live-Preise): Multiview
  HD v3.5 30 Credits, HD v3.1 15, Smart Mesh P1 35 (Dreiecke, `face_limit` 500–20000, also das Modell für wenige
  Polygone), dazu Textur 2K 10 und PBR 5. Tripo liefert normiert und gedreht (siehe Memory tripo-workflow).

## Tripo-Probe an der Kanone (2026-12-07 nachts, über das Tripo Studio MCP)

Ein Lauf, die Kanone `l_gun` des Commander 5, neben Meshys Kanone gestellt:
`renders/hd-parts/<id>/modellvergleich/4-meshy-tripo-gemini.jpg` (Studio, Seite / schräg / gerade von vorn; gebaut
von `modellvergleich/compare.py` aus `renders/hd-parts/<id>/vergleich-tripo/`).

- **Eingabe.** Die vier Ansichten aus `l_gun/views/`, vorher mit `cut_bg.py` freigestellt (Blender-Skript: füllt vom
  Bildrand her alles fast Weiße und macht es durchsichtig, mit Grau darunter; was innerhalb des Umrisses weiß ist,
  bleibt). Damit geht die weiße Mündung nicht verloren wie bei Meshy. Ergebnis in `l_gun/tripo/views/`.
  Zuordnung: `1-front` → `front`, `2-side` (Kamera auf +y, linke Seite des Stücks, Mündung im Bild links) → `left`,
  `3-back` → `back`, `4-other` → `right`. Hochladen: je Bild `tripo_create_image_upload_grant` (PNG, genaue Größe),
  dann `curl -X PUT` mit den verlangten Kopfzeilen; der `object_key` geht an `tripo_multiview_to_model`.
- **Lauf.** `family smart_mesh`, `model_version Nexus-v1.0-20260214` (Smart Mesh P1: das Modell für wenige Polygone,
  baut gleich ein sparsames Netz, statt ein dichtes auszudünnen wie HD v3.5 mit `face_limit`), `face_limit 1500`,
  `texture true`, `pbr true`, `texture_quality standard` (2K). Fertig nach etwa einer Minute, 1386 Dreiecke
  (Meshys Kanone: 986), Farbe, ORM und Normalen in 2K, kein Leuchten. Kosten nach der Liste des Skills 35 + 10 + 5
  = 50 Credits; die Werkzeuge zeigen keinen Kontostand, also im Studio nachsehen.
- **Herunterladen.** `tripo_get_model_asset` gibt `model_url` (signiert, nicht ausgeben), mit `curl --http2` geholt:
  `l_gun/tripo/model_meshopt.glb` (Meshopt und quantisiert). Blender 5.2 liest das direkt; `fit_piece.py` nicht,
  deshalb einmal durch Blender zu `l_gun/tripo/model.glb` (importieren, Transformation anwenden, als GLB
  exportieren). Dieses Netz kam nicht gedreht: die Länge liegt genau auf x.
- **Einpassen.** `fit_piece.py classic <id> l_gun …/l_gun/tripo/model.glb --name administrator-5-commander-l_gun-tripo`
  nahm Drehung 270 eindeutig (9,6 cm gegen 18 bis 20). Die Maßstäbe 2,99 / 2,77 / 2,92 weichen um 8 % voneinander
  ab (Meshy: 3 %), Tripo hält die Proportionen des Blatts also weniger genau. Der Vermerk des Rumpfs (`tucked`)
  und sein Netz bleiben dabei unberührt. Leuchten: `glow_piece.py classic <id> l_gun --hue white` (neu: nimmt zum
  Bläulichen auch fast Weißes, über `--white 0.86`), ohne `--front`, weil Tripo die Mündung hell malt.
- **Urteil (meins, der Nutzer hat das Bild bekommen).** Besser: die Mündung, sie hat einen gebauten Rahmen und
  die gezeichneten Lichtflecken statt einer glatten weißen Scheibe. Schlechter: alles wirkt weich und rundlich
  (glatte Normalen über harte Kanten), das Rot ist blasser, die Textur unschärfer, Nieten und Fugen fehlen
  weitgehend, die oberen Käfigrippen sind weiß verschmiert. Kein klarer Gewinn, deshalb liegt in
  `classic/built/models/red/` wieder Meshys Export. Beide sind aufgehoben: `built-meshy.json` (= `built-probe.json`)
  und `built-tripo.json` in `renders/hd-parts/<id>/`; Tripos Karten in
  `classic/meshy/textures/administrator-5-commander-l_gun-tripo/`.
- **Zweiter Lauf, HD v3.5** (Nutzer: „Ja, HD v3.5“): dieselben vier freigestellten Ansichten, `family hd`,
  `model_version v3.5-20261108`, `face_limit 1500`, Textur 2K mit PBR; fertig nach zweieinhalb Minuten, 1458
  Dreiecke, nach der Liste 30 + 10 + 5 = 45 Credits. Dateien in `l_gun/tripo-hd/`, Export `built-tripo-hd.json`,
  Karten in `classic/meshy/textures/administrator-5-commander-l_gun-tripo-hd/`, Bild
  `modellvergleich/7-meshy-tripo-p1-hd35-gemini.jpg` (`compare3.py`). Die Proportionen sitzen besser als bei P1
  (Maßstäbe 2,99 / 3,03 / 2,96), sonst dasselbe Bild: weich, blass, Käfigrippen weiß verschmiert. Kein Gewinn
  gegenüber P1 (mein Urteil); in `classic/built` liegt weiter Meshys Export.
- **Nicht versucht:** harte Kanten für Tripos Netz (Normalen nach Winkel teilen, kostet nichts), mehr Dreiecke,
  Tripos Netz mit Meshys oder einer eigenen Textur.

## Originalnetz bemalt statt neu modelliert (2026-12-07 nachts, Probe an der Kanone)

Der Nutzer zum Vergleich Meshy / Tripo: „Alles mist...“. Vorschlag, dem er zustimmte („ok“): die Form gar nicht
mehr generieren lassen, sondern das Originalnetz behalten und Geminis Zeichnung als Textur darauflegen, wie beim
Augenkasten.

- `paint_piece.py <stück>/piece.glb <stück>/chosen.png <stück>/painted --as-is --rim 0.04` (neu: `--as-is` behält
  die Windung des Netzes; ohne das dreht das Skript alles nach außen, was nur für einen Kasten stimmt. `--rim`
  siehe unten). Dann
  `fit_piece.py classic <id> l_gun …/l_gun/painted/model.glb --turn 270 --name administrator-5-commander-l_gun-painted`
  (Maßstäbe 1,00, das Netz ist das alte) und `glow_piece.py classic <id> l_gun --hue white`. Keine Credits.
- Ergebnis: 393 Dreiecke je Kanone, `modellvergleich/5-meshy-tripo-bemalt-gemini.jpg` (vierte Spalte). Von der
  Seite und von vorn ist es der Zeichnung am nächsten und scharf (Nieten, Fugen, Rahmen und Lichtflecken der
  Mündung). Schwächen: die Käfigrippen sind nur gemalt, das Rot ist blasser als am Rumpf, der Kern ist weiß statt blau.
- Deckel und Boden (Nutzer: „Erst oben nachbessern“): Ohne `--rim` bekam jede Fläche, die nach oben oder unten
  zeigt, die ganze Seitenansicht in ihre Breite gestaucht, also Streifen von Schiene und Schlitz auf dem Deckel.
  Mit `--rim 0.04` bekommt sie, was die Seitenansicht knapp unter ihr zeigt, quer über die Breite gezogen: Je
  Spalte der Median eines Bands (2 bis 14 % der Stückhöhe unter der Fläche), als eigener Streifen im freien Rand
  des Blatts abgelegt. Rot bleibt rot, die Käfigrippen laufen über den Deckel weiter, eine abgeplatzte Kante oder
  Niete macht keinen Streifen (eine einzelne Zeile tat das: die Schiene kam grau gestreift). Die Deckel sind
  dadurch glatt, ohne Nieten. Bild: `modellvergleich/6-bemalt-vorher-nachher.jpg`; das erste Ergebnis liegt in
  `l_gun/painted-1`.
- Export aufgehoben als `renders/hd-parts/<id>/built-painted.json`. Der Nutzer nach dem Vorher/Nachher-Bild: „Ja,
  einsetzen“. Seitdem liegt diese Fassung in `classic/built/models/red/` (nur Rot, `race_built.py` und
  `race-recolour.ps1` sind nicht gelaufen); Rumpf, Schwebedüsen und Augenkasten darin sind weiter die von Meshy.
  `built-probe.json` und `built-meshy.json` sind der Stand davor. Sein Urteil nach dem Ansehen im Showroom steht aus.
- Was es noch besser machen würde: die Rippen in Blender als Geometrie auf das Originalnetz setzen, das Rot an den
  Rumpf angleichen, den Kern blau; für Deckel mit eigener Zeichnung eine Ansicht von oben mitzeichnen lassen.

## Overhauled-Look: Relief auf dunklen Teilen (2026-12-08, Probe)

Der Nutzer nach dem Showroom: „ich finde die upscaled variante fast am besten. wie bekommen wir die von der
qualität noch besser? vllt auf die schwarzen teile noch ein rauschen legen?“ (gelesen als: der Overhauled-Look,
Originalnetz mit hochskalierten Texturen). Gebaut in `game/scripts/ClassicAssets.cs` (`MakeMaterial`, nicht
committet): Teile überholter Maschinen mit dunkler Grundfarbe (höchster Kanal unter `DarkTint` 0,45, nicht
leuchtend) bekommen ein kachelndes Gussmetall-Relief als Detail-Normalen (triplanar im Raum des Teils,
`DarkGrainPerMetre`, Anteil `DarkGrainShare`), etwas mehr Metall und Glanz. `MACHINES_DARK_GRAIN=0` schaltet es ab.
Bild `renders/hd-parts/<id>/modellvergleich/7-overhauled-relief.jpg`: vorher / stark (1,5 je Meter, Anteil 0,6,
Höhe 8: zu grob, die Rippen der Textur gehen unter) / fein (3 je Meter, 0,35, Höhe 4: der Stand im Code).
Nur am Commander 5 im Studio angesehen; andere Maschinen, Gebäude, das Spiel selbst und die Bildrate nicht.
Vorgeschlagen und nicht gebaut: die Texturseiten selbst von Gemini neu zeichnen lassen (UVs bleiben), Kantenabrieb.

## Kanone in Rahmen und Kern geteilt (2026-12-08, Probe am Commander 5)

Nutzer: „können wir vllt nur den rahmen der waffe mit gemini und meshy machen und den leuchtenden kern separat mit
blender erstellen?“, dann „ok, lass uns mit dem bild anfangen“. Gemacht ist nur das Bild des Rahmens.

- **Aufteilung.** Die Kanone ist schon zwei Rig-Knoten. `l_gun` (#3) ist der Rahmen: der gerippte Block hinten und
  die beiden flachen Schienen mit dem leuchtenden Streifen (`pstryp_b`). `recoil` (#10, Kind von `l_gun`, gleitet
  beim Schuss zurück) ist der ganze Kern: der Käfig mit den Rippen (oben blau, unten weiß), der sechseckige
  Mündungsring und die Linse. Ohne Kern ist der Rahmen keine Wiege, sondern eine Gabel: Zwischen den Schienen ist
  nichts, von vorn sieht man die dunkle Stirn des Blocks. `r_gun` (#4) / `recoil` (#9) sind die Zwillinge.
- **Wie.** Von Hand, ohne `part_sheets.py` zu ändern (dort stehen beide Knoten im Stück `l_gun`, `pieces.json` und
  der Ordner `l_gun/` sind unverändert, der Export in `classic/built` hängt daran). `export_overhauled.py … "#3"`
  und `sheet_glb.py` nach `renders/hd-parts/<id>/l_gun_frame/`. Prompt und Prüfung mit `part_sheets.py` als
  Bibliothek (`style()`, `redraw()`, `check()`): `l_gun_frame/scripts/frame.py` (`--draw`, `--fix "…"`).
- **Prompt.** `prompts/part.txt` mit `what` = „one weapon mount, only the parts the picture shows“. Aus den Regeln
  fallen für dieses Blatt die Waffenregel der ganzen Kanone (`style/units/…_LR_PULSE_CANNON_X2.txt`, offener Käfig
  mit Leuchtstäben; sie bleibt in der Datei und gilt weiter für das Stück `l_gun`) und die Hausregel „What glows …
  a laser's core …“. Dafür drei kurze Listenpunkte: der Rippenblock bleibt dunkles Metall, jede Schiene hat oben
  eine rote Abdeckung mit dem schmalen blauen Streifen und darunter Metall mit Klammern, wo die Vorlage nichts zeigt,
  kommt nichts hinzu (kein Kern, Käfig, Stäbe, Linse, Lauf, Leuchten). Prompt in `l_gun_frame/prompt-draw.txt`.
- **Verlauf.** `gemini-1` entgleist: Der erste Prompt beschrieb die Form („two flat rails reaching forward“), Gemini
  zeichnete eine Gabel von oben (Umriss 15 bis 38 %). Ohne Formbeschreibung hielt `gemini-2` den Umriss (96 %), mit
  Beschriftung unter den Ansichten und roten/orangen Platten statt Rippen in der Vorderansicht. `gemini-3`: die
  Beschriftung weiß übermalt (`scripts/unlabel.py`, ohne Gemini). `gemini-4` (`--fix` der Rippen) verdarb die
  Vorderansicht (eine Kopie der Rückansicht). `gemini-5`: in der Vorderansicht die Rippen oben und unten aus
  `gemini-4`, das Band der Schiene aus `gemini-3` (`scripts/splice.py`). `gemini-6` = `--fix` auf `gemini-5`: kein
  Orange mehr, die untere Hälfte der Schiene zum Teil Metall. Gewählt `gemini-6` (Umriss 95 %, Orange 0 %).
  Vergleich Vorlage/Bild: `l_gun_frame/vergleich.jpg`. Vier Gemini-Bilder und fünf Prüfungen, 0,65 $.
- **Was noch abweicht.** Statt der fünf kleinen Klammern unter der Schiene zwei Bänder um die Schiene, die oben und
  unten ein wenig überstehen; ein rotes Schrägblech auf der unteren Schienenhälfte, wo die Vorlage Metall hat; die
  Schienenenden in der Vorderansicht keilförmig und etwas breiter. Der Prüfer bemängelt Bänder und Keile.
- **Rippenrahmen dazu.** Nutzer nach dem Rahmenbild: „mir fehlt noch der rippenrahmen“ (gelesen als: der Käfig aus
  Rippen vor dem Block mit dem Sechseckring, als dunkles Metall; das Leuchten im Innern kommt später aus Blender).
  Eigenes Blatt `renders/hd-parts/<id>/l_gun_ribs/`, Vorlage = das Blatt der ganzen Kanone (#3 + #10, aus `l_gun/`
  kopiert), `frame.py --ribs`: statt der Leere-Regel zwei Punkte, der Kasten vor dem Block ist ein offener Käfig
  dunkler Rippen mit dem Ring als dunklem Metallrahmen, innen leer und dunkel, nichts leuchtet außer dem
  Schienenstreifen. `gemini-1`: Käfig richtig, Block und Schiene rot-orange gepanzert; zwei `--fix` (alles außer den
  Schienendeckeln Metall, dann die Seitenplatten des Blocks als Rippen) → `gemini-3` gewählt (Umriss 97 %).
  Drei Bilder und drei Prüfungen, 0,51 $; zusammen mit dem Rahmen 1,16 $. Vergleich `l_gun_ribs/vergleich.jpg`.
  Abweichungen: fast alles grau, Rot nur noch auf den Schienendeckeln; im Ring sieht man waagrechte Lamellen (die
  Rückwand des Käfigs), die Meshy als geschlossene Fläche bauen könnte; die Rippen gehören im Rig zu `recoil` und
  gleiten beim Schuss zurück, beim Einpassen ist also zu entscheiden, ob der Käfig mitgleitet oder fest am Rahmen
  sitzt.
- **Meshy mit Rippenkäfig** (Nutzer: „Mit Rippenkäfig“): `cell_png.py` schneidet `l_gun_ribs/chosen.png` in
  `l_gun_ribs/views/`, dann `tools/meshy/meshy_multi.py l_gun_ribs/meshy 1500 <vier Ansichten>` (meshy-7.1, 30
  Credits, Stand danach 3915; 1500 Dreiecke, weil der Käfig bei 1000 früher keine Rippen hatte). 1474 Dreiecke.
  Bilder: `l_gun_ribs/meshy/look.png` und `big-side.png`, `big-quarter.png`, `big-front.png`
  (`l_gun_ribs/scripts/big_views.py`). **Ergebnis schlecht:** Der offene Käfig ist ein zweiter Block mit
  waagrechten Lamellen geworden, so hoch wie der Rippenblock (in der Zeichnung ist er niedriger), dazwischen nur drei
  senkrechte Rippen. Block, Schiene mit Streifen und Klammern und der leere Sechseckring sind brauchbar. Das ist
  dieselbe Grenze wie bei allen Versuchen vorher: Dünne, offene Rippen baut Meshy aus Ansichten nicht. Nicht
  eingepasst, `classic/built` unberührt.
- **Vorschlag (nicht gemacht, wartet auf den Nutzer):** Meshy nur für den Rahmen (`l_gun_frame/`, Block und
  Schienen: geschlossene Formen, die Meshy kann), Käfig und Kern in Blender: der Sechseckring und die Rippen als
  echte Geometrie über den Umriss des alten `recoil` gelegt (wenige Dreiecke), innen das Leuchten mit Leuchtkarte,
  die Farben aus `l_gun_ribs/chosen.png`.
- **Von Hand nach dem alten Netz gebaut (Nutzer: „erstelle du das mesh anhand des alten“).** Der Rahmen bleibt
  das alte `l_gun`-Netz (276 Dreiecke). Der Käfig wird in Blender neu gebaut, und zwar über dem Sechseckquerschnitt
  des alten `recoil`: hinten ein Ring, acht Rippen, ein Mündungsring mit Fase sowie oben und unten je eine Leiste.
  Innen sitzt ein leuchtendes Sechseckprisma (Kern bei 0,74 des Querschnitts, vorn die Linse).
  `l_gun_ribs/scripts/build_cannon.py` baut das als `hand/hand.glb`. `paint_piece.py` malt es mit `chosen.png` an
  (`hand/painted/`), dann setzt `glow_core.py` die Kernfarben in die Albedo (oben blau, unten hell, Linse weiß).
  Zusammen sind es **832 Dreiecke** je Kanone; das Original hat 393, Meshy hatte 1474.
  Eingepasst wird mit `fit_piece.py` (Maßstab 1,00). Die Texturen liegen in
  `classic/meshy/textures/administrator-5-commander-l_gun-hand/`, dazu `glow_piece.py` für die `emission.png`.
  Danach verschiebt `cage_to_recoil.py` die 96 Dreiecke, die `fit_piece` dem Rahmen zugeschlagen hatte (Ring und eine
  Rippe), in den `recoil`-Knoten: #3 → #10 und #4 → #9. Der Rahmen behält 276 Dreiecke, `recoil` hat 556, so
  läuft der Rückstoß mit dem ganzen Käfig.
  Studio-Bilder: `studio-hand/` (35°, 15°) und `studio-hand-side/` (100°, 8°). Der Probe-Export liegt in
  `built-hand.json`. `classic/built` ist danach wieder auf `built-painted.json` gesetzt.
  Schwächen:
  - Über und unter dem Kern bleiben schmale durchsichtige Streifen.
  - Der Kern ist flach eingefärbt.
  - Die Rippen sind nur durch Projektion bemalt.
- **Eingesetzt** (Nutzer 2026-12-08: „Ja, beides einsetzen“), zusammen mit den Schwebedüsen unten, als
  `built-klappen.json`.

## Schwebedüsen: Klappen und Wappen neu (2026-12-08, Commander 5)

Rückmeldung des Nutzers: „das aufgedruckte dingen an den düsenkästen sind noch doof und die düsenkästen unten sind
auch noch nicht optimal“.
- **Befund.** Das Wappen war die Wappenplatte des Originals: ein schwarzes Quadrat mit der 64-Pixel-Spirale
  (`ksymb_b`), das schräg vor Meshys Seitenwand stand. Unter dem Kasten hat das Original flache Klappen: je Düse zwei
  vorn, zwei außen und eine schräge hinten, mit einer 64-Pixel-Flammentextur (`flap_b`). Meshy hatte daraus massive,
  verwaschene Keile und eine Klinge gemacht und den Schatten der Klinge auf die Rückwand gemalt.
- **Gebaut ohne Gemini und Meshy, keine Kosten.** Die Skripte liegen in
  `renders/hd-parts/<id>/r_hv/duese/scripts/`, `run.sh <grund-json>` ruft sie nacheinander auf.
  - `textures.py` malt die Texturen aus den Originalen:
    - die Spirale scharf nachgezogen;
    - die Klappen mit diagonalen Warnstreifen, einem genieteten Scharnierband oben, Kantenabrieb und Ruß zur Spitze
      (`classic/meshy/textures/administrator-5-commander-hv-flaps/`);
    - die Plakette: die Spirale auf dunklem Metall mit vier Schrauben (`…-hv-emblem/`).
  - `fix_back.py` malt in einer Kopie von Meshys Farbkarte die verschmierte Rückwand rot über
    (`…-r_hv-klappen/albedo.png`). Die gemeinsame Karte bleibt unverändert.
  - `flaps.py` macht Folgendes:
    - schneidet Meshys Teil bei z = −2,13 ab, entfernt die Klinge und schließt den Kasten unten mit einem Deckel;
    - baut die fünf Klappen des Originals als Platten, 4,5 cm dick mit Fase, auf den UVs des Originals;
    - beschneidet die Klappen auf die Innenwand von Meshys Kasten. Sie liegt bei |y| 0,76 statt 0,66 bis 0,69 wie
      im Original, deshalb stand die innere vordere Klappe 7 bis 10 cm über (Nutzer: „ein flap steht nach innen hin
      etwas über“). Die Warnstreifen sind rund 8 cm breit, zuerst waren es 5 (Nutzer: „etwas breiter“);
    - ersetzt die Wappenplatte durch eine quadratische Plakette, 75 % so breit wie die alte Platte. Sie sitzt 4 cm
      vor dem äußersten Panel und ist so tief, dass keine Lücke zu sehen ist.
- Ein Aufkleber (`decal_plate.py` mit ausgeschnittener Spirale, `meshy/textures/wappen/ksymb_b{t,c,a}.bmp`) wurde
  ausprobiert und verworfen. Die Seitenwand ist gestuft, und die Spirale lief über drei Panels und ein Gitter und
  tauchte stellenweise ein. Das passt zur Regel „Details als Geometrie“.
- **Dreiecke je Düse:**

  | Teil | Dreiecke |
  |---|---|
  | Meshy (vorher 1000) | 889 |
  | Klappen und Deckel | 233 |
  | Plakette | 44 |

- **Bilder:**
  - `studio-klappen/` (35°, 15°), `studio-klappen-front/` (0°, 5°) und `studio-klappen-seite/` (100°, 8°, noch
    mit den schmalen Streifen);
  - Ausschnitte `r_hv/duese/nah-vorn.png`, `nah-front.png` und `nah-seite.png`;
  - das Stück allein: `r_hv/duese/klappen.png`.
- **Eingesetzt** (Nutzer 2026-12-08: „Ja, beides einsetzen“): `built-klappen.json` ist auf `built-hand.json`
  aufgebaut und steht samt handgebauter Kanone in `classic/built/models/red/<id>.json`. Die freigegebene Fassung
  davor liegt in `built-painted.json`. Die Texturen liegen in `classic/meshy/textures/`:
  `administrator-5-commander-{l_gun-hand,hv-flaps,hv-emblem,r_hv-klappen}`.
- **Offen.**
  - Die Plakette hat eine eigene Textur und wird nicht über `logos.dat` pro Rasse getauscht. Die Spirale ist in
    allen Rassen dieselbe; ob die Plakette die Rassenfarbe tragen soll, ist nicht geklärt.
  - Nur Rot: `race_built.py` und `race-recolour.ps1` sind für den Commander 5 noch nicht gelaufen, die anderen
    Rassen zeigen ihn weiter wie vorher.

## Hybrid: eigenes Netz, Tripo malt (2026-12-08, Reaper 3 Autokanone)

Der Nutzer wollte für den Reaper „eher ein Hybrid-Vorgehen“: Netze selbst bauen, Tripo (MCP) nur texturieren.
Wichtig war ihm, „dass die Laufhalterung in der Autocannon sich drehen kann“.

- **Drehen.** Das Spiel dreht beim Feuern den ganzen Knoten `gun` um seine x-Achse (`RigView.Fire`, 60° je Schuss).
  Die alte Kanone drehte ganz. Darum zwei Netze:
  - `spin` (Läufe, Mündungsringe, Nabe, gelappte Halterung vor dem Gehäuse) geht in `gun` (#16, rechts #15);
  - `fix` (Gehäuse, Platte, Trommel, Scharniere) geht in `l_gun` / `r_gun` (#13/#14), die stillstehen.
  - Die Drehachse liegt genau in der Mitte des alten Netzes; `fit_gun.py` meldet die Mitte von `spin` mit 0,0.
- **Dateien** in `renders/hd-parts/AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2/l_gun/hand/`:
  - `build_gun.py` baut beide Netze (688 + 1440 Dreiecke, je eigenes Material und Smart-UV);
  - `to_tripo.py` dreht für Tripo; `from_tripo.py` dreht zurück und teilt nach Material;
  - `mirror_side.py`: Tripo malte in drei Läufen dieselbe Gehäuseseite grau (auch mit getauschten Seitenbildern);
    die gute Seite wird gespiegelt darauf gebacken;
  - `spin_test.py` dreht `spin` probeweise (Bild `tripo/spun30.png`);
  - `fit_gun.py <classic> <glb>` setzt ein: fester Rahmen aus `piece.glb`, kein Box-Fit.
- **Gewählt:** `tripo3/mirrored.glb` (Lauf 3, `detailed`, `original_image`, Seiten getauscht). Studio-Bilder in
  `studio-t3/`.
- **Verworfen:** Der Nutzer nannte diese Fassung mit Gehäuse „Müll, orientiere dich mehr am original overhaul,
  ggf. texturieren wir einfach neu“. Das Gehäuse hatte Gemini erfunden; die Overhauled-Kanone ist eine offene
  Gatling.

**Zweite Fassung: Gatling nach dem Overhauled-Vorbild** (`hand/gatling/`).
- `build_gatling.py` baut sie nach den Maßen des alten Netzes (2258 Dreiecke):
  - sechs offene runde Läufe mit Mündungskappen (Ring, vier Nasen, tiefe Bohrung);
  - je ein Klemmband, die Mittelnabe;
  - hinten die Flanschscheibe mit Fase und Nabe.
- Alles ist ein Objekt `spin` im Knoten `gun` und dreht sich ganz, wie die alte Kanone.
- Malen:
  - Tripo nur nach Text (`prompt_text`) malte flach grau und die Bohrungen weiß: unbrauchbar.
  - Der gute Weg: Gemini malt die graue 4-Ansichten-Tafel des eigenen Netzes an (`gatling/paint.txt`: jede Kontur
    bleibt, Farben wie im Original). Die vier Zellen gehen ausgeschnitten an Tripo (`original_image`,
    `detailed`). Weil die Tafel genau das Netz zeigt, passen alle Seiten; Gemini kostete 0,14 $.
- Nutzer: „zu helle Details“. Darum dämpft `gatling/darken.py` (Knie 0,30, Rest × 0,35) die hellen Stellen der
  Albedo; das Ergebnis liegt in `gatling/t3/painted.glb`.
- **Eingesetzt (2026-12-08):** Der Nutzer sagte dazu „ok jetzt das chassis und die beine“. Seitdem liegt der
  Reaper 3 in `classic/built` (nur Rot), mit der Gatling in beiden `gun`-Knoten und Overhauled für alles andere.
  Die Texturen liegen in `meshy/textures/aggressor-3-assassin-l_gun-gatling-spin`.
  Ausstehend: `race_built.py` / `race-recolour.ps1`.

### Rumpf und Beine aus Tripo, 8.000 Dreiecke (2026-12-08)

Der Nutzer wollte „erstmal mit trip oder meshy die einzelteile“. Gebaut wurde so:

- **Modelle:** Rumpf und Bein sind Tripo-Modelle (multiview_to_model, HD v3.5) aus den zugeschnittenen Gemini-Bögen
  (`hull/tripo-views`, `l1t/tripo-views`). Sie liegen roh in `hull/tripo/model.glb` (28.778 Dreiecke) und
  `l1t/tripo/model.glb` (19.068 Dreiecke).
- **Budget:** Das Budget des Nutzers ist „max 8000“ für das ganze Modell. Es ist so aufgeteilt:

  | Teil | Dreiecke |
  |---|---|
  | Rumpf | 2.000 |
  | Bein | 4 × 900 |
  | Gatling | 2 × 954 |
  | Augenkasten (alt) | 14 |
  | **Gesamt** | **etwa 7.530** |

- **`reduce_piece.py`:** Es macht in dieser Reihenfolge:
  1. Tripos an den UV-Nähten aufgetrennte Punkte verschweißen. Ohne das wurde es „schäbbig“: ausgefranste Kanten und
     weiße Risse.
  2. Ausdünnen (collapse).
  3. Neu abwickeln.
  4. Farbe, ORM und Normalen vom feinen Netz backen.
  5. Statt einer Dreieckszahl nimmt es auch ein fertiges grobes GLB und backt nur.
- **Gatling:** `build_gatling.py … lean` baut sie mit 8 Seiten pro Lauf und 16 am Trommelrand, ohne Laschen und
  Klemmringe. Darauf ist `t3` gebacken, das Ergebnis liegt in `gatling/t4/painted.glb`.
- **Einpassen:** `fit_piece.py` legt gedrehte Teile jetzt ein:
  - Es passt die Box im gezeichneten Rahmen an und probiert beide Drehrichtungen.
  - Das Bein landet bei turn 270, drawn −324,7, Maßstab etwa 3,05 auf allen Achsen.
  - Den Schnitt ins Knie macht das Zuordnen zum nächsten Knoten: l1t 494, l1s 406 Dreiecke.
  - Die anderen drei Beine sind dasselbe Netz.
  - Der Rumpf braucht `--turn 270`. Bei 90 stand das hintere Gitter vorn.
- **Reihenfolge**, weil `fit_gun` sonst alte Teile behält:
  1. Die built-Datei löschen. Die Sicherung der t3-Fassung liegt in `gatling/built-t3.json`.
  2. `fit_gun` mit t4.
  3. `fit_piece hull` mit `--turn 270`.
  4. `fit_piece l1t`.
  5. `race-recolour.ps1 -Only …` und `race_built.py`.

  Alle vier Rassen sind gebaut.
- **Geprüft im Studio:** Stand, Rückseite, Laufen (`MACHINES_STUDIO_WALK`) und die vier Rassen
  (`studio-fit2a/b`, `studio-walk`, `studio-races`).
- **Augenkasten (2026-12-08 abends, Nutzer: „Ja, Augenkasten“):** wie beim Commander 5 (siehe „Augenkästen“).
  - `part_sheets.py <id> --only fplat --gemini --tries 2`: Bild 2 war gut, hatte an den Seiten aber ein geripptes
    Scharnier mit Feder (der Prüfer nannte es Hydraulik).
  - Ein `--fix` ohne Hinweis auf die Schlitze nahm auch die Lüftungsschlitze weg (gemini-3). Darum `--pick 2` und
    dann `--fix` mit „keep the vent slots … take away only the vertical ribbed hinge“ (gemini-4, gewählt).
  - `piece_model.py <id> --only fplat` malt es auf die alte Form (`fplat/painted/model.glb`).
  - Eingesetzt mit `fit_piece … fplat … --turn 270`: 28 Dreiecke, weil die Platte hinter den Augen in neun Felder
    geteilt ist. Das ganze Modell hat damit etwa 7.545.
  - Danach `race-recolour.ps1 -Only aggressor-3-assassin-fplat` und `race_built.py`.
  - Gemini dafür: etwa 0,60 $, die Rechnung steht jetzt bei 22,69 $.
- **Antennen auf dem Augenkasten:** Im Original sind das `spinners`, flache Dreiecke, die das Spiel zur Kamera
  dreht. Sie stehen einmal im Modell und einmal in Knoten 12; gezeichnet werden die im Knoten.
  - Erster Versuch: `spin_paint.py` gab ihnen einen Streifen der neuen Farbkarte, als BMP, weil das Spiel Texturen
    von Spinnern nur als BMP lädt. `race_built.py` tauscht seitdem auch die Texturen der Spinner je Rasse.
  - Der Nutzer danach: „die Antennen brauchen noch ein Rework“. Darum gibt es jetzt `fin_spinners.py`. Es baut aus
    jedem Spinner eines Knotens eine echte Flosse in seinem Umriss:
    - eine Schneide rundum mit einem schmalen Metallband;
    - auf beiden Seiten einen facettierten Grat zur Mitte;
    - einen sechseckigen Kragen, wo die Flosse aus dem Kasten kommt.
  - Die Spinner werden dabei entfernt. Gelesen werden sie aus dem Overhauled-Export (`classic/remake`), damit es
    sich wiederholen lässt.
  - Ohne `--flip` stand die geknickte Antenne spiegelverkehrt.
  - Erste Textur: die glatte Rückplatte des Kastens. Der Nutzer: „Antennen Form ja, Textur nein, mehr an das
    Original anpassen“.
  - Jetzt (`--original`) liegt jede Ecke der Flosse auf der UV ihres Spinners im Original, also auf der Reihe
    dunkler, runder Rippen in `mach_b` (u 0,152–0,494, v 0,893–0,998, v nach unten), rot getönt.
    `fplat/antenna/build_texture.py` baut dafür aus dem HD-Satz (`classic/hd/models/texture4/mach_b*.png`) eine
    Karte 1024×256 in `classic/meshy/textures/aggressor-3-assassin-antenna/`:
    - links drei Viertel: die Rippen, auf das Rot des Kastens getönt, fast ohne Metall (sonst spiegelten die
      Antennen von der Seite grau den Himmel);
    - rechts ein Viertel: Stahl als dunkles Metall für Rand und Kragen.
  - Aufruf: `fin_spinners.py classic <id> 12 meshy/textures/aggressor-3-assassin-antenna --flip --original
    --armour 0,0,0.75,1 --metal 0.77,0.15,0.98,0.85`. Danach `race-recolour.ps1 -Only
    aggressor-3-assassin-antenna` und `race_built.py`.
  - Falle in Blender: Den Farbraum eines neuen Bildes auf Non-Color stellen, bevor man die Pixel setzt. Danach
    gestellt, löscht er sie; Normalen und ORM kamen leer heraus.
  - Das sind 60 Dreiecke; das ganze Modell hat damit etwa 7.605.
  - Wird die built-Datei neu begonnen, muss es danach noch einmal laufen.
  - `spin_paint.py` bleibt für Spinner, die flach bleiben sollen; beim Reaper ist es nicht mehr im Einsatz.
- **Geprüft im Studio:**
  - `studio-fins2/front` und `studio-fins2/quer`, je `faceplates.png`: A ist alt, B neu.
  - `studio-fins2/races`: alle vier Rassen; Kasten und Antennen nehmen die Farbe der Rasse an.
  - Von der Seite sind die Flossen schmal, die alten Spinner zeigten immer ihre Breite.
  - Nicht angesehen: die leuchtenden Augen im Spiel.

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

## Augenkästen (2026-12-07 spät, Probe am Commander 5)

- `part_sheets.py` nimmt den Knoten `rig.faceplate` als Stück der Art `eye box` auf; die Regel dafür steht als
  Zeile `eye box: …` in `style/rules.txt` (dünn gehalten: schwarzes Glas mit den weißen Augen der Vorlage in einem
  schmalen roten Rahmen, gerippte Seiten, glatte Rückwand, nichts steht über). Eine längere Regel, die Fähnchen
  oder Klingen erwähnte, ließ Gemini beschriftete Schaubilder und neue Formen zeichnen.
- Meshy kann den Kasten nicht: Mit weißen Augen auf weißem Grund hielt es die Augen für Löcher und baute einen
  dünnen Rahmen, mit geschwärztem Schirm eine dünne Platte aus der Seitenansicht (60 Credits vergeben). Ein
  Augenkasten geht deshalb nicht mehr an Meshy.
- Stattdessen legt `paint_piece.py` das gewählte Bild als neue Textur auf die alte Form des Kastens (`piece_model.py`
  ruft es für die Art `eye box` von selbst, Ergebnis `<stück>/painted/model.glb` mit Farbe, Normalen aus dem
  Hell-Dunkel des Bildes und ORM). Jede Fläche nimmt die Ansicht, in die sie zeigt, Deckel und Boden die
  Seitenansicht. `blank_eyes.py` schwärzt dabei die gezeichneten Augen zu einem glatten Schirm. Die Platte hinter
  den Augen wird in neun Felder geteilt, damit der gezeichnete Rahmen genau den Rand füllt, der neben dem
  Augenbild des Originals sichtbar bleibt (sonst läge er fast ganz dahinter).
- `fit_piece.py classic <id> fplat renders/hd-parts/<id>/fplat/painted/model.glb --turn 270` setzt ihn ein. Das
  Augenbild des Originals (schwarze Grundfarbe, weißes Leuchten) bleibt im Knoten wie die Wappenplatten und wird,
  wo ein neues Netz davor stünde, 4 mm vor dessen Fläche gerückt.
- Am Commander 5 im Studio angesehen (`renders/hd-parts/<id>/studio-augen*/`, `faceplates.png` zeigt alt A und neu
  B nebeneinander); der Probe-Export `built-probe.json` enthält den Kasten. Nicht angesehen: im Spiel mit
  leuchtenden und getönten Augen, andere Rassen.
- Offen: Die zwei kleinen Klingen auf dem Kasten sind keine Rig-Teile, sondern `spinners` des Exports (drehende
  Dreiecke mit der alten Textur `mach_b.bmp`); sie sind unverändert. Die Kästen der anderen gezeichneten
  Maschinen sind noch nicht gemacht (je Kasten etwa 0,16 bis 0,80 $ Gemini, kein Meshy).

## Was der Laptop braucht (alles vorhanden)

1. Den Branch `story-akt1`.
2. Den Ordner `classic/` im Repo (nicht in Git): `classic/models.txt`, `classic/remake/models/red/*.json`,
   `classic/hd/models/texture4/`.
3. Blender 5.2 unter `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` (das Skript findet es dort, sonst
   `BLENDER` setzen).
4. Python: auf dem Laptop ist keins im PATH. Es geht mit
   `C:/Users/marvi/AppData/Local/Google/Cloud SDK/google-cloud-sdk/platform/bundledpython/python.exe`. Es hat weder
   numpy noch Pillow; alle Bildarbeit läuft deshalb in Blenders Python.
5. Gemini über Vertex: `gcloud auth application-default login`, Projekt-ID in `renders/prologue/tripo/vertex-project.txt`.
   Ein neu gezeichnetes Blatt kostet etwa 0,14 $ (gemini-3-pro-image), eine Prüfung 0,02 bis 0,04 $. Die Rechnung
   steht in `renders/prologue/tripo/spend.json`.

## Regeln für die Arbeit

- Commit und Push nur, wenn der Nutzer es sagt, und jedes Mal fragen.
- Die Dateien der Prolog-Sitzung und die rund 540 `.import`-Dateien, die sich nur in den Zeilenenden geändert haben,
  nicht committen.
- Blender-Skripte mit `--python-exit-code 1` starten, sonst melden Skriptfehler trotzdem 0.
- Jede Rasse hat eine Zweitfarbe, nicht nur ihre Panzerfarbe (Nutzer 2026-12-08: „nimm die Sekundärfarben in
  die HD-Rework-Arbeitsanweisungen mit auf“). `style/races.txt` hält sie fest, abgelesen an den Rassen-Texturen
  des Originals:
  - Rot mit Gelb, Orange und Gold;
  - Blau mit Rot und Weiß;
  - Grün mit Rot und Leuchtgrün, oft als Tarnmuster;
  - Gelb mit Dunkelblau bis Schwarz und Violett.
- Was daraus folgt:
  - Gemini zeichnet die rote Fassung. Gelbe und orange Stellen bleiben darin kleine, abgesetzte Details; dafür
    gibt es eine neue Zeile in `style/rules.txt`.
  - In den anderen Rassen bekommen diese Details die Zweitfarbe der Rasse.
  - `race-recolour.ps1` färbt seit 2026-12-08 („Ja, einbauen“) auch die Zweitfarbe um:
    - kräftig gelbe und orange Stellen (Farbton 35–62°, auslaufend bei 28 und 72°, satt und hell): bei Blau und
      Grün rot, bei Gelb dunkelblau;
    - Rost, Schmutz, Gold, Ocker und Stahl bleiben;
    - `-ArmourOnly` färbt wie vorher nur die Panzerung.
  - Gelaufen ist das nur für die Karten des Reaper 3; im Studio geprüft (`studio-second`). Die alten Fassungen
    liegen in `albedo-before-second/`.
  - Danach (Nutzer: „Ja, alle neu färben“) liefen alle Karten in `classic/meshy/textures` mit `-Force`: 399 Karten.
    - Sichtbar geändert haben sich 146 der 310 Rassenkarten, die es vorher gab: Gelb und Orange, etwa das orange
      Gesicht des Commander 4, Warnstreifen der Waffen und Gebäude-Details.
    - Zu sehen ist das an den Maschinen aus `classic/built` und an den Meshy-Modellen (`MACHINES_MODEL_SET=meshy`,
      Kapsel im Prolog). Die übrigen HD-Maschinen sind die aus Overhauled mit den Rassen-Texturen des Originals.
    - Die Karten von vorher, soweit Git sie nicht hat, liegen in `renders/race-maps-before-second/`.
  - Warnstreifen bleiben gelb-schwarz (Nutzer: „Ja, gelb lassen“).
    - `race-recolour.ps1` misst jede zusammenhängende gelbe Fläche. Ein langes, schräg liegendes Band (22–68°,
      mindestens doppelt so lang wie breit) behält mit zwei Pixeln Rand seine Farbe.
    - Ist ein Bild überwiegend aus solchen Bändern, bleibt all sein Gelb.
    - Ordner mit `stripe` im Namen (`forged-stripes`) färbt es nur in der Panzerung um.
    - Geprüft: Die Klappen des Commander 5 (`hv-flaps`) bleiben gelb, die Lichter des Reapers werden rot.
    - Nicht erkannt werden Streifen, die in einem Atlas in kleine, gedrehte Inseln zerschnitten sind: die Werferenden
      des Meshy-Knight 4 und ein Teil von `administrator-5-commander-r_hv-klappen`. Beim Bau der Rassen des
      Commander 5 dort von Hand nachbessern.
  - Falle: Kompiliert der C#-Teil von `race-recolour.ps1` nicht (Windows PowerShell 5.1 kennt zum Beispiel keine
    Tupel), lief das Skript früher weiter und speicherte die Rassenkarten ungefärbt. Jetzt bricht es ab.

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

## Reaper 2 mit Gatling (2026-12-17)

- `AGGRESSOR_2_ASSASSIN_L_AUTO_CANNON`, 7.240 Dreiecke, in allen vier Rassen in `classic/built`, nicht committet. Das Rig ist
  auf den Millimeter das des Reaper 3, der Rumpf des Originals dasselbe Netz; nur steht rechts statt des Arms ein spitzer
  Stumpf mit hoher Antenne. Kein Tripo-Lauf nötig, Gemini etwa 1 $.
- `reaper2_built.py -- classic classic/built/models/red/<id>.json renders/hd-parts/<id>/built` übernimmt Becken, Beine, Gatling
  und Rumpf vom Reaper 3, schneidet den rechten Arm an der Rumpfseite ab und baut Verschlussplatte, Stumpf und Antenne.
  Danach: `fit_piece.py classic <id> fplat <fplat/painted/model.glb> --turn 270`, `fin_spinners.py` (Werte wie beim
  Reaper 3), `matt_paint.py`, `flat_parts.py`, `race-recolour.ps1 -Only aggressor-2-assassin-fplat,…-stub,…-mast -Force`,
  `race_built.py`.
- Gemalt: `repaint_views.py sheet/lay` für `stub` und `mast` (Prompts in `renders/hd-parts/<id>/stub|mast`). In der
  Seitenansicht ließ Gemini den Stachel weg, dort stehen die Grundfarben (`stub/paint-1b.png`). `amber_hue.py` schob das
  Orange auf den Hauston, sonst färbt `race-recolour.ps1` nur halb um.
- Augenkasten: mit dem fertigen Kasten des Reaper 3 als zweitem Bild malte Gemini einfach diesen ab (drei Augen). Ohne
  Vorbild gut; was an den Seiten überstand, ist auf den Umriss der Vorlage zurückgeschnitten (`fplat/chosen.png`).
- Gatling am Arm (Nutzer 2026-12-17: "noch schwebend und nicht ganz am Arm dran"), Reaper 2 und 3: zwischen Trommel und Arm
  lagen 20 cm Luft, schon im Original. `gatling_built.py` baut jetzt einen Trichter von der Trommel bis in den Arm
  (`neck`), bemalt mit der schon vorhandenen Rückplatte. Mit dunkler Bemalung las er sich im Spiel als offenes Loch, mit
  mehr als etwa 22 cm Radius am Arm schaut er außen heraus. Reaper 3 steht damit bei 7.997 Dreiecken.
