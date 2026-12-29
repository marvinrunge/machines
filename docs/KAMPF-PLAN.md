# Kampfplan für Wired, Schlacht und Arena

Stand 2026-12-27. **Gebaut ist das Wachsen in der Arena** (Abschnitt 12), der Rest ist Vorschlag. Alle Zahlen sind Startwerte
zum Ausprobieren.
**[offen]** heißt: Das entscheidet der Nutzer. Kampagne und normales Gefecht bleiben beim Original. Die Story bleibt
vorerst beim heutigen Kampf, weil ihre Level darauf abgestimmt sind.

## 1. Ziel

Gewinnen soll, wer besser fährt, zielt und den richtigen Moment wählt. Vier Bausteine, in allen drei Modi gleich:

1. **Wo** du triffst: Panzerung vorn, seitlich, hinten.
2. **Womit** du schießt: jede Waffenfamilie spielt sich anders.
3. **Wann** du handelst: drei Fähigkeiten je Maschinenlinie, alle gezielt, alle für den Gegner sichtbar.
4. **Was** aus dir wird: drei Entwicklungsstufen während der Partie (Arena, Wired).

Grundregeln:
- Kein Zufall bei Durchschlag und Abpraller.
- Alles Starke kündigt sich an und lässt sich ausweichen, blocken oder unterbrechen.
- Niemand wird länger als 1 Sekunde ganz handlungsunfähig. Danach ist er 6 Sekunden gegen Lahmlegen geschützt.

## 2. Fähigkeiten je Linie

Jede Linie hat eine kurze (K), eine mittlere (M) und eine große (G) Fähigkeit. Sie bleiben über alle drei Stufen gleich
und werden stärker, damit man sie wirklich lernt.

### Grunt: der Stürmer (Ideen vom Nutzer angenommen)
| | Fähigkeit | Wirkung | Wartezeit |
|---|---|---|---|
| K | Granate | Bogenwurf bis 35 m, Fläche 6 m und 1,5 m mehr je Ausbaustufe, platzt nach 0,8 s | 8 s |
| M | Schildplatte | 3 s hält eine Platte vorn alles auf, hinten bleibt offen | 14 s |
| G | Sturmangriff | 25 m geradeaus, schiebt Gegner mit; wer gegen Fels oder Mauer prallt, steht 0,8 s | 45 s |

### Reaper: der Duellant (angenommen)
| | Fähigkeit | Wirkung | Wartezeit |
|---|---|---|---|
| K | Seitensprung | 10 m in Stickrichtung, der nächste Schuss danach trifft 30 % härter | 7 s |
| M | Klingenhieb | Kegel 9 m, von hinten doppelter Schaden | 12 s |
| G | Sprung | Satz auf eine Fläche bis 40 m, Landung schadet und bremst; ein Abschuss halbiert die Wartezeit | 50 s |

### Knight: die Festung (vom Nutzer entschieden am 27.12.)
Die große Fähigkeit richtet sich nach der Bewaffnung.

| | Fähigkeit | Wirkung | Wartezeit |
|---|---|---|---|
| K | Düsenbrand | Die Düsenkästen drehen nach vorn und legen eine 20 m lange Feuerspur, die 4 s brennt. Wer darin steht, wird heiß: seine Platten verlieren wie beim Flammenwerfer an Stärke | 10 s |
| M | Energiemantel | 4 s ein Schild rundum, der mitläuft und Schaden bis zu einem Viertel seines Lebens schluckt. Hält er durch, verkürzt der Rest die Wartezeit der großen Fähigkeit. Bricht er, ist der Knight 1 s langsamer | 16 s |
| G mit Mehrfachwerfern | Überladung | 6 s feuern alle Waffen doppelt so schnell, danach 3 s Abkühlung ohne Waffen | 55 s |
| G mit Plasma | Dauerstrahl | 2,5 s ein Plasmastrahl, den man langsam schwenkt; er durchschlägt alles, der Knight steht dabei still | 55 s |

- **Unterschied zum Grunt:** Die Schildplatte des Grunts hält vorn alles auf und hinten nichts. Der Mantel schützt rundum, bricht
  aber, wenn genug Gegner draufhalten.
- **Zusammenspiel:** Düsenbrand macht die Panzerung weich, dann Überladung oder Dauerstrahl.
- **Welche große Fähigkeit gilt:** Die linke Waffe entscheidet. Plasma = Dauerstrahl, alles andere = Überladung (auch
  Heavy Bolter). Nach einem Waffenwechsel beginnt die volle Wartezeit neu, damit man nicht beide nacheinander nutzt.
- **Endstufe (Stufe III):** neuer Knight mit Kopf in der Mitte, zwei Waffenplätzen je Schulter und zwei großen Düsenkästen. Entwurf
  `renders/concepts/endgame/knight6/knight6-eng.png` am 27.12. zum Bauen freigegeben, der Bauch nur halb so hoch. Gebaut in
  `renders/hd-parts/hand-knight6/`, seit 27.12. im Spiel als „Paladin“ (`knight6`, 4400 BMU, ab Welle 28). LT und RT feuern außen, RB die beiden oberen (geplant; heute zielen und feuern die oberen von selbst, `Auto1`/`Auto2`). Die linke äußere Waffe entscheidet über die
  große Fähigkeit. Der Gorilla bleibt nur Boss.

### Ballista: die Artillerie (Ankern und Raketenteppich angenommen)
| | Fähigkeit | Wirkung | Wartezeit |
|---|---|---|---|
| K | Rückstoßschuss (neu, ersetzt den Rauch, **[offen]**) | Schrotladung auf 12 m, wirft den Gegner 6 m und die Ballista 8 m zurück. Ihr Ausweg, wenn ein Reaper kommt | 12 s |
| M | Verankern | wie heute beim Colossus: mehr Reichweite, schnelleres Laden, festere Panzerung, dafür unbeweglich | 2 s Aufbau |
| G | Raketenteppich | Streifen 40 x 12 m, Raketen schlagen nach 1,5 s von vorn nach hinten ein | 55 s |

### Overseer / Commander: der Taktiker
| | Fähigkeit | Wirkung | Wartezeit |
|---|---|---|---|
| K | Störimpuls | Geschoss, markiert den Gegner und sperrt 1,5 s seine Fähigkeiten | 10 s |
| M | Reparaturzone | Kreis 10 m, 5 s, heilt Verbündete; Schaden halbiert die Wirkung | 18 s |
| G | Ionenschlag | markierter Punkt bis 60 m, 1,8 s Vorwarnung, innen sehr hart | 70 s |

