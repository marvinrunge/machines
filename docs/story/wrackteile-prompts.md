# Wrackteile für das Trümmerfeld: Liste und Prompts für Meshy

Was heute um den Pod und über die Ebene von Wracköde liegt, sind die Requisiten des Prologs in groß: Kisten, Fässer,
Hüllenplatten, Träger, Generatoren, Rohrstränge (`tools/planet-maker/wrackoede.py`, `DEBRIS` und `STERN_DEBRIS`). Sie
sehen aus wie abgestellt, nicht wie aus einem Schiff gerissen, das aus dem Orbit gefallen ist. Diese Liste ist der
Vorschlag für neue Teile, die verkohlt, zerrissen und halb im Sand versunken sind. Noch ist nichts davon erzeugt.

## Was alle Teile gemeinsam haben

- **Zustand:** durch den Wiedereintritt gegangen und aufgeschlagen. Ruß und schwarz verbrannter Lack, Anlauffarben im
  blanken Metall (blau, violett, strohgelb), ausgefranste Risskanten, nach außen gebogene Spanten, geschmolzene Tropfen
  und Nasen an den Kanten, herausgerissene Kabel und Leitungen. Nichts ist heil, nichts steht gerade.
- **Im Sand:** jedes Teil hat eine flache Unterseite, die schräg durch das Teil geschnitten ist, als stecke es im Boden.
  So lässt es sich ohne Lücke aufsetzen und in den Sand drücken.
- **Farben:** das dunkle Blaugrau der heutigen Hüllenplatten als Grundton, darüber Ruß; an wenigen Stellen Reste der
  roten Markierungen des Schiffs. Kein Leuchten im Modell: Glut und Feuer legt das Spiel selbst darüber (wie beim Pod
  im Landefilm und bei den Feuern am Wrack).
- **Technik:** Spielmodell mit PBR-Texturen (2K), 8.000 bis 20.000 Dreiecke je Teil, die drei großen Landmarken bis
  40.000. Maße in Metern wie unten. Namen `wreck_<name>`, damit sie neben den alten Requisiten liegen können, bis die
  Karte umgestellt ist.
- **Weg:** für die großen Teile erst ein Bild (Storyboard-Werkzeug, `tools/storyboard`, mit dem gemeinsamen Stil), dann
  Meshy Bild-zu-3D (`tools/meshy/meshy_gen.py`); für die kleinen reicht Text-zu-3D. Die Prompts sind englisch.

Der gemeinsame Schluss für jeden Prompt:

> Wreckage of a crashed spaceship after atmospheric re-entry: charred black soot, burnt and blistered paint over dark
> blue-grey hull metal, heat-tinted bare steel (blue, purple and straw tempering colours), torn ragged edges, ribs bent
> outwards, melted drips along the edges, ripped cables and pipes hanging out. Half buried: the underside is cut flat at
> a slant. No glow, no fire, no smoke, no ground. Realistic game asset, PBR textures, single object, neutral background.

## A. Hülle und Struktur (ersetzen `debris_panel` und `debris_beam`)

| Name | Maße | Was es ist |
|---|---|---|
| `wreck_hull_plate` | 12 × 9 × 2 m | Hüllenplatte, in der Mitte geknickt, die Spanten an der Innenseite stehen frei, eine Ecke zu einer Rolle aufgebogen. Zwei Varianten: Außenseite oben (Hitzeschutzkacheln, teils abgeplatzt) und Innenseite oben (Spanten, Kabelkanäle). |
| `wreck_rib_arch` | 14 × 3 × 9 m | Ein Stück Ringspant, das wie eine Walrippe aus dem Sand ragt, oben abgebrochen, mit Resten der Beplankung. |
| `wreck_bulkhead_door` | 7 × 2 × 6 m | Herausgerissenes Schott mit Drucktür: die Tür halb offen, verzogen, der Rahmen gestaucht. |
| `wreck_truss` | 22 × 4 × 4 m | Fachwerkträger, einmal verdreht und in der Mitte geknickt, ein Ende zu einem Klumpen geschmolzen. |
| `wreck_porthole_strip` | 10 × 2 × 4 m | Streifen Außenhaut mit drei geborstenen Bullaugen, das Glas zu Tropfen gelaufen. |
| `wreck_heat_tiles` | 8 × 8 × 1 m | Feld sechseckiger Hitzeschutzkacheln auf ihrem Träger, ein Drittel fehlt, der Rest gesprungen und verglast. |

Prompt-Beispiel für `wreck_hull_plate`:

> A large torn panel of a spaceship's outer hull, 12 m by 9 m, buckled along its middle, lying at a slant. Its inner
> side shows a grid of structural ribs and broken cable ducts; one corner is curled up into a roll like a peeled tin.
> Hexagonal heat shield tiles on the outer side, a third of them broken off.

## B. Antrieb und Technik (ersetzen `generator` und `pipe_run`)

| Name | Maße | Was es ist |
|---|---|---|
| `wreck_engine_bell` | 9 × 9 × 7 m | Triebwerksglocke, schräg im Sand, der Rand eingedrückt und gerissen, innen schwarz, außen die Kühlrohre aufgeplatzt. |
| `wreck_fuel_tank` | 10 × 5 × 5 m | Treibstofftank, der Länge nach aufgeplatzt und aufgeklappt wie eine Dose, die Prallbleche innen sichtbar. |
| `wreck_radiator` | 11 × 6 × 3 m | Radiatorfläche, wie eine Ziehharmonika zusammengeschoben, die Lamellen verschmolzen. |
| `wreck_pump_knot` | 6 × 5 × 4 m | Knoten aus dicken Rohren mit Ventilen und einem Pumpengehäuse, die Rohre abgeschert, eins platt gedrückt. |
| `wreck_generator_burnt` | 9 × 9 × 6 m | Der Generator, ausgebrannt: Gehäuse aufgerissen, die Wicklungen liegen frei und sind zu Klumpen verbacken. |
| `wreck_cable_tangle` | 7 × 6 × 3 m | Armdicke Kabelbündel, abgerissen und wie Wurzelwerk verknäult, die Isolierung weggebrannt, an einem Ende ein Verteilerkasten. |

