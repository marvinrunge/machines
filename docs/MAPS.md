# Neue Karten für den Story-Modus – Vorgehen (Vorschlag)

> Status: Entwurf, noch nichts gebaut. Er beruht auf einer Bestandsaufnahme des Codes vom 2026-11-20 (Stellen unten
> verlinkt). Ziel ist eine **Kartenschmiede**: ein Ablauf, der aus einer Beschreibung eine spielbare, schöne Karte macht.
> Die KI plant, entwirft und prüft. Feste Werkzeuge rechnen, damit jede Karte reproduzierbar ist und online bei allen Spielern
> gleich aussieht.

## Was eine Karte heute ist

Ein Planet besteht aus den Textdateien des Originals in `data/original/models/planet/<p>/` und aus dem, was der Exporter aus der
eigenen Spielkopie zieht (`classic/planets/<p>/`, nicht im Repo):

| Datei | Inhalt | Wer liest sie |
|---|---|---|
| `<p>.psf` | Kachelgitter: Größe, Kachelmaß (30–300 m), pro Kachel ein Original-Mesh | `SurfaceParser`, Größe der Welt |
| `<p>.csp` | **Hindernis-Polygone** (Fels, Wasser). Daraus allein entsteht die Begehbarkeit | `NavGrid` (4-m-Zellen) |
| `<p>.env` | Sonne, Nebel, Farben, Himmel | `EnvironmentParser` |
| `heights.bin` | Höhengitter, Kopf mit Spalten, Zeilen, Abstand (bisher immer 4 m) | `HeightField`, `TerrainHeights` (Sicht und Schuss) |
| `terrain.json` | die Original-Kacheln als ein Mesh mit BMP-Texturen | `TerrainBuilder` |
| `artefacts/*.json` | Requisiten des Planeten | `ArtefactMesh` |
| `.scn` | Szenario: Einheiten, Gebäude, `ARTEFACTS` (sichtbar oder mit Kollision) | `ScenarioParser` |

Der Überholt-Look malt den Boden selbst. Dafür liest er aber die Farben der Original-BMPs (`TerrainMaterials.Classify`), und er
kennt nur Planeten-Familien, die im Code stehen. Auch Himmel, Wetter und Steine hängen an Planetennamen in festen Tabellen.

## Wo das Original schwach ist, und was wir besser machen

| Original | Neu |
|---|---|
| Kleine Karten (oft 1,6 km), grobe 80-m-Kacheln, Hügel aus wenigen Dreiecken | Größere Karten, feinere Höhen (2 m statt 4 m prüfen), Geländeformen mit **Erosion**: Rinnen, Schuttkegel, Terrassen, ausgewaschene Canyons |
| Boden aus wiederholten BMP-Kacheln | **Materialien aus der Form berechnet**: Neigung, Höhe, Krümmung, Wasserfluss, Feuchte → Sand, Kies, Fels, Schnee, Gras, Asche |
| Begehbarkeit von Hand als Polygone gezeichnet, passt nicht immer zum Bild | Hindernisse **automatisch aus dem Gelände** (Steilheit, Wasser), immer deckungsgleich mit dem, was man sieht |
| Wenige, kleine Requisiten | **Meshy-Requisiten** für jeden besonderen Ort, dazu verstreute Natur (Steine, Pflanzen) aus dem Bestand |
| Karten fürs RTS, ohne Geschichte | Karten **nach dem Story-Board**: Wahrzeichen, Sichtachsen, Engstellen, Verstecke, Wege für die Ego-Sicht |
| Feste Tabellen pro Planet im Code | Eine Datei `look.json` pro neuem Planeten (Himmel, Wetter, Materialfamilie, Licht) |

## Die Kartenschmiede in sieben Schritten

```
Story-Board ─► 1 Karten-Brief ─► 2 Skizze ─► 3 Höhen ─► 4 Materialien ─► 5 Hindernisse ─► 6 Requisiten ─► 7 Szenario
                 (Claude)          (Gemini)    (Werkzeug)   (Werkzeug)       (Werkzeug)        (Gemini → Meshy)   (Claude)
                                                    ▲                                                                  │
                                                    └──────────────── 8 Prüfen: Bilder, Wege, Review ◄─────────────────┘
```