### Dozer / Builder / Behemoth: der Baumeister (seit 2026-12-28 auch in der Arena)
| | Fähigkeit | Wirkung | Wartezeit |
|---|---|---|---|
| K | Geschützturm | kleiner Turm, höchstens zwei, 40 s Lebensdauer | 12 s |
| M | Panzerwand | 10 m breite Wand, hält Schüsse und Wege 6 s auf | 18 s |
| G | Alarmstufe | alle eigenen Türme im Umkreis von 40 m reparieren sich und feuern 8 s schneller | 60 s |

### Spione: Spy 3, Spy 5, Phantom (neuer Arena-Held, Ideen vom Nutzer)
Waffe: das **Virus**, das nur Spione tragen. Es zehrt 10 s und springt auf nahe Gegner über.

| | Fähigkeit | Wirkung | Wartezeit |
|---|---|---|---|
| K | Minen legen | drei Minen in einer Reihe, höchstens neun am Boden; Gegner sehen sie erst aus 12 m | 12 s |
| M | Rauch | Wolke 10 m, 5 s; wer drin ist, kann nicht erfasst werden | 16 s |
| G | Übernahme (ab Stufe II) | bis zu vier feindliche Truppen in einem Kreis von 12 m kämpfen 20 s für dich und fallen danach aus. Helden, Türme und der Boss lassen sich nicht übernehmen, Helden verlieren nur 1 s die Zielhilfe | 60 s |

Passend dazu: Vom Virus befallene Truppen zählen bei der Übernahme nicht gegen die Vier.

### Flieger (Boss-Reihe, Hornet, Bumblebee)
| | Fähigkeit | Wirkung | Wartezeit |
|---|---|---|---|
| K | Nachbrenner | wie heute bei der Hornet | 8 s |
| M | Stachelsalve | sechs Stacheln, verfolgen ein Ziel, das man 1 s im Visier hielt | 14 s |
| G | Bombenteppich | Bomben entlang der Flugbahn, 3 s | 55 s |

**Was mit den heutigen Besonderheiten passiert:** Pflug (Old Iron) wird die dickste Frontplatte im Spiel. Ernten
(Harvester), Lauern (Widow), Schatten (Phantom) und das Trupp-Feld (Marshal) bleiben passive Eigenschaften ihrer Stufe.
Türme, Minen, Ortung, Anker und Nachbrenner gehen in den Fähigkeiten oben auf.

**Gekaufte Fähigkeiten** (Vortex, Entladung, Superladung, Verrat, Ionenruf) bleiben im Laden, aber nur noch auf einem Platz.
Das Minenfeld entfällt dort, der Ionenruf für den Commander auch.

### Tasten
| | Kurz | Mittel | Groß | Gekauft | Dash |
|---|---|---|---|---|---|
| Controller | X | Y | B | LB + X | A |
| Tastatur | G | H | J | R | wie heute |

J ist heute „Besonderheit“ und wird dadurch frei. Ob R frei ist, prüft `KeyClashTests`. Halten zeigt die Zielfläche am Boden,
Loslassen löst aus, die Feuertaste bricht ab.

## 3. Wachsen: drei Stufen

Arena: Stufe I ab Level 1, II ab 5, III ab 9 (Höchstlevel bleibt 12). Die große Fähigkeit gibt es ab Stufe II.
Bei jeder Verwandlung wählt man eine von zwei Verbesserungen für eine Fähigkeit.

| Linie | I | II | III |
|---|---|---|---|
| Grunt | Grunt 3 | Sarge | Old Iron |
| Reaper | Reaper 3 | Thresher | Harvester |
| Knight | Knight 4 | Knight 5 | **neue Endstufe** |
| Ballista | Ballista 3 | Ballista 4 | Colossus |
| Taktiker | Overseer 3 | Commander 5 | Marshal |
| Spione | Spy 3 | Spy 5 | Phantom |

- Entschieden vom Nutzer am 27.12.: drei Stufen statt vier; kein Gorilla, kein Baumeister und keine Widow in der Arena.
- Neu zu bauen ist nur noch die Endstufe des Knight. Bis dahin bleibt der Knight 5 auf Stufe III, mit besseren Werten.
- **Colossus umbauen** (Idee vom Nutzer): an den Seiten nur leichte Waffen, oben der drehbare Kopf des Raketenturms
  (`MISSILE EMPLACEMENT 4 LAUNCHER`) mit den beiden Langstreckenraketen. Beide Modelle gibt es in HD. Deren Reichweite von 500 m
  wird in der Arena wie bei allen Waffen gekürzt. Bilder vom Nutzer folgen.
- **Größen** (Nutzer: Knight 4 etwa so hoch wie der Reaper 3, Knight 5 größer, Spione klein): Die Zahlen sind mein Vorschlag, die Höhe ist
  samt Aufbauten gemessen. Sie gelten in Arena, Wired und Schlacht, nicht in Kampagne und Gefecht. Trefferkörper, Kamera und
  Wegbreite wachsen und schrumpfen mit.

| Maschine | heute | neu | Faktor |
|---|---|---|---|
| Knight 4 | 7,5 m | 5,4 m | 0,72 |
| Knight 5 | 6,2 m | 7,1 m | 1,15 |
| Knight-Endstufe | | 9,0 m | |
| Spy 5 | 3,5 m | 4,6 m | 1,3 |
| Phantom | 8,7 m | 6,1 m | 0,7 |

- Overseer und Commander werden eine Linie. Die Spione füllen den freien Platz. Mit dem Baumeister (Nutzer 2026-12-28) sind es sieben Linien.
- Fernkampf- und Nahkampfwaffen ziehen mit um, soweit sie auf das neue Chassis passen (`HeroLoadout.OnChassis`). Was nicht
  passt, geht ins Lager und wird nicht verkauft.