## C. Fracht und Inneres (ersetzen `crate_large` und `barrel`)

| Name | Maße | Was es ist |
|---|---|---|
| `wreck_container_burst` | 6 × 4,5 × 4 m | Frachtcontainer, eine Seite nach außen aufgerissen, eine Tür hängt an einem Scharnier, innen verkohlte Reste der Ladung. |
| `wreck_container_crushed` | 6 × 5 × 1,5 m | Derselbe Container, flach gestaucht und zur Hälfte im Sand. |
| `wreck_barrels` | 5 × 4 × 2,5 m | Drei Fässer als ein Teil: eins aufgeplatzt mit erstarrter Schlacke davor, eins platt, eins angeschmolzen. |
| `wreck_rack` | 7 × 3 × 5 m | Lagergestell, umgeknickt, die Kisten darin zu einer Masse verschmolzen. |
| `wreck_walkway` | 9 × 3 × 3 m | Stück Laufsteg mit Gitterrost und Geländer, das Geländer aufgebogen, ein Ende senkrecht im Sand. |
| `wreck_clamp_arm` | 6 × 3 × 5 m | Abgerissener Arm einer Wartungsklammer mit ihrem Greifer, wie sie im Prolog die Maschinen halten. Gehört zur Geschichte: aus solchen Klammern kommen in Akt 2 die Rekruten. |
| `wreck_console` | 3 × 2 × 2 m | Bedienpult, der Schirm geborsten, die Tastenfelder zerlaufen. |

## D. Maschinenreste

| Name | Maße | Was es ist |
|---|---|---|
| `wreck_grunt_torso` | 3 × 3 × 2 m | Rumpf eines Grunt ohne Ketten und ohne Kopf, schwarz gebrannt: Maschinen, die es nicht aus dem Schiff geschafft haben. |
| `wreck_track_unit` | 4 × 1,5 × 1,5 m | Ein einzelnes Kettenlaufwerk, die Kette gerissen und abgerollt. |
| `wreck_turret` | 5 × 5 × 4 m | Nahbereichsgeschütz des Schiffs mit seinem Sockel, das Rohr krumm, die Panzerhaube aufgesprengt. |
| `wreck_crane_claw` | 8 × 4 × 6 m | Greifer und Unterarm des Hangarkrans, die Finger gespreizt, halb versunken. |

## E. Landmarken (wenige, groß, zur Orientierung auf den langen Wegen)

| Name | Maße | Was es ist |
|---|---|---|
| `wreck_hull_ring` | 34 × 16 × 30 m | Ein ganzer Ring des Rumpfs, auf der Kante im Sand, innen die Decks als Stufen: man kann hindurchfahren, und er gibt Deckung. |
| `wreck_fin` | 24 × 4 × 20 m | Stabilisatorflosse, die wie eine Haifischflosse aus einer Düne ragt, die Vorderkante weiß verglüht. |
| `wreck_boom` | 30 × 3 × 12 m | Sensorausleger mit Schüssel, geknickt, die Schüssel zerknüllt. |

## F. Kleinzeug und Einschläge

| Name | Maße | Was es ist |
|---|---|---|
| `wreck_shards` | je 1 bis 2 m | Sechs Splitter als ein Satz (Blechfetzen, Rohrstück, Bolzen, Kachel, Trägerstück, Kabelende) zum Streuen um die großen Teile. |
| `wreck_slag` | 3 × 3 × 1 m | Zu schwarzem Glas verbackener Sand mit eingeschlossenem Metall: liegt, wo etwas Heißes eingeschlagen ist. |
| `wreck_fall_a`, `_b`, `_c` | 5 bis 8 m | Drei kompakte Brocken für die Trümmer, die im Spiel vom Himmel fallen (`SkyPiece`): rundum ansehnlich, weil sie sich im Flug drehen, ohne flache Unterseite. Heute nimmt das Spiel dafür einen Träger oder eine Hüllenplatte. |

## Wohin sie kommen

- **Um den Pod und auf der Ebene** (`DEBRIS` in `tools/planet-maker/wrackoede.py`): A, B und C ersetzen die sechs alten
  Sorten eins zu eins; die Größen oben passen zu den Feldern, die der Generator ihnen freihält.
- **Am Heckfeld** (`STERN_DEBRIS`, `STERN_FENCE`): dieselben Teile; als Sperre taugen `wreck_truss`, `wreck_hull_plate`
  und `wreck_container_crushed`.
- **Landmarken:** zwei bis drei von Hand gesetzt, an den Wegen zum Friedhof, zum Funkmast und zum Krater.
- **Einschläge:** `wreck_slag` und die `wreck_fall`-Brocken bleiben liegen, wo ein Trümmerteil heruntergekommen ist.

## Reihenfolge

Zuerst die sechs Teile, die heute am meisten stören, weil sie am Pod im Bild sind: `wreck_container_burst`,
`wreck_container_crushed`, `wreck_barrels`, `wreck_hull_plate`, `wreck_truss`, `wreck_generator_burnt`. Dann die drei
`wreck_fall`-Brocken für den Trümmerregen. Der Rest nach Geschmack.