### 1. Karten-Brief (Claude)

Aus den Szenen eines Akts schreibt Claude eine `map.json`: Größe, Biom, Tageszeit und Wetter, dazu eine Liste von **Orten**
mit Art und Zweck. Beispiel Akt 1: Absturzkrater mit Wrack, Landeplatz des Pods, Ebene mit dem Friedhof, Canyon, Tagebau,
Grat mit Funkmast. Für jeden Ort steht fest, wie groß er ist, wie er erreichbar ist, wer ihn sieht, und welche Szene dort spielt.
Dazu kommen Regeln: Vom Pod aus muss die Rauchsäule sichtbar sein. Zwischen Pod und Krater liegen mindestens zwei Wege. Der
Canyon hat eine Engstelle, durch die nur kleine Maschinen passen.

### 2. Skizze (Gemini)

Gemini zeichnet aus dem Brief eine **Draufsicht** (Kartenskizze mit Höhen als Schattierung) und Konzeptbilder der wichtigsten
Orte. Die Draufsicht ist ein Entwurf zum Abnicken, nicht die Karte selbst. Aus ihr liest Claude die grobe Lage der Orte und
gleicht sie mit dem Brief ab. Ein zweiter Versuch, der getestet werden sollte: Gemini malt direkt eine **Graustufen-Höhenkarte**,
die nur als grobe Vorform dient. Die Feinform kommt in jedem Fall aus Schritt 3.

### 3. Höhen (Werkzeug, von der KI gesteuert)