- Verwandelt wird man nicht mitten im Gefecht: Erst wenn man 3 s nichts abbekommen hat oder daheim ist, dauert 1,5 s.
- Der Anteil an Lebenspunkten bleibt gleich. Verwandeln heilt also nicht.
- **Größe:** Der Colossus ist deutlich breiter als die anderen. In der Schlacht bleiben große Bots schon heute hängen. Vor dem
  Einbau wird jede Stufe III auf der Arena-Karte an Toren, Basis und Schrein durchgefahren. Wo es klemmt, wird die Karte
  verbreitert oder die Maschine in der Arena verkleinert.

**Wired:** dieselben Linien. Heute kauft man dort jedes Chassis neu zum vollen Preis. Neu: Das alte Chassis der eigenen Linie wird voll
angerechnet, die Verbesserungen der Fähigkeiten gehen mit. Zu anderen Linien wechseln kann man weiterhin.

### Variante vor dem Match (Arena, vom Nutzer am 27.12.)

Vor dem Match wählt man erst die Maschine, dann ihre Variante. Sie gilt für alle drei Stufen und lässt sich im Match nicht wechseln.

| Maschine | Varianten |
|---|---|
| Grunt | Bolter, Elektroladung oder Flammenwerfer |
| Reaper | Plasma oder Maschinengewehr (Autokanone) |
| Knight | Plasma (große Fähigkeit Dauerstrahl) oder Werfer (Überladung) |
| Ballista | eine |
| Taktiker | eine |
| Spione | eine (Viruswaffe) |

- Die Wahl kommt in die Lobby neben die Heldenauswahl, mit Bild der Maschine samt Waffe. Die anderen im Raum sehen sie, Bots würfeln.
- Der Waffenladen in der Arena verkauft dann keine andere Waffenart mehr, nur Verbesserungen der eigenen.
- Für jede Variante braucht jede Stufe eine passende Waffe. Vor dem Einbau als Tabelle festlegen.
- **Idee des Nutzers:** ein neues, fetteres Maschinengewehr für den Reaper, am ehesten für Stufe III (Harvester).

### Waffen je Stufe und Wahl bei der Verwandlung (Vorschlag vom 27.12., Bild `renders/concepts/kampf/fortschritt.png`)

| Linie | Variante | I | II | III |
|---|---|---|---|---|
| Grunt | Bolter | 2 × Schwerer Bolter 1 | 2 × Schwerer Bolter 2, oben Bolter | 3 × Schwerer Bolter 2 |
| Grunt | Elektroladung | 2 × Elektroladung | 3 × Elektroladung | 3 × Elektroladung, doppelt so oft |
| Grunt | Flammenwerfer | 2 × Flammenwerfer | 3 × Flammenwerfer | 3 × Flammenwerfer, doppelt so oft |
| Reaper | Plasma | 2 × Plasmagewehr | 2 × Plasmakanone 1 | 2 × Plasmakanone 2, oben Plasmagewehr |
| Reaper | Maschinengewehr | 2 × Autokanone | 2 × Autokanone, doppelt so oft | 2 × neues schweres MG, oben Autokanone |
| Knight | Plasma | 2 × Plasmakanone 2 | 3 × Plasmakanone 2 | 4 × Plasmakanone 2 (Nutzer 2026-12-28, vorher oben 2 × Mehrfachwerfer 4) |
| Knight | Werfer | 2 × Mehrfachwerfer 3 | 3 × Mehrfachwerfer 4 | 4 × Mehrfachwerfer 4 |
| Ballista | Raketen | 1 × Mehrfachwerfer 1 | 2 × Mehrfachwerfer 2 | oben 2 Langstreckenraketen, seitlich 2 × Autokanone |
| Taktiker | Puls | 2 × Pulsgewehr | 2 × Pulskanone | 2 × Pulskanone, oben Pulsgewehr |
| Spione | Virus | 1 × Virus | 2 × Virus | 2 × Virus, doppelt so oft |

Der obere Platz des Knight 5 ist heute mittelgroß; für drei Plasmakanonen 2 muss er in der Arena schwer werden.

Bei jeder Verwandlung wählt man eine von zweien:

| Linie | zu Stufe II | zu Stufe III |
|---|---|---|
| Grunt | **Schwere Granate** (die Explosion reicht um die Hälfte weiter); **Breite Platte** (die Schildplatte deckt auch die Seiten) | **Bulldozer** (der Sturmangriff geht 40 statt 25 m weit); **Rammbock** (Truppen im Weg des Sturmangriffs werden zerstört) |
| Reaper | **Zweiter Sprung** (der Seitensprung geht zweimal kurz nacheinander); **Lange Klingen** (der Klingenhieb reicht 13 statt 9 m) | **Jäger** (ein Abschuss macht den Sprung sofort wieder bereit); **Einschlag** (die Landung trifft eine doppelt so große Fläche) |
| Knight | **Lange Glut** (die Feuerspur brennt 7 statt 4 s); **Dicker Mantel** (der Energiemantel hält die Hälfte mehr aus) | **Dauerfeuer** (die große Fähigkeit hält ein Drittel länger); **Teamschild** (der Energiemantel schützt auch Verbündete in 8 m) |
| Ballista | **Schnellanker** (Verankern dauert 1 statt 2 s); **Weiter Stoß** (der Rückstoßschuss wirft 10 statt 6 m weit) | **Breiter Teppich** (der Streifen ist 18 statt 12 m breit); **Zweite Welle** (der Teppich schlägt nach 2 s noch einmal schwächer ein) |
| Taktiker | **Kettenimpuls** (der Störimpuls springt auf einen zweiten Gegner); **Mobile Werkstatt** (die Reparaturzone fährt mit dir mit) | **Doppelschlag** (zwei kleinere Ionenschläge statt eines großen); **Notstrom** (wer in der Reparaturzone steht, hat kürzere Wartezeiten) |
| Spione | **Haftminen** (Minen bremsen, wen sie treffen); **Dichter Rauch** (die Wolke ist 14 statt 10 m breit) | **Größere Meute** (sechs statt vier Truppen übernehmen); **Lange Leine** (übernommene Truppen bleiben 30 statt 20 s) |

**Schlacht:** kein Wachsen in der Runde. Dort ist die Forschung zwischen den Runden das Wachsen.

## 4. Panzerung

### Regel
1. Jede Maschine hat drei Plattenwerte: vorn, Seite, hinten (1 bis 10). Jede Waffe hat einen Durchschlag (1 bis 10).
2. Welche Platte getroffen ist, entscheidet der Kasten des Rumpfs, den das Geschoss zuerst berührt.
3. Ab 45° Schräge zählt die Platte 1,3-fach. Über 70° prallen Bolter- und Kanonenschüsse ab.
4. Ergebnis:

