# Plan: dynamische Farben, Abnutzung und Fernmodelle im HD-Look

Stand 2026-12-22, zweite Fassung. Gebaut ist davon im Spiel noch nichts. Alles gilt nur für den HD-Look; Original und
Overhauled bleiben, wie sie sind.

Vorgaben des Nutzers:
- Farben werden im Spiel gemischt. Die vier Rassen sind vier feste Voreinstellungen.
- Der gerechnete Lack ist Standard. Auf Dauer bekommen alle HD-Modelle unsere eigenen Texturen.
- Aus der Ferne sollen sparsame Modelle mit eingebackenen Details stehen.
- Erst planen.

## Teil 1: Farben und Abnutzung

### Karten

Zwei neue Karten ersetzen die vier fertig gemalten Farbbilder. Normal-, Rauheits- und Leuchtkarte bleiben.

| Karte | Rot | Grün | Blau | Alpha |
|---|---|---|---|---|
| Lack | Helligkeit samt Schatten | ab welchem Alter der Lack abplatzt | ab welchem Alter Schmutz liegt | Kratzer und Flecken |
| Maske | Hauptfarbe | Sekundärfarbe | Metall | feste Farbe |

„Feste Farbe“ sind Warnstreifen, blanker Stahl, Gummi und Lampen. Sie sehen in jeder Rasse gleich aus. Wo eine Maschine
eine dritte Farbe hat (Raketenwerfer grün, Sentry 4 weiß, Tank braun), steht sie als fester Wert am Modell.

### Mischen

- Ein eigener Shader ersetzt für diese Teile das Standardmaterial. Er braucht nur einen Texturzugriff mehr als heute.
- Die vier Rassen teilen sich je ein Material mit ihren Farben. Nur eine Figur mit freien Farben bekommt eigene Werte je
  Instanz. So bleibt die Zahl der Zeichenaufrufe gleich.
- Voreinstellungen, abgeleitet aus `tools/tripo-hd/style/races.txt`:

| Rasse | Hauptfarbe | Sekundärfarbe | Metall |
|---|---|---|---|
| Rot | Rot | Gelb-Orange | Schwarz |
| Blau | Blau | Rot | Blaugrau |
| Grün | Dunkelgrün | Rot | Schwarz |
| Gelb | Goldgelb | Dunkelblau | Schwarz |

### Stellen im Spiel, die mitmüssen

- `ClassicAssets.MeshyMaterial`: wählt den neuen Shader, sobald ein Teil die beiden Karten nennt. Alte Texturen laufen
  daneben weiter, deshalb lässt sich Maschine für Maschine umstellen.
- Stellen, die heute ein Standardmaterial erwarten und es kopieren: Augen, Schaden, Sprengung, Teile in `RigView`,
  Hologramm, Support-Effekte, Wireds eigene Figur. Jede einzeln prüfen.
- Aufwärmen beim Laden (neue Shader vorher übersetzen, sonst ruckelt es beim ersten Bau).
- Modelldateien: Mit Voreinstellungen reicht eine Datei statt vier je Maschine.
- Speicher: Die vier Farbbilder der benutzten Modelle belegen heute rund 820 MB. Zwei Karten je Modell sind
  schätzungsweise 480 MB.

### Abnutzung

- Fabrikneu ist 0. Sie steigt langsam mit der Dienstzeit und schneller mit Schaden. Reparieren entfernt Schmutz und einen
  Teil der Kratzer.
- Nur Anzeige, keine Spielregel. Sie steht im Spielstand und bekommt einen Schalter in den Grafikeinstellungen.
- In Mehrspielerpartien rechnet jeder Rechner sie aus Dienstzeit und Schaden selbst aus. Dafür muss nichts übertragen
  werden.

### Freie Farben

- Lackierseite im Hangar von Wired: Palette mit etwa 24 Farben für Haupt-, Sekundär- und Metallfarbe, dazu Abnutzung.
- Feste Farbsätze für Figuren der Story.
- Damit andere Spieler die Farben sehen, braucht es eine neue Protokollnummer und ein neues Relay. Das ist deshalb ein
  eigener, letzter Schritt.

## Teil 2: alle HD-Modelle mit unserem Lack

62 rote HD-Modelle gibt es:

| Gruppe | Anzahl | Weg |
|---|---|---|
| Selbst gebaut, eigener Lack: Türme und Resource Carrier | 15 | Karten neu ausgeben; die Resource Carrier bekommen dabei den neuen Lack |
| Selbst gebaut, von Meshy bemalt: APCs, Techniker, Locator, Spione | 10 | Mit dem Baukasten neu bemalen, die Materialien sind bekannt |
| Von Meshy oder Tripo gebaut | 37 | Neuer Weg, siehe unten |

Neuer Weg für generierte Modelle:
1. Aus dem fertigen Farbbild ablesen, wo Rot, Gelb, Schwarz, Stahl und Leuchten sitzen, und Flecken zu sauberen Flächen
   zusammenfassen.
2. Kanten, Fugen und Schatten aus dem Netz und seiner Normalkarte backen.
3. Unseren Lack darüber rechnen. Form und Normalkarte bleiben.