Ein neues Werkzeug `tools/mapgen` (Python oder C#, mit festem Startwert, also immer gleich) baut das Gelände aus **Bausteinen**,
die Claude mit Parametern setzt:

- Grundform: Ebene, Hügelland, Hochplateau, Dünen, Eisfeld (Rauschen in mehreren Größen).
- Stempel: Krater (Wall, Auswurf, Zentralberg), Canyon entlang einer Kurve, Tafelberg, Grat, Senke, Tagebau mit Terrassen,
  Flussbett, Klippenkante.
- Danach **Erosion** (Wasser und Hangrutsch), damit es nicht nach Rechenmuster aussieht. Sie liefert auch Fluss- und Schuttkarten
  für Schritt 4.
- Orte, die eben sein müssen (Pod, Basisplatz, Bauflächen fürs RTS), werden am Ende geglättet und geschützt.

Ausgabe: `heights.bin` im gewohnten Format. Den Abstand liest der Code schon aus der Datei. Ob 2 m durch Verfeinerung, Himmelssicht
und Bodenbewuchs sauber laufen, wird geprüft (`TerrainGeometry.Refine` rastet heute auf 4 m ein).

### 4. Materialien (Werkzeug)

Aus Neigung, Höhe, Krümmung, Erosion und Feuchte entsteht eine **Materialkarte** (Gewichte für bis zu vier Materialien plus Fels).
Der Biom-Eintrag aus dem Brief wählt die Familie, zum Beispiel Wüste: Sand, Kies, roter Fels, Salzkruste. Neu im Spiel: ein Weg,
der eine solche Materialkarte direkt liest, statt die Farben der Original-BMPs zu raten, und der den Boden aus `heights.bin` baut,
ohne `terrain.json`. Wasser und Lava bekommen ihre Flächen aus derselben Karte. Gras und Steine streut `GroundScatter` wie heute.

### 5. Hindernisse und Planetendateien (Werkzeug)

- `.csp`: Hindernis-Polygone werden **aus dem Gelände berechnet** (zu steil, Wasser, tiefe Senken), die Umrisse geglättet und
  vereinfacht. So passen Bild und Begehbarkeit immer zusammen.
- `.psf` mit Kacheln ohne Original-Mesh, `.env` aus einer Vorlage pro Biom, `look.json` für Himmel, Wetter und Licht.
- Neue Planeten liegen im Repo (zum Beispiel `data/planets/<p>/`), nicht in `classic/`, weil online alle denselben Boden brauchen.
  Dafür muss `GameData.LoadPlanet` auch dort suchen.

### 6. Requisiten (Gemini → Meshy)

- Für jeden besonderen Ort eine Liste eigener Modelle: das Wrack des Mutterschiffs, alte Pods, der Funkmast, Ruinen der Erbauer.
- Gemini zeichnet ein Blatt pro Modell, Meshy macht daraus ein Modell. Das ist der bekannte Weg der Gebäude und Waffen. Die
  Grenzen der Meshy-Läufe (eine Bitte pro Blatt) gelten weiter.
- Ins Spiel kommen sie als Artefakte: Kollision und Zerstörbarkeit gibt es schon (`ACTIVE` mit `BOUNDARY`). Neu ist nur, GLB-Modelle
  als Artefakt zu laden (`Scenery` kann GLB schon lesen, nur über eine feste Liste).
- Kleinzeug (Steine, Büsche, Trümmer) kommt aus dem vorhandenen Bestand und wird nach der Materialkarte verstreut.

### 7. Szenario (Claude)

Claude setzt nach dem Brief Pod, Gegner, Patrouillen, Beute und Auslöser in eine `.scn` und trägt die Karte in `data/maps/maps.txt`
ein. `tools/showcase-map.py` ist dafür der Anfang.

### 8. Prüfen

Jede Karte durchläuft automatisch:

- **Bilder:** Draufsicht, Minimap und fünf bis zehn Blicke aus Bodenhöhe von den Orten des Briefs, im Spiel aufgenommen
  (`MACHINES_SCREENSHOT`).
- **Wege:** Ein Test fragt die Wegsuche, ob alle Orte erreichbar sind, ob die Engstelle wirklich eng ist und ob es die zwei Wege
  gibt.
- **Regeln des Briefs:** Sichtlinien (sieht man die Rauchsäule?), ebene Bauplätze, Größen.
- **Review:** Claude vergleicht die Bilder mit der Skizze und dem Brief und schlägt Änderungen an den Parametern vor. Am Ende
  kommt eine Seite für dich, wie bei den Gebäuden, mit deinem Urteil pro Karte.

Danach geht es zurück zu Schritt 3, bis die Karte steht. Weil alles aus Brief und Parametern entsteht, ist jede Änderung ein
kleiner Eingriff und kein Neuanfang.

## Innenlevel

Das Mutterschiff im Prolog, das Wrack, das Relais und das Refugium sind keine Geländekarten, sondern **Decks**: ein Raster
aus Zeichen, 1 m pro Zeichen (`data/planets/<karte>/<karte>.deck`, Legende am Kopf von `prolog.deck`), mit Türen, Markern,
Zonen und Lichtern. Daraus schreibt `tools/deck/deck.mjs` die Hindernisse (`.csp`), das Szenario (`data/maps/<karte>.scn`),
ein Übersichtsbild und den Bericht, wer wohin kommt (`docs/story/deck/<karte>.png`, `-reach.txt`). Das Spiel zeichnet ein Deck
mit dem Baukasten des Prologs.

### Die Decks der Akte nach dem Prolog (vorbereitet 2026-12-03)

Für alle Innenlevel der Akte 2 bis Finale liegt ein **Greybox-Deck** vor: Räume, Wege, Türen, Engstellen, Marker für die
Orte der Handlung, Lichter. Noch ohne Skript, Gegner und eigene Requisiten. Jedes entsteht aus einem Raumplan
(`tools/deck/plans/<karte>.plan`, eine Zeile pro Raum, Tür, Marker) mit `tools/deck/build.mjs`; danach ist das Deck die Datei,
die man ändert. Die Abschnittsnummern der Räume (`section=`) sind die Zeilen des Akts in STORY.md.

| Akt | Karte | Größe | Was sie ist |
|---|---|---|---|
| 2 | `bucht` | 300 × 210 | „Abgerissen“: das abgerissene Hüllenstück mit der Wartungsbucht. Riss, eingedrückter Gang (L-7 kriecht um die Tür), Bucht mit sechs Klammern (die ersten Rekruten), Leitstand, Ladehalle mit dem Tor, durch das der Trupp der Überlebenden kommt. |
| 2 | `wrack` | 630 × 420 | „Der Riss“ und die Mitte von „Drei Teile“: **das Deck des Prologs, zerbrochen** (gebaut auf `prolog.deck`). Bug im Westen, Heck im Osten. Einstieg unter Bucht 7, die Bruchstelle im Rücken des Schiffs als Knoten, von dort die Wege zu `exit_bug`, `exit_reaktor`, `exit_heck`. Rechnerkern ausgebrannt, Frachtraum durcheinander, Pod-Bucht aufgerissen. |
| 2 | `heck` | 480 × 270 | Das Heck mit dem Triebwerk und dem Schlepper (Bosskampf). |
| 2 | `reaktor` | 420 × 300 | Das Reaktordeck: Strom umleiten, Kühlung fluten, Räume abriegeln. |
| 2 | `bug` | 480 × 300 | Der Bug: Schleichen, Navigationskern, die Kopie des Rechners, der Löscher und die Flucht durch die Enge. |
| 3 | `schiff` | 240 × 180 | Das eigene Schiff von innen: Pod als Mitte, Brücke mit Sternkarte, Hangar, Werkbank, Triebwerk, die Nische des Navigationskerns (nur durch Kriechschächte) für „Das Echo“. |
| 3 | `huelle` | 480 × 360 | Die Außenhaut des Relais im Vakuum: Andockring, Antennenwald im Schatten, Radiatorfeld in der Sonne, drei Schüsseln an Auslegern, sieben Drohnenrunden, zweite Schleuse für das Enterkommando. |
| 3 | `relais` | 480 × 360 | Das Relais der Erbauer von innen, auf beiden Achsen gespiegelt: Archiv und Leitstelle im Norden, Funkhalle und Logbuch im Süden, Ring um das Herz (ein einziger Zugang für „Mithören“), Ostschleuse für den lauten Abgang. |
| 4 | `frachter` | 420 × 240 | Glut: das Wrack des Bergbaufrachters. Glühende Strecken zum Umgehen, Flammenwerfer, Laderaum mit dem Reaktorkern und einem Hecktor, durch das später der Goliath passt. |
| 4 | `hainruine` | 330 × 270 | Hain: Ruine der Erbauer um einen Innenhof voller Dornenhecken (Tore `dornen_*` für den Flammenwerfer), Archiv („Winterhalle“), Schlüsselkammer mit dem Altschlüssel, Kodekammer mit den Startcodes. |
| 4 | `wachtstation` | 300 × 270 | Wacht: Abwehrstation der Erbauer. Ringgang um das Herz, Erbauer-Terminal für den Altschlüssel, Zielraum der Ionenkanone, Kartenraum mit der Karte des Eisplaneten. |
| 4 | `fabrik` | 420 × 300 | Schmiede: die verlassene Fabrik. Klein hinein (Pforte, Presswerk, Kraftwerk), groß hinaus: der Goliath in der Montagehalle und sein Weg durch 28 m breite Tore. |
| 4 | `silo` | 300 × 300 | Feste: das Silo. Raketenschacht in der Mitte, Ringstraße in der Breite des Goliaths bis zum Reaktorraum, Startleitstand. |
| 5 | `refugium` | 900 × 600 | Der Bunker unter dem Eis: verschütteter Eingang, Schleuse, Stahltür (oder der Umweg über die Eishöhlen), Rotunde mit vier Schalträumen für den Notstrom, vier Kapselsektoren an vier Leitungen, die erste Kapsel, Reaktorhalle, Lastenaufzug nach oben. |
| 5 | `eishoehlen` | 480 × 360 | Der lange Umweg ohne Goliath: Höhlen ohne gerade Linie, Eispfropfen, gefrorener See, Spalte mit Steg, zurück durch einen Kältestollen der Erbauer. |
| Finale | `quelle` | 480 × 360 | Die Leitstelle des Erbauer-Netzes: Wartehalle als Echo des Prologs, Ring mit Geschützen und Sperren, die Kammer der Quelle mit dem Terminal der drei Enden. |

Anlaufen lässt sich jede Karte mit `MACHINES_STORY=<karte>`: Das Trio steht am Start, und weil das Kapitel noch kein Skript
hat, stehen alle Türen offen. Das Bild von oben schreibt `MACHINES_DECK_MAP` (siehe DEVELOPMENT.md).

**Die Karten von Akt 2 hängen zusammen.** Ein Ausgang ist eine Zone mit `to=<karte>` und, wenn das Trio drüben nicht am
Start herauskommen soll, `at=<eingang>`; der Eingang sind drüben die drei Marker `arrive_<eingang>_l7`, `_ike`, `_bob`.
Tritt L-7 in einen offenen Ausgang, endet das Kapitel als „verlassen“ und das Spiel lädt die nächste Karte (StoryExits;
in einem Kapitel ohne Skript sind die Ausgänge von Anfang an offen, ein Skript öffnet sie mit der Marke `exits_open`).
`MACHINES_STORY=wrack,at=heck` startet direkt an einem Eingang.

| Von | Ausgang | Nach |
|---|---|---|
| `bucht` | Ladetor (`exit_recruits_zone`) | `wrack`, Start am Riss. Stellvertreter für „Brückenkopf“ draußen, die Karte fehlt noch |
| `wrack` | Bugschott, Heckschott, Schacht | `bug`, `heck`, `reaktor`, jeweils deren Start |
| `heck` | zurück am Einstieg | `wrack` am Heckschott (`arrive_heck`) |
| `heck` | Hüllenriss | `wrack`, Start am Riss (der Weg außen herum, die Karte fehlt noch) |
| `reaktor` | zurück am Schachtfuß | `wrack` am Schacht (`arrive_reaktor`) |
| `reaktor` | Lastenlift | `wrack` im Lastenlift des Frachtraums (`arrive_lift`) |
| `bug` | zurück am Einstieg, Notluke | `wrack` am Bugschott (`arrive_bug`) |

Die Karten ab Akt 3 haben noch keine Ausgänge. Ein solcher Gang zwischen Karten rührt den Spielstand nicht an.

**Jede Karte hat ihr eigenes Licht** in `data/planets/<karte>/<karte>.look` (Format in `game/scripts/DeckLook.cs`):
Grundlicht, Dunst und sein Eigenleuchten, Sichtweite und die Farbe der Ferne, Farbe der Deckenlampen und der Notlampen.
Das ist nur Ansicht, die Simulation weiß davon nichts; ohne Datei gilt das Licht des Prolog-Schiffs. Erste Entwürfe:
Bucht sandig und warm, Wrack staubig, Heck Glut und Rauch, Reaktor giftgrün mit gelben Warnlampen, Bug kalt und blau,
das eigene Schiff warm und am hellsten, die Außenhaut schwarz und klar, das Relais türkis, Frachter und Fabrik orange,
Hainruine grün, Wachtstation im Rot des Mondes, Silo graugrün, Refugium und Eishöhlen hell und eisblau, die Quelle violett.

Was die Decks **nicht** festlegen und noch offen ist:

- **L-7s Größe.** Alle Decks rechnen damit, dass der Locator durch 3 m breite Kriechschächte passt. Nach dem Chassis-Pfad
  des Buchs ist er ab Akt 4 ein Overseer und später ein Commander. Entweder bleibt das Kriechen sein Weg (etwa über einen
  kleinen Körper, in den er wechselt), oder die Engstellen ab Akt 4 werden umgebaut.
- **Material.** Jede Karte ist aus dem Bausatz des Prolog-Schiffs gebaut, nur das Licht ist ihr eigenes. Wände aus Eis,
  Stein oder Erbauer-Technik, der Sternenhimmel über der Außenhaut, Sand und Feuer im Wrack fehlen noch. Die `.env` ist
  überall die des dunklen Schiffs: Drinnen zählt für die Ansicht nur die `.look`, für die Simulation ist es dort Nacht.
- **Akt 4 bis Finale** stehen in STORY.md nur in wenigen Zeilen. Diese Decks sind erste Entwürfe; was erfunden wurde, steht
  im Kopf jedes Plans.
- **Außenkarten.** Die sechs Planeten der Suche (Akt 4) liegen auf Geländen des Originals und sind vorbereitet, siehe
  unten. Der Absturzplanet für Akt 1 und 2, das Eis über dem Refugium und die neue Heimat brauchen eigenes Gelände und
  entstehen mit der Kartenschmiede oben, die noch nicht gebaut ist.

## Die Außenkarten von Akt 4 (vorbereitet 2026-12-03)

STORY.md legt für die Suche fest: „Jeder Planet nutzt ein vorhandenes Gelände.“ Deshalb sind diese Karten keine neuen
Planeten, sondern **Szenarien auf Planeten des Originals**, geschrieben im Format des Originals: Erzfelder, beide Seiten
mit Gebäuden und Maschinen, die Orte der Handlung als Bedingungen (`REACHED_LOCATION`), Sieg und Niederlage als Aktionen,
dazu ein KI-Skript (`.spl`) für die Flotte. Sie laufen als Mission wie die der Kampagne, das Skript allein entscheidet.

| Karte | Gelände | Was sie ist | Gewonnen |
|---|---|---|---|
| `glut` | `gracko` 1080 × 1080 | Der Einstiegsplanet. Landeplatz mit Erz links und rechts, ein Felsriegel, dahinter der Frachter in seiner Felsnische. Ein Bergungstrupp der Flotte schlachtet ihn schon aus. | L-7 am Frachter (innen: `frachter`) |
| `spiegel` | `desspy` 1360 × 1600 | Hochfläche mit dem Landeplatz, ein einziger Weg durch den Canyon am Lager der Elite-Patrouille vorbei und durch das Felsentor zum Wrack des Spion-Locators. Kein Innenlevel. | L-7 am Wrack |
| `hain` | `m_green` 1760 × 1760 | Grüne Ebene mit See. Die Ruine liegt auf einer Hochfläche unter dem Dornengeflecht (ein Ring zerstörbarer Felsbrocken als Stellvertreter); ein Brenntrupp der Flotte arbeitet schon daran. | L-7 an der Ruine (innen: `hainruine`) |
| `wacht` | `m_moon` 2400 × 2400 | Die Station in der Mitte des Kraterfelds, um sie ein Ring alter Geschütze der Erbauer (dritte Seite) mit einer Lücke. Die Flotte belagert sie von Osten. | L-7 an der Station (innen: `wachtstation`) |
| `schmiede` | `m_dales` 1600 × 1600 | **Die RTS-Mission des Akts.** Eine Sammler-Kolonie der Flotte mit Hauptbasis und zwei Förder-Außenposten; sie schickt nach 8, 14 und 22 Minuten Trupps. | Kolonie ohne Schmelze und Pod, dann L-7 am Fabriktor (innen: `fabrik`) |
| `feste` | `fortseig` 900 × 900 | Die Eskorte: der Goliath mit dem Reaktorkern (Stellvertreter: der Gorilla) durch die Wälle der Festung bis ins Silo; eine Besatzung der Flotte hält sie. | Der Goliath am Silo (innen: `silo`) |

Verloren ist jede Karte, wenn L-7 fällt, Feste auch mit dem Goliath.

**Wie sie entstehen.** Jede Karte hat einen Plan, `tools/maps/plans/<karte>.plan`: eine Zeile pro Erzfeld, Ort, Gebäude,
Maschine oder Trupp, Positionen nur als x und y, das KI-Skript der Gegenseite gleich mit dabei. `node tools/maps/build.mjs
<plan>` schreibt daraus `data/maps/<karte>.scn`, `data/maps/<karte>-<seite>.spl` und das Bild `docs/story/maps/<karte>.png`.
Der Bauer setzt die Höhe des Bodens ein und rückt, was in Fels, Wasser, am Hang oder in etwas anderem stünde, auf den
nächsten freien, ebenen Platz (und meldet es). **Geändert wird der Plan, nicht das Szenario.** Den Boden liest er aus der
eigenen Spielkopie (`classic/planets/<planet>/heights.bin`), die Hindernisse aus `data/original`. `node tools/maps/ground.mjs
<planet> <bild.png> [szenario]` zeichnet ein Gelände leer oder mit einem Szenario des Originals: Wo das Original Basen
hinstellt, trägt der Boden auch eine.

Die Bilder liegen wie die Karte im Spiel: x nach rechts, y nach unten. Die Liste der Karten steht in `data/maps/story.txt`
(Szenario, Planet, Titel); im Gefechtsmenü tauchen sie nicht auf. `MACHINES_MISSION=<karte>` startet eine.

**Was diese Karten noch nicht sind:**

- **Kein Held.** Die Geschichte läuft bisher nur auf Decks (`StartStory` verlangt eines). L-7, Ike und Bob stehen hier
  als gewöhnliche Maschinen: L-7 als Overseer 2 (nach dem Chassis-Pfad des Buchs), die beiden als Grunts. Ego-Sicht,
  Signatur, Begleiter und Gespräche fehlen draußen noch.
- **Kein Übergang.** Das Ziel einer Karte ist der Eingang ihres Decks, aber der Sieg endet in der Auswertung und lädt
  das Deck nicht (die Ausgänge der Decks, `StoryExits`, kennen nur Decks).
- **Besetzung ist ein Vorschlag.** Jeder Plan nennt im Kopf, was für die Karte erfunden wurde und wer dort steht. Es sind
  nur Maschinen des Spiels; der Harvester und der Goliath aus STORY.md fehlen, weil es sie im Gefecht nicht gibt.
- **Kein Text, keine Stimme.** Aufgabenlisten, Briefings und Sprachnachrichten des Originals hängen an dessen Dateien;
  die Karten haben keine.
- **Requisiten.** Wrack, Ruine, Station, Fabrik und Silo sind bisher nur Orte auf dem Boden (bei Spiegel der APC, der
  im Original dort liegt, bei Wacht ein Pod).
- **Das Eis** über dem Refugium ist von Akt 4 an erreichbar, gehört aber zu den neuen Planeten.

## Vorschlag für den Anfang

Ein Prototyp für **eine** Karte, den Absturzplaneten aus Akt 1:

1. Brief und Skizze. Das ist schnell, du kannst Lage und Stimmung abnicken.
2. `tools/mapgen` mit Grundform, Krater, Canyon, Tagebau, Grat und Erosion. Dazu die Materialkarte, die `.csp` und die Planetendateien.
3. Im Spiel: neue Planeten aus `data/planets` laden, Boden aus Höhen und Materialkarte bauen, `look.json` statt Tabellen.
4. Das Szenario ohne eigene Requisiten (Wrack und Pods zuerst aus dem Bestand), dann das Prüfen.
5. Erst wenn die Karte trägt: Meshy-Requisiten für Wrack, Friedhof und Funkmast.

## Offen

- **Größe:** Wie groß sollen Story-Karten werden? Über 1,5 km wird die Materialkarte heute gröber, und die Minimap hat 1024 Pixel.
  Beides lässt sich anheben.
- **Feinere Höhen:** 2 m statt 4 m sehen besser aus, kosten aber Speicher und Ladezeit. Das klärt der Prototyp.
- **Gemini-Höhenkarte:** ob ein gemaltes Graustufenbild als Vorform taugt oder nur Chaos bringt. Das klärt ein kurzer Test.
- **Meshy-Budget:** wie viele eigene Modelle pro Karte.