| Fadenkreuz | Bedingung | Schaden |
|---|---|---|
| grün | Durchschlag reicht | 100 %, von hinten 125 % |
| gelb | höchstens 2 zu wenig | 60 % |
| rot | mehr als 2 zu wenig | 25 % |
| rot mit Haken | Abpraller | 5 % |

Der heutige Panzerungsbalken bleibt dahinter bestehen. Die neue Regel sagt nur, wie viel von einem Treffer überhaupt ankommt.
Explosionen und Hitze prallen nicht ab, haben aber wenig Durchschlag.

### Startwerte
| Gruppe | vorn | Seite | hinten |
|---|---|---|---|
| Späher, Spinne, Flieger | 2 | 2 | 1 |
| Reaper-Linie | 4 | 3 | 2 |
| Grunt-Linie | 5 | 3 | 2 |
| Taktiker, Baumeister | 4 | 4 | 3 |
| Ballista-Linie | 4 | 3 | 1 |
| Knight-Linie | 7 | 4 | 2 |
| Old Iron | 9 | 4 | 2 |

Jede Entwicklungsstufe gibt +0,5 vorn. Das Modul „Panzerplatten“ gibt +1 auf eine wählbare Seite.

### Schwachstellen (zweiter Schritt)
Ketten/Beine: 40 % langsamer für 3 s. Augenkasten: Streuung für 3 s. Beides höchstens alle 8 s und nur bei direktem Treffer.

### Rumpf beim Seitwärtslaufen **[offen, am besten im Test]**
Seit dem 27.12. dreht sich der Rumpf am Controller in Laufrichtung. Mit Seitenpanzerung zeigt man dann beim Seitwärtslaufen die
dünne Seite. Vorschlag: Solange man feuert, dreht der Rumpf zum Ziel, sonst in Laufrichtung. Die Laufrichtung folgt
immer dem Stick. Dafür muss Rückwärts schneller werden als die heutigen 25 %, etwa 60 %. Maus und Controller sollen gleich gut sein.

## 5. Waffen

| Familie | Durchschlag | Verhalten |
|---|---|---|
| Bolter, Heavy Bolter 1/2 | 3 / 5 / 6 | trifft sofort; Dauerfeuer streut, kurze Stöße bleiben genau |
| Autokanone | 4 | wird schneller, solange man dasselbe Ziel trifft (bis +40 %) |
| Plasmagewehr, Plasmakanone 1/2 | 4 / 6 / 7 | halten lädt auf (bis 1,2 s): +2 Durchschlag, +80 % Schaden |
| Pulsgewehr, Pulskanone | 3 / 5 | drei Treffer in 2 s legen 0,6 s lahm |
| Raketenwerfer 3, 4, 5 | 4 | gerade Salve, Flächenschaden, gut gegen Truppen |
| Raketenwerfer 1, 2, 7 | 6 | **steigen hoch und regnen herab:** halten markiert die Fläche, Einschlag nach 1,5 bis 2,5 s, über Deckung hinweg |
| Flammenwerfer | 1 | Hitze: jede Sekunde -1 Platte (höchstens -3), kühlt in 5 s ab |
| Elektroladung | ohne Platten | springt auf zwei weitere Gegner, wenig Schaden |
| Stacheln | 4 | verfolgen ein Ziel, das 1 s im Visier war |
| Bienenbombe | 8 | fällt nach unten, große Fläche |
| Virus, Verrat | wie heute | |

Daraus entstehen Paare: Flamme öffnet, Plasma trifft. Puls hält fest, Raketen regnen. Der Taktiker markiert, die Ballista schießt.

## 6. Arena-Boss

**Lücke heute:** Er greift nur Gegner an, die höchstens 55 m von seinem Platz entfernt sind (`ArenaLair.Leash`). Waffen reichen
bis 73 m, und er heilt erst 6 s nach dem letzten Treffer. Wer von weit weg dauernd schießt, bekommt ihn umsonst.

**Für beide Bosse:**
- **Distanzschild:** Von außerhalb des Kreises kommt kein Schaden an. Eine sichtbare Kuppel blitzt auf, das Fadenkreuz zeigt es.
- **Geduld:** ein Balken unter seinem Leben. Er sinkt, wenn der Boss mehr als 40 m von zu Hause weg ist oder niemand im Kreis kämpft. Bei null
  kehrt er heim, nimmt 90 % weniger Schaden und heilt 10 % je Sekunde.
- **Vorwarnung:** Jeder Angriff zeigt seine Fläche am Boden. Sie füllt sich bis zum Einschlag, wer rechtzeitig rausfährt, bekommt nichts ab.
- **Wechsel** (Vorschlag): zuerst die Bumblebee, dann der Gorilla, danach immer abwechselnd. 30 s vorher wird angesagt, wer kommt.
- Alle Zahlen unten sind Startwerte für die Spielprobe.

### Gorilla
Ideen vom Nutzer: Faustschlag, Raketenfläche, von hinten verwundbar, das Atomzeichen leuchtet auf.

| Angriff | Wirkung | Vorwarnung |
|---|---|---|
| Faustschlag | Kegel 16 m nach vorn. Wer drinsteht, fliegt hoch, ist zusammen 1 s außer Gefecht und verliert 15 % Leben | 1,2 s, er holt sichtbar aus |
| Raketenregen | beide Schulterwerfer feuern hoch: fünf Kreise zu 6 m, zwei davon auf den am weitesten entfernten Helden; je 12 % Leben | 1,5 s |
| Rundumschlag | Kreis 12 m, nur wenn jemand länger als 6 s dicht hinter ihm steht. Schleudert weg, kein Außer-Gefecht | 1 s, das Zeichen flackert |

- **Rücken:** Vorn kommt nur die Hälfte des Schadens an, seitlich alles, hinten das Anderthalbfache. Er dreht sich langsam (45° je Sekunde)
  zu dem, der ihm zuletzt am meisten geschadet hat. Einer lockt ihn also, die anderen fahren nach hinten.