Das ist noch nicht erprobt. Risiko: Meshy malt Kanten zwischen zwei Farben unscharf, dann fransen die Masken aus.
Deshalb zuerst eine Probe am Reaper 3; der Nutzer entscheidet am Bild. Die Texturen gehören den Teilen, viele Waffen und
Augenkästen stecken in mehreren Maschinen und müssen nur einmal bemalt werden.

Probe am Reaper 3 gebaut (2026-12-22, `rad/fremd_karten.py`, `rad/reaper3.sh`, Modell in `probe-modelle`), wartet auf das Urteil.

Klappt es bei einem Modell nicht, bekommt es nur eine Farbmaske auf sein altes Bild. Dann sind die Farben frei, aber es
wird nicht sauber.

## Teil 3: Fernmodelle

### Was gemessen ist

200 gemischte HD-Maschinen im Bild, stehend, 1080p, RTX 3060 Laptop:

| Lauf | Bilder je Sekunde | Grafikkarte | Zeichnen (Prozessor) | Dreiecke |
|---|---|---|---|---|
| mit Schatten | 37 | 11 ms | 7,7 ms | 2,7 Mio. |
| ohne Schatten | 37 | 6,7 ms | 4,9 ms | 1,5 Mio. |

Ein Bild dauert rund 27 ms. Fast halb so viele Dreiecke ändern daran nichts. Der größte Teil ist Rechenarbeit je
Maschine: im Mittel rund 17 Teilnetze, jedes ein eigener Knoten, dazu Bewegung, Boden, Lampe und Rauch in jedem Bild.
**Nur Dreiecke zu sparen bringt also nichts.** Welcher dieser Posten wie viel kostet, ist noch nicht gemessen.

### Bauart

- Ein Fernmodell je Maschine mit etwa 500 bis 1000 Dreiecken, **einer** Textur (512 px) und einem Netz statt rund 17.
- Platten, Fugen, Lüfter und Schrauben sind aus dem Nahmodell in Normalkarte und Lack gebacken.
- Beweglich bleiben höchstens drei Gruppen: Unterbau, Oberkörper, Waffen. Beine laufen in wenigen gebackenen Stellungen.
- Dieselben Farben und dieselbe Abnutzung wie nah, sonst springt die Farbe beim Wechsel.
- Eigene Schatten, denn dort zählen die vielen Teile noch einmal.
- Gebacken wird automatisch aus dem fertigen Nahmodell. Das geht auch für Meshy- und Tripo-Modelle.

### Wechsel

- Nach Größe im Bild, nicht nach Metern: unter etwa 60 Bildpunkten Höhe, mit etwas Spielraum gegen Flackern.
- Beispiel: Eine 5 m hohe Maschine ist bei 60 m Abstand etwa 95 Bildpunkte hoch, bei 130 m etwa 45. Beim normalen Spielen
  stehen also die Nahmodelle, weit herausgezoomt die Fernmodelle. In Wired betrifft es entfernte Gegner.
- Ferne Maschinen rechnen zusätzlich seltener: Bodenlage, Lampe und Rauch nur jedes dritte oder vierte Bild. Das hilft
  auch dem Original-Look.

## Reihenfolge

Stand 2026-12-22: Schritt 1 ist gebaut (LackShader.cs, Showroom.Paint.cs, rad/zutaten.py) und Schritt 2 ebenso (rad/umlack.sh): zehn Türme, fünf Resource Carrier, zehn weitere Maschinen, je nur ein rotes Modell.

1. **Shader und Showroom.** Karten aus dem Baukasten, Shader, vier Voreinstellungen, Regler im Showroom. Mit Commander 5
   und Gatling-Turm. Bilder aller vier Rassen und Messung gegen heute. *Nutzer sieht es sich an.*
2. **Selbst gebaute Maschinen:** zehn Türme, fünf Resource Carrier, die zehn von Meshy bemalten.
3. **Probe Reaper 3** mit unserem Lack. *Nutzer entscheidet.* Danach die übrigen 36 in Gruppen, mit Bildern je Gruppe.
4. **Abnutzung im Spiel:** Dienstzeit, Schaden, Reparatur, Spielstand, Schalter.
5. **Fernmodelle:** zuerst messen, welcher Posten je Maschine kostet, dann eine Probe mit einer Maschine zweihundertmal.
   Nur wenn die Bildrate deutlich steigt, für alle bauen.
6. **Freie Farben:** Lackierseite in Wired, Figuren der Story, zuletzt Protokoll und Relay.

Schritt 5 hängt nicht an 3 und 4 und kann vorgezogen werden. Neue Maschinen und die Gebäude entstehen ab Schritt 1 gleich
mit den neuen Karten.

## Vorschläge, falls nichts anderes gewünscht ist

- In Schlacht und Koop bleibt die Hauptfarbe die des Teams. Frei sind Sekundärfarbe, Metall und Abnutzung.
- Die Farbbilder der alten Rassen bleiben liegen, bis alle Modelle umgestellt und geprüft sind.
- Embleme kommen weiterhin ganz am Ende, dann als eigene Schicht über dem Lack und nicht mehr in die Rassenbilder.