- **Der Kern:** Nach jedem Faustschlag oder Raketenregen leuchtet das Atomzeichen 4 s auf. Treffer von hinten laden den Kern bis zum Bruch
  auf (2,5 % seines Lebens in einem Fenster). Dann platzt er: 8 % Schaden auf einmal, und der Gorilla sackt 2 s zusammen.
- **Unter 40 % Leben:** Faustschlag und Raketenregen direkt nacheinander, dafür leuchtet der Kern 5 s.

### Bumblebee
Idee vom Nutzer: die blaue Kanone der Bee als Fläche, der man ausweichen kann.

| Angriff | Wirkung | Vorwarnung |
|---|---|---|
| Blaue Bombe | Die Kugel lädt sichtbar auf und fällt auf einen Kreis von 12 m: 18 % Leben. Danach bremst dort 4 s ein blaues Feld | 1,6 s |
| Bombenflug | Sie fliegt quer über den Platz und wirft vier Bomben in einer Bahn von 40 m, 0,5 s nacheinander | 1,5 s, die Bahn liegt am Boden |
| Stachelsalve | sechs fliegende Stacheln auf einen Helden, seitlich ausweichen reicht | 0,6 s |

- **Schwachstelle:** Solange die blaue Kugel lädt, ist sie selbst verwundbar. Wer sie oft genug trifft, lässt sie an der Bumblebee platzen:
  6 % Schaden, der Angriff fällt aus.
- **Landung:** Nach jedem Bombenflug sitzt sie 5 s am Boden und kühlt ab. Dann kommen Flammenwerfer, Elektroladung und Klingen heran.
- **Unter 40 % Leben:** zwei Bomben gleichzeitig, ein sicherer Streifen dazwischen bleibt immer frei.

**Lohn** (Vorschlag): Gorilla wie heute +20 % Schaden für 90 s; Bumblebee stattdessen +15 % Tempo für 90 s. Truppen werden bei beiden stärker.

**Umsetzung:** `ArenaCatalogue.Boss` wird zu einer Liste, `UpdateBoss` bekommt je Boss einen Ablauf aus `CombatZone`-Angriffen. Die Modelle
gibt es beide: `AGGRESSOR NINJA 5` und `ADMINISTRATOR BOSS 4` mit der Bee Bomb am Hinterleib. Hochschleudern ist ein neuer `CombatStatus`,
rein senkrecht, damit niemand in eine Wand fällt. Das Aufleuchten im Rücken ist ein eigenes Leuchtteil am Rig.

In Wired bekommen die Bosswellen dieselben Angriffe.

## 7. Klassen in der Schlacht

| Klasse | Maschinen | Eigenheit |
|---|---|---|
| Aufklärer | Geo Locator, Spies, Phantom | sehen am weitesten, werden spät gesehen |
| Allrounder | Grunt, Reaper, Overseer, Commander | |
| Schwere | Knight, Old Iron | dicke Front, sehen kurz |
| Jäger | Widow | nach 1,5 s Stillstand spät zu sehen, starker erster Schuss |
| Artillerie | Ballista, Colossus | schießt auf alles, was das Team sieht |
| Pioniere | Dozer bis Titan | Türme und Deckung |

Dazu kommt **Sichten**: Ein Gegner erscheint nur, wenn ihn jemand aus dem Team sieht. Die Entfernung hängt von Klasse, Bewegung und Schüssen ab.
Eigenes Paket und erst nach Panzerung und Waffen, weil es die Schlacht am stärksten verändert. Online rechnet jeder Rechner die ganze Partie mit,
verstecken kann es also nur die Anzeige. Gegen gebastelte Clients schützt das nicht.

In der Schlacht haben alle Fähigkeiten die anderthalbfache Wartezeit, damit Fahren und Schießen im Mittelpunkt bleiben.

## 8. Umsetzung im Code

### Gemeinsames Fundament
- **Schalter:** `MatchOptions.SkillCombat`, für neue Partien der drei Modi an, für alte Aufzeichnungen, Story, Kampagne und Gefecht aus. So
  bleiben die goldenen Prüfsummen unverändert (Muster: `HeroGunArc`).
- **`CombatZone`** (neu, `sim/…/Combat/`): Form (Kreis, Kegel, Bahn), Beginn, Einschlag, Wirkung, Besitzer. Granate,
  Raketenregen, Feuerspur, Dauerstrahl, Ionenschlag und Bossangriffe sind alle solche Flächen. Das ist die wichtigste Entscheidung: einmal rechnen,
  einmal zeichnen, und die Bots weichen allem auf dieselbe Art aus.
- **`CombatStatus`** (neu): bremsen, lahmlegen, Fähigkeiten sperren, Hitze, markiert, Schild; mit Dauer und Schutzzeit.
- Beides kommt in die Prüfsumme und in den Spielstand (`WorldState`).

### Wo was hingehört
| Thema | Stelle |
|---|---|
| Plattenregel | `GameWorld.Wired.cs` `WiredHit`, neben `BodyShare`; Pflug aus `GameWorld.WiredBodies.cs` geht darin auf |
| Plattenwerte | neue Tabelle neben `WiredMachines.cs`, Durchschlag an `WiredWeapon` |
| Aufladen, Fläche markieren | aus den gehaltenen Bits in `DriveCommand.Weapons`, kein neuer Befehl nötig |
| Raketenbogen | `ScheduleBlast` in `GameWorld.Blasts.cs` als Grundlage, Flugbahn nur in der Ansicht |
| Fähigkeiten | neue `ChassisLine` mit drei Fähigkeiten, die große je nach Waffe; `WiredAbilityCommand` bekommt Plätze 0 bis 3 |
| Verwandlung | `Learn` in `GameWorld.Arena.cs`, `ArenaForm`, `HeroLoadout.OnChassis`, neuer Befehl für die Wahl |
| Boss | `UpdateBoss` in `GameWorld.ArenaTroops.cs` |
| Bots | `BattleBot.cs` (`AimFor`), `BattleBot.Arena.cs`; die Wellen in `GameWorld.WiredWaves.cs` |
| Anzeige | `Crosshair.cs`, `WiredHud.Special.cs`, `WiredHud.Arena.cs`, `BattleReadout.cs`, Bodenflächen in `Effects.*` |
| Eingabe | `KeyMap.cs`, `PadMap.cs` |
| Texte | `game/lang/de.po` |
| Online | `NetJson.Protocol` 30 auf 31, ein einziges Mal ganz am Ende |

### Bots
Vier Regeln reichen für den Anfang: aus Flächen herausfahren, Front zum gefährlichsten Gegner, auf gelbe und rote Ziele nur schießen, wenn kein grünes
da ist, Fähigkeiten nach einfachen Bedingungen je Linie. Leichte Bots reagieren nach 0,9 s, normale nach 0,5 s, schwere nach 0,3 s.

### Leistung
Heutige Bildraten halten (Ziel 200). Je Paket vor und nach dem Umbau messen. Bodenflächen laufen über ein gemeinsames Material und werden
beim Laden aufgewärmt (`Warmup.Arena.cs`), sonst ruckelt der erste Einsatz.

## 9. Pakete und Reihenfolge

Jedes Paket ist für sich spielbar, enthält seine Bots, Tests, Anzeige und Texte und wird im Testgelände und in der Arena gefahren.

| Nr. | Paket | Umfang | Fertig, wenn |
|---|---|---|---|
| 0 | Messwerte von heute: Siegquoten je Held, Partiedauer, Bildrate | klein | Tabelle liegt vor |
| 1 | Fundament: Schalter, Flächen, Zustände, Bodenanzeige | mittel | alte Prüfsummen gleich, Testfläche weicht man aus |
| 2 | Bosse: Distanzschild, Geduld, Gorilla mit Kern, Bumblebee mit Bomben | mittel | aus 73 m kein Schaden; Weglocken bringt ihn heim; jedem Angriff kann der langsamste Held ausweichen |
| 3 | Panzerung mit Fadenkreuz | mittel | Fadenkreuz und Schaden stimmen aus allen Richtungen überein |
| 4 | Waffen: Raketenregen, Aufladen, Puls, Flamme, Streuung | groß | jede Familie im Testgelände geprüft |
| 5 | Rahmen für Fähigkeiten, dann Grunt und Ballista | mittel | Maus und Controller, Bots nutzen alle sechs |
| **→** | **Der Nutzer spielt. Erst danach geht es weiter** | | |
| 6 | Reaper, Knight, Taktiker | groß | wie 5 |
| 7 | Drei Stufen in der Arena, neue Größen, Durchfahrtsprüfung | groß | jede Stufe III kommt überall durch |
| 8 | Spione als sechster Held; Modell: Knight-Endstufe | groß | |
| 9 | Wired: Linien, Anrechnung, Bosswellen, Wellenbalance | mittel | Läufe bis Welle 20 ähnlich lang wie heute |
| 10 | Schlacht: Klassen, danach Sichten | groß | |
| 11 | Balance, dann Online: Protokoll 31, Relay | mittel | Held gewinnt zwischen 45 und 55 % |
| 12 | Flieger als Arena-Held, Schwachstellen | später | |

Das Relay wird nur auf ausdrückliches Wort aktualisiert. Danach kommen ältere Versionen nicht mehr online.

## 10. Risiken

- **Zu viel auf einmal:** deshalb die Spielprobe nach Paket 5. Macht es da keinen Spaß, wird umgebaut statt weitergebaut.
- **Wired wird zu schwer,** weil Gegner meist mit der Front kommen: Einfache Wellengegner bekommen vorn höchstens 3.
- **Große Maschinen klemmen:** Durchfahrtsprüfung vor dem Einbau (Abschnitt 3).
- **Unübersichtlich durch viele Flächen:** eigene blau, gegnerische orange, höchstens acht stark gezeichnet. Kein roter Bildschirmrand.
- **Fernkampf zu stark:** Raketenregen trifft nur Stehende voll, und nahe Gegner erreicht er nicht (unter 15 m).

## 11. Offene Entscheidungen

1. Knight-Endstufe: entschieden, wird gebaut (27.12.).
2. Ballista: Rückstoßschuss als dritte Fähigkeit?
3. Colossus in der Arena auf etwa 10 m Höhe verkleinern? Im Spiel ist er 13,6 m hoch.
4. Rumpfdrehung beim Seitwärtslaufen: im Test nach Paket 3.
5. Fetteres Maschinengewehr für den Reaper: neu bauen?

## 12. Gebaut: Wachsen in der Arena (2026-12-27)

Nicht committet, nur von Bots gespielt. Protokoll 31: Online braucht der Relay eine neue Fassung.

- **Vor dem Match** wählt man die Linie und, wo es sie gibt, die Variante der Waffen. Beides gilt für das ganze Match.
- **Verwandlung** auf Level 5 und 9: von selbst nach 3 s ohne Treffer oder am Kern, Dauer 1,5 s. Der Anteil an
  Trefferpunkten bleibt.
- **Drei Fähigkeiten** (G, H, J): Halten zeigt die Fläche am Boden, Loslassen löst aus. Die dritte gibt es ab Stufe 2.
- **Verbesserung** nach jeder Verwandlung: eine von zweien mit 1 oder 2. Gekaufte Fähigkeiten liegen auf R.
- **Laden:** Module, Fähigkeiten und Mk der eigenen Waffen, keine anderen Waffenarten.
- **Größen** nur in der Arena, Wired und Schlacht rechnen unverändert.
- **Colossus:** Autokanonen an den Seiten, oben der vorhandene Mehrfachwerfer 2 doppelt. Der Kopf des Raketenturms wartet auf
  die Bilder des Nutzers.
- **Fettes Maschinengewehr:** drei Autokanonen je Arm, kein neues Modell.

Code: `ArenaLines.cs` (Daten), `GameWorld.ArenaPowers.cs` (Wirkung), `GameWorld.ArenaAreas.cs` (Flächen), `BattleBot.ArenaSkills.cs`,
im Spiel `Game.ArenaSkills.cs`, `WiredHud.ArenaSkills.cs`, `WiredMarks.ArenaAreas.cs`, `Effects.Arena.cs`. Zum Ausprobieren:
`MACHINES_ARENA=arena,machine=knight4,variant=plasma,level=9`, Bilder mit `MACHINES_ARENA_DRIVE=<ordner>,skills`.

## 13. Gebaut: die beiden Arena-Bosse (2026-12-27)

Nicht committet, nur von Bots gespielt. Protokoll bleibt 31. Bumblebee kommt zuerst, dann wechseln sich beide ab; 30 s vorher
angesagt. Keiner von beiden schießt normal: jeder Schaden kommt von einer am Boden markierten Fläche, der man ausweichen kann.

- **Beide:** Schaden nur von innerhalb des Kreises um das Lager (55 m), sonst blitzt die Kuppel. Weggelockt (über 40 m) oder
  allein gelassen verliert der Boss in 8 s die Geduld, geht heim und heilt.
- **Gorilla:** Faustschlag im Kegel (wirft hoch), fünf Raketen, Rundumschlag gegen dauerndes Stehen im Rücken. Vorn halber,
  hinten anderthalbfacher Schaden. Nach Schlag und Raketen leuchtet das Atomzeichen auf dem Rücken: genug Treffer von hinten
  lassen den Kern platzen. Unter 40 % Schlag und Raketen direkt hintereinander. Lohn: 20 % Schaden für 90 s.
- **Bumblebee:** blaue Kugel mit Verlangsamungsfeld (während sie lädt, zerschießbar), Überflug mit vier Bomben, danach 5 s am
  Boden und verwundbarer, dazwischen Stiche. Unter 40 % zwei Kugeln. Lohn: 15 % Tempo für 90 s.
- **Bots** verlassen die Flächen, einer hält den Gorilla vorn, die anderen gehen nach hinten.

Code: `ArenaBosses.cs` (alle Werte), `GameWorld.ArenaBoss.cs`, `BattleBot.ArenaBoss.cs`, im Spiel `Game.ArenaBoss.cs`. Zum Ausprobieren
`MACHINES_ARENA=arena,machine=knight4,variant=plasma,level=5,boss=gorilla` (oder `bumblebee`), der Boss kommt nach 8 s; Bilder mit
`MACHINES_ARENA_DRIVE=<ordner>,tour,boss,stop=95`. Tests: `ArenaBossTests.cs`.

## 14. Gebaut: das Arena-Testgelände (2026-12-28)

Nicht committet. Einzelspieler → Arena-Testgelände, Taste I öffnet das Feld: Linie, Maschine, Stufe, Waffen, Mk und Verbesserungen frei
wählen, Gegner oder Verbündete absetzen (stehen still oder kämpfen), Truppen, beide Bosse, ohne Wartezeit, unverwundbar. Keine Wellen,
kein Ende, nichts zählt. Code: `ArenaProving.cs`, `GameWorld.ArenaProving.cs`, `Game.ArenaProving.cs`; Prüfung mit
`MACHINES_ARENA=arena,proving` und `MACHINES_ARENA_PROVING=<ordner>`; Tests `ArenaProvingTests.cs`.

## 15. Eigene Builds (Vorschlag 2026-12-28, gebaut 2026-12-29, siehe Abschnitt 18)

Nutzer: Items wie in anderen Arena-Spielen, damit man eine Maschine stark in eine Richtung treiben kann (Colossus als Tank oder als
Artillerie), mit Krit, Durchschlag, Feuerrate, Leben, größeren Flächen, Fähigkeitsdauer, und Fähigkeitsstärke getrennt von Waffenschaden.

**Heute:** Fähigkeiten wachsen nur mit Level (5 % je Level) und Stufe. Kein Modul wirkt auf sie. Die Module geben Leben, Panzerung,
Reparatur, Tempo, Nachladen und Zielen, also kauft jeder dasselbe.

**Werte, drei Gruppen zu vier:**

| Waffen | Fähigkeiten | Überleben |
|---|---|---|
| Waffenschaden | Fähigkeitsstärke (Schaden, Schild, Heilung) | Leben |
| Feuerrate | Abklingzeit | Panzerung |
| Kritische Treffer | Fläche | Reparatur |
| Durchschlag | Dauer (Brand, Virus, Rauch, Übernahme) | Tempo |

Obergrenzen: Abklingzeit −35 %, Fläche +40 %, Dauer +50 %. Betäubung wird nie länger. Krit nur für Waffen.

**Laden:** sechs Plätze, etwa 18 Module aus je zwei Werten, jedes in zwei Schritten (Bauteil, dann fertig). Dazu ein Kernmodul je
Maschine ab Stufe 2: eines von dreien, es ändert die Spielweise und nicht nur Zahlen.

| Linie | Kern A | Kern B | Kern C |
|---|---|---|---|
| Ballista | Festung: verankert schützt sie Verbündete hinter sich | Artillerie: mehr Reichweite, breiterer Raketenteppich | Dauerfeuer: feuert immer schneller, solange sie steht |
| Knight | Bollwerk: der Mantel wirft einen Teil zurück | Brenner: Düsenbrand größer und länger | Reaktor: Schaden im Mantel verstärkt die große Fähigkeit |
| Grunt | Sturm: Ansturm lädt die Schildplatte neu | Grenadier: Granaten hinterlassen Splitterfelder | Schütze: jeder fünfte Treffer ist kritisch |
| Reaper | Henker: mehr Schaden gegen Angeschlagene | Klinge: Klingenhieb mit Fähigkeitsstärke, heilt | Schatten: nach dem Sprung kurz schwer zu treffen |
| Taktiker | Werkstatt: Reparaturfeld gibt auch Schild | Störer: Störpuls trifft alle in der Nähe | Orbital: Ionenschlag öfter |
| Spione | Seuche: Virus springt über | Minenleger: mehr und größere Minen | Puppenspieler: Übernommene sind stärker und bleiben länger |

**Waffen:** Varianten bleiben vor dem Match fest. Die Waffe bestimmt, wie man trifft, die Module, wie stark. Ballista, Taktiker und
Spione bekämen eine zweite Variante aus vorhandenen Waffen (Plasmakanone, Werfer, Pulsgewehr).

**Reihenfolge:** Werte und Module, dann Kernmodule, dann zweite Varianten. Bots brauchen Einkaufslisten je Kern, dazu die Messung mit
`tools/arena-bench`. Protokoll steigt.

## 16. Gebaut: Baumeister, Heilkanone, Tarnung, Reaper-Gang und drei Planeten (2026-12-28)
- **Paladin:** vier gleich große Plasmakanonen, alle vom Spieler gesteuert: das linke Paar mit der linken, das rechte mit der
  rechten Maustaste. Keine feuert mehr von selbst.
- **Baumeister** (Dozer 1, Behemoth 4, Titan) als siebte Arena-Linie mit zwei Boltern, Geschützturm, Energiewand und
  Alarmstufe Rot (Abschnitt 2, `GameWorld.ArenaBuilder.cs`).
- **Taktiker, zweite Variante:** links Puls, rechts eine Heilkanone (10, 14 und 19 Punkte je Sekunde nach Stufe, bis 45 m; auf
  eben getroffene Maschinen 60 %). Beide werden vor dem Match gewählt.
- **Spione:** für Gegner unsichtbar, bis einer auf 14 m herankommt oder sie sich verraten. Bots sehen sie ebenso wenig.
- **Reaper-Linie:** eigener Gang (`RigView.AgileGait.cs`). Die Füße stehen fest am Boden und treten in die Laufrichtung, der
  Unterkörper dreht sich dafür nicht mehr zuerst. Seitlich so schnell wie vorwärts, rückwärts drei Viertel.
- **Planeten** (seit 28.12. abends düster: tief stehende Sonne, kühle Schatten, Lampen an, ziehender Bodennebel `GroundMist` ab Grafik Mittel; `PlanetLook.Moods`): „Schlucht und Ufer“ gibt es auch auf Gracko, auf dem Mond und in der Wüste der Story
  (`tools/planet-maker/arena_worlds.py`). Höhen, Wege, Deckung und Plätze sind gleich, der See liegt trocken.

## 17. Überarbeitet nach Probespiel (2026-12-29, Protokoll 32)
Wo Abschnitt 2 anderes sagt, gilt das hier. Zahlen stehen in `ArenaPower` (`ArenaLines.cs`), Regeln in `GameWorld.ArenaPowers.cs`.
- **Granate:** heißt nicht mehr Splittergranate, der Radius wächst mit der Ausbaustufe. „Schwere Granate“ ersetzt den Doppelwurf.
- **Sturmangriff:** Rumpf und Räder drehen sich in die Sturmrichtung.
- **Seitensprung:** auf der Umschalttaste, ohne Zielanzeige. G geht weiter.
- **Klingenhieb und Sprung:** bewegen die Maschine selbst (`RigView.Strike`, `Gait.Fly`), statt nur Strahlen zu zeigen.
- **Düsenbrand:** der Knight schießt 16 m zurück, die Feuerspur bleibt zwischen ihm und dem Gegner.
- **Dauerstrahl, Rückstoßschuss:** die Taste macht bereit (8 s), der nächste Schuss löst aus. Nochmal drücken lässt es, ohne Abklingzeit.
  Der Strahl brennt, solange die Feuertaste gehalten ist, höchstens 2,5 s. Den Strahl der Bots gibt es weiter sofort.
- **Raketenteppich:** Die Werfer kippen hoch und feuern wirklich.
- **Ionenschlag:** fünf Zielstrahlen kreisen ein, dann kommt die Säule und brennt sich in 1,6 s nach außen.
- **Minen:** eine je Druck, drei im Vorrat, alle 8 s eine neue, neun am Boden.
- **Geschützturm:** 2,5 s Bauzeit mit Bauanimation, der Dozer muss innerhalb von 20 m bleiben. Größer mit jeder Ausbaustufe.
- **Stahlmauer** statt Energiewand: 10 s, 420 Punkte (mit Stufe mehr), sperrt Weg und Schüsse beider Seiten.
- **Türme der Arena:** Der Sockel ist 2,5-mal so hoch (`Rig.OnHigherBase`), nur im Bild.
- **Grunts ab 3:** Der Waffenkasten bleibt nur bei Bolter und Schwerem Bolter 1. Grunt 4 bis 7 tragen ihre Waffen 45 bis 75 cm näher am Rumpf.

## 18. Gebaut: eigene Builds (2026-12-29, Protokoll 33)
Nutzer: „ok eigene builds einbauen (sollte doch auch auf wired und überleben anwendbar sein, oder?“ Abschnitt 15 ist umgesetzt.
- **Überall (Überleben, Schlacht, Arena):** zwölf neue Module mit je zwei Werten und zwei Schritten (`WiredCatalogue.Modules`, `Directs`). Neue
  Werte in `HeroGear`: kritische Treffer (×1,75, nur Waffen), Durchschlag, Fähigkeitsstärke, Abklingzeit, Fläche, Dauer. Dazu Waffenschaden.
  Grenzen in `WiredBalance`: Krit und Durchschlag 60 %, Abklingzeit 35 %, Fläche 40 %, Dauer 50 %. Betäubung wird nie länger.
  Der Laden im Überleben zeigt zwei Angebote mehr, damit Waffen nicht seltener werden.
- **Nur Arena:** sechs Modulplätze für jede Maschine, 21 Kerne (`ArenaCores`, je Linie drei, 550 Cr, ab Stufe 2, einer zugleich, Wechsel
  zum vollen Preis), eigenes Fach „Kerne“ im Laden. Gyro, Scanner und Nachtsicht werden dort nicht mehr verkauft. Kerne gibt es nur hier, weil
  sie die Fähigkeiten der Linien ändern; im Überleben haben die Chips diese Rolle.
- **Der Dozer** stand nicht im Vorschlag, seine Kerne sind neu: Polier (Türme schneller gebaut, stehen länger), Maurer (Wand repariert),
  Sirene (Alarm beschleunigt auch Helden).
- **Zweite Varianten:** Ballista mit Plasmakanonen, Spione mit Impulsgewehren.
- **Bots:** jeder Arena-Bot steuert von Anfang an auf einen Kern zu, spart ab Stufe 2 darauf und kauft passende Module. Die Bots der Schlacht
  haben weiter ihre feste Modulliste.
- **Messung** (`arena-bench`, 70 Matches auf arena_gracko): 20,3 min im Mittel wie vorher, Seiten 34 zu 36. Kerne zwischen 29 % (Festung) und
  64 % (Sturm) bei 12 bis 25 Einsätzen je Kern, das ist noch viel Zufall. Festung und Grenadier beobachten.
  Überleben (`wired-bench`, 120 Läufe): 10,8 Wellen im Mittel, vorher 11,0.
- **Alte Aufzeichnungen** spielen ohne all das (`MatchOptions.Builds`). Tests: `HeroGearTests.cs`. Im Spiel ansehen:
  `MACHINES_ARENA=arena,proving` mit `MACHINES_ARENA_PROVING=<ordner>,cores`.
