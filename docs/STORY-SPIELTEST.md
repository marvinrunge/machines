# Story-Modus – Spieltest vom 12.12.2026 und Plan

> Status: Liste und Plan. Die Entscheidungen sind gefallen, Phase 0 ist voruntersucht, und die ersten Pakete sind
> gebaut (12.12.2026, siehe „Stand der Umsetzung“). Gespielt auf `main` bei `b6a3606`: Prolog, Akt 1 und der Anfang von Akt 2, bis es am abgerissenen
> Hüllenstück nicht weiterging. Die Punkte stammen aus dem gesprochenen Kommentar beim Spielen (Spracherkennung, also
> sinngemäß wiedergegeben). Die Stellen im Code sind Startpunkte für die Suche, keine fertige Analyse; für Phase 0
> steht die Voruntersuchung unter dem Plan.

## Kurzfassung

- **Man weiß oft nicht, was zu tun ist.** Es fehlen eine Karte, ein Questlog und an einigen Stellen der Zieltext
  (nach dem Hangar, beim Download am Heckfeld, beim Weg zum Kraterrand). Auf dem Absturzplaneten gibt es gar keine
  Wegpunkte mehr, auch nicht auf Normal.
- **Benutzen und Hacken sind ungenau.** Man muss nur ungefähr in der Nähe stehen, und oft sieht man nicht, *was* man
  benutzt (die Sicherung im Prolog nimmt man an einer beliebigen Kiste auf).
- **Gegner bleiben nicht dran.** Der Thresher verliert den Spieler hinter einem Rohrblock und bleibt hängen. Die
  Schützen in der Waffenkammer treffen nicht mehr, sobald Schrott vor ihnen liegt.
- **Die Welt sieht an vielen Stellen falsch aus:** Requisiten schweben, Meshes sind gestreckt, Wrack und Kisten
  glänzen wie Plastik, die Kraterwände sind treppig, Türme stehen auf Türmen, um Feuer sieht man das Rechteck der
  Textur.
- **Akt 1 am Krater und Akt 2 passen so nicht.** Man soll gar nicht in den Krater hinunter, und Akt 2 schickt einen
  denselben weiten Weg noch einmal und hängt dann am Hüllenstück fest.
- **Technik:** In Akt 1 sind alle Geräusche stumm, bis man den Regler einmal bewegt. Auf Ultra und High ruckelt das
  Spiel stark.

## Arbeitsweise ab jetzt

Der Tester will kleinere Schritte („Jetzt sollte ich dich kleinschrittiger bauen lassen“). Darum:

1. **Ein Paket ist klein:** ein Thema, ein Commit oder wenige, in einer Sitzung fertig.
2. **Jedes Paket nennt seine Probe:** an welchem Checkpoint man startet, was man ansieht und woran man erkennt, dass
   es stimmt. Der Tester spielt das, bevor das nächste Paket anfängt.
3. **Keine Nebenbaustellen:** Fällt beim Bauen etwas anderes auf, kommt es in diese Liste, nicht in den Commit.
4. **STORY.md erst nach der Probe nachziehen.** Entscheidungen dieses Dokuments, die dort etwas Altes umwerfen
   (zum Beispiel G-01, die Namen), werden dort eingetragen, sobald sie gebaut sind.
5. **Reihenfolge:** Erst was blockiert oder alles verdirbt (Phase 0), dann Orientierung und Interaktion (Phase 1),
   dann Prolog, Akt 1 und zuletzt der Neuschnitt von Akt 2 (Phase 5).

## Stand der Umsetzung

Gebaut wird auf dem Zweig `spieltest`. Auf `main` liegt alles bis auf 2.7 (Stand 2026-12-13). „Bild“ heißt: im Spiel mit Godot 4.8 an einem
Checkpoint aufgenommen und angesehen. „Test“ heißt: ein automatischer Test hält es fest. Gespielt hat es noch niemand;
die Probe in der letzten Spalte ist deine.

| Paket | Was jetzt gilt | Geprüft | Deine Probe |
|---|---|---|---|
| 0.1 Hangar (A2-02) | Die Konsole im Pod öffnet den Hangar in Akt 2 wieder, bei jeder Benutzung (`65503a33`). | Test | Akt 2 ab Checkpoint 0 und ab 2: Konsole benutzen, Hangar öffnet, auch ein zweites Mal. |
| 0.1 Hüllenstück (A2-03) | **Offen.** In der Simulation läuft der Abschnitt durch. Es fehlen `godot.log` und `saves/story.json` vom Test-PC. | – | – |
| 0.2 Geräusche (A1-33) | Die Stille eines Films überdauert den Film nicht mehr (`30fffe15`, auf `main`). | ohne Bild im Log bei 30, 60 und 120 Bildern je Sekunde | Prolog bis zum Ende, dann Akt 1 in derselben Sitzung: Schüsse, Schritte und Zellen sind zu hören. |
| 0.3 Leistung messen (G-03), erste Hälfte | Ein Werkzeug misst die Bildrate in Akt 1 am Pod, am Friedhof und am Kraterrand, mit der ganzen HD-Optik und mit je einem Schalter aus (Licht, Effekte, Wetter, Szenerie, HD-Modelle, gemaltes Gelände). Die feineren Einstellungen kommen erst nach deinen Zahlen (`8a4ad77a`). | Ein Probelauf hier: Friedhof auf High 105 Bilder/s | **Auf dem Test-PC:** `powershell -File tools/bench/story-fps.ps1` (rund 18 Minuten, PC in Ruhe lassen). Die Tabelle am Ende oder `build/story-fps.csv` schicken. |
| 0.4 Thresher-Jagd (P-10, E7) | Hat der Thresher das Trio gesehen, folgt er ihm in die leeren Klammerlücken und Buchten und in den Nordgang, rückt bis auf Schussweite (30 m) heran und sucht danach 22–30 s im Jagdtempo von wechselnden Plätzen aus, statt am Lückeneingang hin- und herzuschwenken. Sicher bleibt, was sichtbar zu eng ist: 3-m-Schächte, Gasse und Kriechgang der Insel, Graben, Südstreifen, E-Nische, Leitstand und Lücken, in denen eine Maschine hängt. Seine Runde und der Posten vor Tor H sind unverändert; ist Tor H offen, jagt er wieder in eigener Größe und kommt nicht hindurch (`19c4e979`). | Test an 41 Plätzen der Decks A und B: wo er hinpasst oder Sicht hat, trifft er nach 3 bis 27 s | Prolog Abschnitt 2: sich vor ihm in eine leere Lücke oder hinter einen Portalträger im Nordgang stellen (er muss kommen und treffen). Danach in einen Schacht kriechen (er darf nur hineinschießen, wenn er Sicht hat). **Besonders ansehen:** Sein gezeichneter Körper ist 15 × 11,6 m, die Lücken sind 10 m breit. Ob er dort sichtbar durch Wände oder Klammern ragt, hat noch niemand im Bild geprüft. |
| 0.4 Thresher-Licht (P-06, Gerüste aus P-09) | Das Licht des Threshers und die roten Lampen der anderen befallenen Maschinen enden dort, wo auch die Sicht der Simulation endet: an jeder Wand, Innenecke, Decke und an jedem hohen Stapel. Dafür stehen unsichtbare Schattenkörper aus den Wand- und Stapelzellen der Simulation hinter den Wandflächen. Die Rohrgerüste der Reihen sind so dicht, wie die Simulation sie zählt: Eckpfosten, vier Rohrlagen vom Boden an aus unverzerrten Teilen, Wandmodule an den Stirnseiten, eine Stahlplatte als Dach. Die verzerrten Handräder an Gerüsten und Ventilrohren sind weg (`70ebbcbd`). | Test, ein Bild aus dem Nordgang: Das Licht fällt nur durch die Lücke, hinter dem Gerüst ist es dunkel, mit scharfer Kante | Prolog Abschnitt 2, Deck B: Thresher vor der Reihe, selbst im Nordgang stehen. Hinter den Gerüsten darf kein Licht liegen. Die Gerüste von vorn ansehen: dicht, runde Handräder. **Kosten:** etwa 400 000 Dreiecke mehr auf dem Deck und eine Schattenkarte je feindlicher Lampe in der Nähe. Ob das die Bildrate drückt, zeigt erst dein PC (gehört zu 0.3). |
| 0.5 Namen (G-01, E8) | Die Story-Seite hat keine Namensfelder mehr, die Grunts heißen überall Ike und Bob. Im Koop zeigen die Karte im HUD und die Lobby den Spieler dahinter, z. B. „Ike (Marvin)“. Alte Spielstände mit anderen Namen laden weiter (`85642250`). | Test, Bild der Story-Seite | Story-Seite ansehen. Einen alten Spielstand laden: Karten und Untertitel sagen Ike und Bob. |
| 1.1 Benutzen durch Hinsehen (G-02) | Benutzen und Hacken gilt dem, was man ansieht: Die Blicklinie muss über das Ziel gehen (bis 2 m neben seiner Mitte, bei Maschinen über ihren Körper), oder L-7 steht darauf. Taste, Hinweis und Hacken fragen dasselbe. Um das gemeinte Ziel stehen goldene Klammern. Die Reichweiten sind geblieben (3,5 m an Deckmarken, 4,5 m an Fundstellen, 5 m beim Hacken). Hält man Benutzen, darf man wegsehen (`dbfa8541`). | Test, zwei Bilder an der Pod-Konsole: mit Blick auf sie Klammern und „Hangar öffnen (F)“, mit Blick weg weder noch | Überall, wo man benutzt oder hackt: Prolog Klammer, Terminals, Sicherung; Akt 1 Zellen, Konsole, Kerne. Ist der Spielraum (2 m neben der Mitte) richtig? Reichen Klammern als Hervorhebung, oder soll das Modell selbst aufleuchten? |
| 1.2 Hinweise (P-04, A1-07) | Beim ersten Hören des Threshers steht „[L] Lampe aus“, bis die Lampe aus ist (höchstens 60 s). Am ersten Morgen und nach vier Minuten ohne Fund erinnert „[J] Scanner-Puls“, bis er benutzt wurde. Hinweise auf Tab und Questlog fehlen noch, die kommen mit 1.3 und 1.5 (`1a4ec789`). | Test | Prolog ab Checkpoint 1: auf die ersten Schritte warten, L drücken. Akt 1 ab Checkpoint 3: Zeile bei Sonnenaufgang, J drücken. |
| 1.3 Questlog (A1-06) | K öffnet das Questlog: je Ziel die Teilschritte mit Haken, Zähler (Kerne 2/4) oder „?“ für noch nicht Entdecktes. Akt 1: erste Nacht, Friedhof, Funkmast, Werkstatt, Heckfeld, dazu als Nebenziele der alte Läufer (Kapsel) und die Grabkammer. Akt 2: Rumpf und Brückenkopf. Ein Ziel heißt „erledigt, es gibt noch mehr“, solange Teile fehlen. Das Log liest nur Checkpoint und Funde, es stimmt also auch nach dem Neuladen (`2db553df`). | Test; **im Spiel nicht angesehen** | Akt 1 ab Checkpoint 3: zum Friedhof, zwei Kerne nehmen, K drücken: Kerne 2/4, Rechner und Locator offen. Checkpoint neu laden, K: dasselbe. Passt die Tafel auf den Schirm? |
| 1.4 Zieltext (A1-04, A1-05) | Nach dem Ausrüsten steht bis zum Morgen das Ziel „Bis zum Morgen am Pod bleiben“ (seit 2026-12-19 entfallen: Die Uhr läuft normal, der offene Teil beginnt gleich nach dem Ausrüsten). Akt 1 hat ab jedem Checkpoint durchgehend ein Ziel, außer im Schlussfilm. Beim ersten Gegnerwrack erklärt ein Hinweis einmal, dass Wracks BMU sind und wofür (`6ff47cde`). | Test, Hinweis im Bild gesehen | Akt 1 ab Checkpoint 2: Hangar öffnen, beide Grunts ausrüsten, Ziel bis zum Morgen ansehen. Ab Checkpoint 3: ersten Plünderer zerstören. |
| 1.5 Karte mit Nebel (A1-01, A1-02, A1-08) | Auf dem Absturzplaneten zeigt der Melder das Gelände von oben (160 m, Blickrichtung oben) unter Fog of War. L-7 deckt 90 m um sich auf, der Scannerpuls rund 280 m. Tab öffnet die große Karte mit Nebel, Pod, Zielen, Trio und Questlog daneben; dafür wechselt Tab dort nicht mehr die Waffe. Der aufgedeckte Teil steht im Spielstand. Rauten, Punkte und Kerben haben einen schwarzen Rand (`9b7f5aa7`). | Test (Nebel, Spielstand, Prüfsumme); ein Bild vom Melder: Gelände in der Mitte, Nebel außen. **Die Tab-Karte ist nicht angesehen.** | Akt 1 ab Checkpoint 3: Melder ansehen, ein Stück laufen, J drücken, Tab. Checkpoint neu laden, Tab: dasselbe. Der aufgedeckte Fleck ist eckig (48-m-Felder): stört das? Sind die Rauten auf Sand gut zu sehen? |
| 1.6 Marker (A1-03, E4) | Auf dem Absturzplaneten zeigen Leicht und Normal Zielmarker mit Entfernung wie im Prolog. Schwer zeigt keine, nur den Zieltext (`a4f44112`). | Test, Marker im Bild gesehen | Akt 1 ab Checkpoint 3 auf Normal: Zeiger mit Entfernung zu Friedhof, Funkmast, Werkstatt, Wrack. Auf Schwer: nur Text. |
| 1.7 Download (A1-11, A1-12) | Beim Download liegt ein Bodenring von 25 m um die Konsole, grün solange er läuft, bernsteinfarben und blinkend, wenn er wartet. Das Ziel heißt „Bei der Konsole bleiben: Download N %“, außerhalb „Download unterbrochen: zu weit weg“. Der Rückweg zum Kraterrand ist auf Leicht und Normal markiert (`38ee9451`). | Test | Akt 1 ab Checkpoint 4: zum Heckfeld, Konsole benutzen, Ring ansehen, hinaus- und wieder hineinfahren. |
| 2.2 Nische (P-05) | In der ersten Nische steht ein Block Kistentürme (11 × 3 m, 5 m Durchgang an der Ostwand). Die drei Verstecke liegen dahinter an der Westwand. Während seines ganzen Durchgangs hat der Thresher keine Sichtlinie zum Trio, über 30 s lang stehen nur die Kisten dazwischen. Im offenen Teil der Nische gilt die alte Regel weiter (`f5eab8a1`). | Test | Prolog ab Checkpoint 1: in die Nische, hinter die Kisten. Ansehen, wie die Türme dort wirken und ob der Durchgang als Weg zu erkennen ist. |
| 2.5 Tür H (P-11) | Tor H wartet auf späte Grunts: Ab dem Vorraum wird jeder untätige Grunt jede Sekunde an seinen Platz hinter H geschickt. Ein vom Computer gespielter Grunt, der 30 s nach dem Locator noch draußen ist, wird an seinen Platz gesetzt. Auf einen Mitspieler oder einen liegenden Grunt wird gewartet (`e6c8a729`). | Test | Prolog: allein durch H gehen, die Grunts weit hinten stehen lassen. Ansehen, wie das Hinsetzen wirkt. |
| 2.6 Schützen der Waffenkammer (P-13) | Die Schützen suchen sich einen Platz mit freier Schusslinie, statt hinter dem Schrott stehen zu bleiben. Old Iron schießt über den 2 m hohen Schrott hinweg. Erste Schusslinie nach höchstens 4 s, erster Treffer nach höchstens 9 s; vorher 5,3 s und kein Treffer in 10 s (`6a5e1b48`). | Test | Waffenkammer: Lohnt sich Deckung noch? Wirkt Old Iron fair? |
| 2.7 Old Iron mit Fässern (P-14, E5) | Von jedem Treffer des Trios kommt bei Old Iron ein Zehntel an (ganze Punkte; nach einem Aufprall, 3 s betäubt, voll). Explosivfass: 10 Trefferpunkte, 6 m Radius, kostet ihn 30 % (vier Fässer genügen), das Trio 12 / 25 / 35 % auf Leicht / Normal / Schwer. Sein Ansturm zündet ein Fass und betäubt ihn. Zwei Fässer stehen in der Kammer (Westwand, Wand gegenüber Tor N), vier im Lager am Ende der Frachtrampe hinter Tor N. **Y „Fass tragen“** schickt den nächsten Grunt: er holt eines (etwa 30 s), stellt es dorthin, wohin das Visier zeigt, und weicht zurück; ein getragenes Fass geht bei einem Treffer hoch. Nach zwölf abgeprallten Treffern weist Ike auf die Fässer hin. Protokoll unverändert (`9febc79d`). | Test (13 neue); zwei Bilder: Fass von nah (zwei gelbe Bänder), Kammer von oben mit allen sechs. **Kampf, Explosion und Tragen sind nicht angesehen.** | Prolog ab Checkpoint 10: auf ihn schießen (Funken, kaum Schaden, Ikes Zeile). Y mit Blick auf den Boden, auf eine Wand, auf ihn. Sich hinter ein Fass stellen und ihn anstürmen lassen. Dauert das Holen zu lang? Gehen getragene Fässer zu oft verloren? Soll das Zehntel auch gelten, während er betäubt ist? |
| 2.8 Kistenwände der Flucht (P-15, P-16) | Die Kistenwände werden dort getroffen, wo die Kisten stehen (16 × 2 m statt 16 × 16 m). Die Grunts schießen mit, vorher nie. Visier und Mauszeiger liegen auf den Kisten. L-7 allein braucht 9,1 s, das Trio 6,1 s; die Wand behält 40 Trefferpunkte (`ce6d2286`). | Test | Flucht: auf eine Kistenwand zielen (Visier zeigt ein Ziel) und sie mit der Truppe aufschießen. |
| 3.6 Aufsammel-Effekt (A1-29) | Funde auf Friedhof und Heckfeld verschwinden ohne Funkenregen. Ton und HUD-Zeile bleiben (`746cd7dd`). | nur gebaut | Friedhof: einen Bolter oder Kern aufnehmen. |
| 3.7 Pod-Konsole (A1-14) | Das Display der Konsole ist dunkel, bis der Pod Strom hat, und flackert dann mit den Lampen an (`7bf05073`). | Bild an Checkpoint 1 und 2 | Akt 1 bei Nacht: Konsole dunkel. Zellen einsetzen: Sie geht an. |
| 4.1 Balance, erster Teil (A1-40) | Ike und Bob sind auf dem Absturzplaneten so zäh, wie die Schwierigkeit es vorgibt: Schwer wie ein gegnerischer Grunt 2 (25 Trefferpunkte, 15 Panzerung), Normal anderthalbmal so zäh, Leicht doppelt. Bisher waren sie überall dreimal so zäh. Ihre Waffe ist dieselbe wie die der Gegner. L-7, die geweckten alten Grunts und der Prolog sind unverändert (`cc6cdfa4`). | Test | Akt 1 auf Normal: Heckfeld und Grunt 3. Fallen Ike und Bob jetzt zu schnell? A1-41 (L-7 bekommt kaum Schaden) ist noch offen. |
| 4.1 Balance, zweiter Teil (A1-41) | **Nichts geändert, nur gemessen.** Treffer auf L-7 zählen auf dem Absturzplaneten voll: Die halbe Wucht gilt nur für die Jäger im Prolog, das Schadensbudget nur in der Flucht. In der Simulation (Trio ohne Rekruten mitten aufs Heckfeld gestellt, L-7 steht still, 4 Startwerte je Stufe) fällt L-7 mit seinen 36 Trefferpunkten in 4 von 12 Läufen binnen 40 s, sonst verliert es ein Viertel bis zwei Drittel. Seit dem ersten Teil liegt Bob auf jeder Stufe nach 20 bis 40 s am Boden. Das Heckfeld ist damit schon deutlich härter als im Spieltest; weiter verschärft wird erst nach der Probe. | Messung in der Simulation, kein Test | Heckfeld ab Checkpoint 4 auf Normal, einmal ohne und einmal mit den alten Grunts: Nimmt L-7 jetzt Schaden? Ist es zu hart geworden? |
| 4.2 Wrack des Grunt 3 (A1-42) | Der Grunt 3 auf dem Heckfeld versinkt im Sand, sobald sein Fahrwerk genommen ist (`dabb7948`). | Bild an Checkpoint 4, vorher und danach | Heckfeld: den liegenden Grunt 3 ausschlachten. |
| 4.3 Plünderer (A1-39) | Ein zweites Paar Grunt 1 fährt über den Westteil und die Mitte des Friedhofs, dort, wo man vom Pod her ankommt (`a2f14c38`). | Test | Akt 1 ab Checkpoint 3 zum Friedhof fahren. |
| 4.4 Zittern (A1-37) | Maschinen werden zwischen zwei Simulationsschritten gleichmäßig gezeichnet. Bisher liefen sie dem letzten Schritt mit einer Feder nach: Die gezeichnete Geschwindigkeit schwankte 20-mal pro Sekunde, und Gang, Schwanken und Kamera schwankten mit, in der Ego-Sicht wie von außen (`6951383b`). | Gemessen am Thresher: vorher 2,55 bis 4,67 m/s bei 3,58 m/s im Mittel, jetzt 3,57 bis 3,58. Nicht mit eigenen Augen in der Ego-Sicht gesehen | Fahren und Drehen in beiden Sichten. Zittert noch etwas (auf unebenem Boden, beim Schwanken)? Zum Vergleich bringt `MACHINES_STEP_SPRING=1` die alte Feder zurück. |
| 4.5 Drohne und Third Person (A1-38, E3) | Am ersten Morgen liegt eine Kameradrohne im Sand, 59 m nordöstlich vom Pod auf dem Weg zur nächsten Zelle (652, 2440), mit rot blinkender Lampe. Hinsehen und F halten nimmt sie; die Sicht springt dann hinter L-7. **U** oder das Mausrad schalten zwischen Ego und Drohne. Nachts und im Prolog gibt es sie nicht; im Pod und im Grab bleibt es Ego-Sicht (die Kamera kennt keine Deckwände). Der Fund steht bei den übrigen Funden im Spielstand und gilt auch in Akt 2, die Wahl der Sicht ist eine eigene Einstellung. Protokoll unverändert (`8361542b`). | Test (8 neue); ein Bild: Die Drohne liegt am Morgen sichtbar im Sand. **Die Drohnensicht selbst ist nicht angesehen.** | Akt 1 ab Checkpoint 3: Drohne finden und nehmen, U und Mausrad. In der Drohnensicht benutzen, hacken, schießen, Tab und K. In den Pod und wieder hinaus (direkt davor kann die Kamera in die Podwand geraten). Checkpoint neu laden. |
| 4.6 HUD (A1-09, A1-10) | Der Scanner hat ein Feld neben den Waffen: grüne Ringe, wenn er bereit ist, sonst die Sekunden bis dahin, der Balken füllt sich, darunter die Taste. Die Karten von Ike und Bob zeigen das grüne Einheitenbild des Spiels (`f3450553`). | Bild im Pod und auf der Ebene, bereit und nach einem Puls | Akt 1: Scanner auslösen und das Feld herunterzählen sehen. |
| Spielstände (16.12.) | Die Story hat echte Spielstände statt Kontrollpunkte: Ort, Gegner, Türen, Funde, Aufträge und Zeit sind nach dem Laden genau wie beim Speichern. Das Spiel sichert selbst bei jedem Ebenenwechsel, Fund und Abschnitt, jede Minute, solange niemand hinter dem Trio her ist, und beim Verlassen. „Weiter“ und die Karte nach einer Niederlage laden den letzten Stand. Online gelten weiter die Kontrollpunkte. | Test und Bilder vor und nach dem Laden | Mitten in Akt 1 oder im Bunker über das Menü verlassen und auf der Story-Seite „Weiter“ drücken. |
| Ausrüstung (16.12.) | L-7, Ike und Bob behalten beim Wechsel in Bunker, Grabkammer, Akt 1 und Akt 2 genau das, was sie trugen. Vorher standen Ike und Bob im Bunker ohne Waffen da. | Test | Beide ausrüsten, in den Bunker fahren und zurück. |
| Neuer Bunker (17.12.) | Der im Baukasten gezeichnete Bunker ist im Spiel: drei Ebenen mit Rampen, Geheimwände, Hinterhalte, Hebel und Konsolen, drei BMU-Lager, alter Bolter und alte Gatling. Licht kostet 100 BMU und einen Hack an der Licht-Konsole. Ersetzt den bisherigen Bunker. | Test | Einmal ganz durchspielen; auf die zwei Feuertürme am Generator und die Pulstürme in der Waffenkammer achten, sie töten L-7 in wenigen Sekunden. |

**Fragen, die beim Bauen aufkamen** (keine davon hält etwas auf):

1. 1.6: Auf Leicht und Normal sind jetzt auch die Zellen der ersten Nacht und Akt 2 markiert, weil die Regel für den
   ganzen Absturzplaneten gilt. Soll die Nacht ohne Marker bleiben?
2. 1.6: Die goldenen Rauten an Funden (12 m Reichweite) sind auf jeder Schwierigkeit gleich. Sollen sie auf Schwer
   auch weg?
3. 1.4: Den BMU-Hinweis gibt es nur als Zeile im HUD. Soll Ike ihn auch sagen? Vorschlag: „Ihre Wracks sind BMU.
   Fahrt drüber: Das bezahlt das Flicken und das Wecken alter Grunts.“
4. 0.5: Das Schild über einem Grunt in der Welt zeigt im Koop wie die Karte „IKE (NAME)“. E8 nennt nur Karte und
   Lobby. Soll über dem Grunt nur „IKE“ stehen?

**Nebenbefunde** (noch ohne Paket):

- 1.5: Der Kartenstand reist als neues Feld `Seen` in den Story-Optionen mit, so wie Funde und BMU. Relay und
  Protokollnummer sind unberührt, ein älteres Spiel liest darüber hinweg. Wenn das nicht sein soll, bleibt der Nebel
  nur für die Dauer einer Partie. Nur L-7 deckt auf, die Grunts nicht. Bis zu 8 s neu Aufgedecktes gehen verloren,
  wenn man ohne Checkpoint über das Menü aussteigt.
- 1.5: Das Kartenbild von Akt 1 wird beim ersten Laden aufgenommen. Geschieht das nachts, kann es dunkel sein; nicht
  geprüft.

- 0.4 Licht: Der gezeichnete Lichtkegel wird im Alarm zu einem 12-Grad-Strahl von 46 m, die Simulation rechnet mit
  ±25 Grad und 40 m. Das sieht gewollt aus und ist geblieben. Kistentürme und Container lassen in den oberen Lagen
  noch Durchblicke, das Licht hält ihr Kern auf. Die kleinen Lampen der Waffenkammer und der Flucht werfen weiter
  keine Schatten.
- Im Sichttest hat der Thresher L-7 mit eingeschalteter Lampe in der Bucht n4 von Deck A zweimal im Vorbeigehen
  nicht bemerkt (14 m Abstand, Verdacht 0). Nicht untersucht.

- 0.4: Eine Suche nur nach Gehör (nie gesehen) und eine Suche nach einem Köder laufen wie bisher: langsam und in
  eigener Größe. Jagend kann er jetzt von der Buchtmündung des Grabens in die E-Nische und durch die Reihen in den
  Südstreifen von Deck A schießen (Treffer nach 13 bis 18 s an drei von vier Stellen), sein Körper bleibt draußen.

- Liegen zwei Ziele in derselben Richtung, überdecken sich ihre Zeiger im HUD („Wrack 79 m“ über „Friedhof 1341 m“,
  gesehen am Heckfeld). Gehört zu 1.6.
- Auf dem Heckfeld ab Checkpoint 4 zerstören die Wachen L-7 in etwa zehn Sekunden, wenn die Truppe mitten im Feld
  steht. Das spricht gegen A1-41 („kaum Schaden“) an dieser Stelle und gehört in die Balance von 4.1.

- 2.2: Hinter den Kistentürmen findet der Thresher das Trio auch mit eingeschalteter Lampe nicht. Das ist einmal
  gemessen, nicht als Test festgehalten. Soll eine Lampe hinter Kisten verraten?
- 2.8: Gasleitung und Kranschloss trifft das Visier der Ego-Sicht weiterhin nicht. Der Test „Läufer erreichen den
  Pod“ verlangt jetzt vier von zehn Startwerten statt sechs: Über 24 Startwerte kommen 13 an (vorher 11), unter den
  ersten zehn aber nur vier.

**Zurückgestellt: 3.5 steile Hänge (A1-22).** Die Fahrphysik sperrt keine Hänge. Gesperrt wird in der Karte selbst:
`tools/planet-maker/wrackoede.py` macht Boden über 32 Grad zum Hindernis (`STEEP_DEGREES`) und schließt außerdem das
Innere des Kraters, egal wie flach es dort ist. Das ist die Stelle mit Sandtextur nahe dem Schiff. Die Karte neu zu
erzeugen braucht Python mit numpy und Pillow, das es auf dem Desktop nicht gibt, und der Krater wird mit 3.1 (E2)
ohnehin umgebaut. 3.5 gehört deshalb zu 3.1: dort die Grenze anheben und den Kraterrand sichtbar als Fels schließen.

## Entscheidungen

Am 12.12.2026 entschieden: E1 bis E6 wie empfohlen, E7 und E8 kamen bei der Voruntersuchung von Phase 0 dazu. Die
rechte Spalte gilt damit als Vorgabe für die Pakete.

| # | Frage | Entscheidung |
|---|---|---|
| E1 | **Akt 2 neu schneiden oder in Akt 1 einfügen?** („Akt 2 müssen wir nochmal anfassen. Oder mergen. In Akt 1.“) | Abschnitt 1 (Hüllenstück, Rekruten) wird eine vierte freiwillige Vorbereitung in der offenen Mitte von Akt 1, so steht es als offener Punkt schon in STORY.md („das Hüllenstück schon in Akt 1“). Der Brückenkopf mit dem nächtlichen Überfall wird das Finale von Akt 1 nach dem Kraterrand. Akt 2 beginnt dann mit „Der Riss“ direkt am Wrack, nicht am Pod. So läuft niemand denselben Weg zweimal. |
| E2 | **Den Krater gar nicht mehr betreten?** („Vielleicht sollte man gar nicht runter in den Krater können. Das finde ich am besten.“) | Ja. Der Krater wird größer und ist vom Rand nur zu sehen. Das Heckfeld zieht nach draußen an eine Rettungskapsel der Überlebenden: Von dort kommen die Wachen, dort steht die Konsole mit dem Dozer-Bauplan. Dann ergibt auch „Ich will das Lager sehen, vom Kraterrand aus“ wieder Sinn. In Akt 2 führt „Der Riss“ von außen ins Wrack, ohne den Kraterboden. |
| E3 | **Wann findet man die Drohne für die Third-Person-Sicht?** | Am ersten Morgen in Akt 1, nahe am Pod (zum Beispiel in den Trümmern, in denen nachts die Zellen lagen). Dann ist die Ego-Sicht in der Nacht noch Horror, und ab dem Tag kann man wählen. |
| E4 | **Wegpunkte nach Schwierigkeit.** Heute zeigt der Absturzplanet auf keiner Stufe Marker. | Leicht und Normal: Marker mit Entfernung wie im Prolog. Schwer: nur der Zieltext oben und das Questlog, keine Marker. |
| E5 | **Old Iron mit Fässern:** liegen die Fässer fest in der Kammer, oder tragen Ike und Bob sie heran? | Beides in Stufen: Zwei Fässer stehen an festen Stellen, auf die man ihn mit seinem Ansturm locken kann. Weitere bringen Ike und Bob auf Befehl aus einem Nebenraum. Seine Panzerung hält Bolter fast ganz ab. |
| E6 | **Die Sicherung im Prolog: umbauen oder streichen?** („da war ja nichts dabei dann“) | Umbauen: Die Sicherung ist sichtbar (eigenes Mesh, leuchtet), der Weg zu ihr führt an der Runde des Threshers vorbei, und mit ihr in der Hand ist L-7 langsamer und lauter. Sonst streichen. |
| E7 | **Darf der Thresher bei der Jagd in die Gassen und den Nordgang des Wartungsdecks?** Heute sperrt sie eine Regel für ihn (Zonen „nothresher“), obwohl er mit gut 5,8 m Breite in die 10 bis 12 m breiten Gänge passen würde. („Vielleicht sind ein paar Gassen programmatisch für ihn zu eng, aber optisch überhaupt gar nicht.“) | Was zu eng aussieht, ist für ihn zu eng, und umgekehrt. Bei Jagd und Suche folgt er überall hin, wo er sichtbar hineinpasst. Sichere Verstecke müssen sichtbar zu eng sein (Schächte, Kisten wie in P-05). Seine Runde bleibt, wie sie ist. |
| E8 | **Namen im Koop, wenn sie fest sind (G-01)?** Heute zeigt ein Grunt im Koop den Namen der Person, die ihn spielt. | Untertitel und Zeilen sagen immer Ike und Bob. Die Karte im HUD und die Lobby zeigen dazu den Namen der Person, z. B. „Ike (Marvin)“. |

## Die Liste

Jeder Punkt hat eine Nummer, damit man ihn im Commit nennen kann: **P** Prolog, **A1** Akt 1, **A2** Akt 2,
**G** alles, was überall gilt. Die Spalte „Paket“ verweist auf den Plan unten.

### Prolog („Fehler“, auf dem Mutterschiff)

| # | Punkt | Stelle im Code (Startpunkt) | Maßnahme | Paket |
|---|---|---|---|---|
| P-01 | Die beiden Grunts in den Klammern hängen zu tief. Sie sollen wirklich in der Klammer hängen und bei der Befreiung herunterfallen. | Abschnitt 1, `sim/Machines.Sim/Story/Prologue.cs`, Klammern in `game/scripts/Game.Story*.cs` und im Deck (`tools/deck/`) | Höher hängen, Füße frei. Beim Hack fallen sie mit kurzem Sturz und Aufsetzen (Staub, Klang). | 2.1 |
| P-02 | Am ersten Ausgang hängt ein Bildschirm in der Luft. Er gehört an die Wand. | Requisiten des Startraums (Deck-Generator `tools/deck/`, Darstellung in `game/scripts/DeckView*.cs`) | An die Wand setzen, mit Halterung. | 2.1 |
| P-03 | Das rote Warnlicht hängt ebenfalls etwas in der Luft. | wie P-02 | An Wand oder Decke setzen. | 2.1 |
| P-04 | Es fehlt ein Hinweis auf die Taste, mit der man das Licht ausmacht. | `sim/Machines.Sim/Story/StoryLampCommand.cs`, HUD `game/scripts/Game.StoryHud.cs` | Einmal „[Taste] Scheinwerfer aus“ zeigen, wenn der Thresher zum ersten Mal zu hören ist, bis man es einmal getan hat (wie der Sprint-Hinweis). | 1.2 |
| P-05 | In der ersten Nische fehlen Kisten zum Verstecken. Jetzt streift der Blick des Threshers über einen, und man wird trotzdem nicht gesehen (Licht aus, still): Das wirkt wie ein Fehler, nicht wie Verstecken. | Sichtregeln `StorySight.cs`, `StoryStealth.cs`, `StoryDirector.Stealth.cs`; Nischen im Deck | Kisten in die Nische stellen, hinter denen man wirklich verdeckt ist. Die Regel „still und dunkel = 10 m“ beibehalten, aber Deckung soll sichtbar der Grund sein, warum er einen nicht sieht. | 2.2 |
| P-06 | Das Licht des Threshers geht manchmal durch Wände. | Scheinwerfer des Threshers in `game/scripts/Game.StoryEyes.cs` / `Game.StoryStealth.cs` | Schatten des Spotlights prüfen (Shadow an, Bias, Reichweite). Wo Wände keine Schatten werfen, das Licht an der Sichtlinie der Sim kappen, die schon an Wänden endet. | 0.4 |
| P-07 | Die Sicherung sieht man nicht. Man nimmt sie „komplett random an irgendeiner Kiste“. | `sim/Machines.Sim/Story/Prologue.Section2Fuse.cs` (`FuseAt = "146,114"`, `FuseSlotAt = "207,117"`, `FuseSeconds`) | Mesh für die Sicherung und für den leeren Steckplatz (verbrannte alte Sicherung daneben), Hervorhebung beim Hinsehen. Siehe G-02 und E6. | 2.3 |
| P-08 | Der Botengang für die Sicherung ist langweilig: hin, holen, zurück, einsetzen, „da war ja nichts dabei“. | wie P-07 | Nach E6 umbauen (siehe P-07). | 2.3 |
| P-09 | In einem großen Raum (Wartungsdeck) sind die Meshes mit Rohren und Handrad stark gestreckt. | Ventile der Ablenkung (Abschnitt 2), Platzierung im Deck-Generator `tools/deck/` und in `game/scripts/DeckView*.cs` | Nur gleichmäßig skalieren. Wo ein langes Stück gebraucht wird, das Rohr aus mehreren Stücken setzen statt eines zu strecken. | 2.1 |
| P-10 | Auf dem Wartungsdeck hat der Thresher den Spieler gesehen. Der ging zur Seite, machte das Licht aus und stellte sich hinter einen der gestreckten Rohrblöcke. Danach kam der Thresher nicht mehr an ihn heran, „hampelte rum“, blieb dort hängen und folgte auch nicht zum Hauptrechner. | Jagd und Wege des Threshers: `StoryDirector.Stealth.cs`, `StoryStealth.cs`, `tests/Machines.Tests/Story/PrologueThresherTests.cs` | Wer nah entdeckt wird, soll verfolgt und zerstört werden: Der Thresher läuft zur letzten bekannten Stelle, um Hindernisse herum, und sucht dort. Es darf keine Stelle geben, an der er feststeckt. Dann muss man beim Öffnen des Tors wirklich unentdeckt bleiben. Test: entdeckt werden und hinter jede Deckung des Decks laufen. | 0.4 |
| P-11 | Als der nächste Grunt hereinkam, ging die Tür zu. Das ergibt Sinn, aber wer zu spät ist, soll noch durchkommen, denn die Grunts brauchen manchmal ewig. | Tür H, `Prologue.Section2Fuse.cs` (Tür H an der Wachstelle), `StoryDirector.Gates.cs` | Die Tür schließt erst, wenn alle drei durch sind oder nach einer Frist, in der die KI-Grunts gezielt aufschließen. | 2.5 |
| P-12 | Nach dem Hack des Rechnerkerns kommen im nächsten Raum zwei Plattformen zum Halten. Was macht man da? Stellt sich ein Grunt darauf und hält? „Komplett komisch und überhaupt nicht immersiv.“ Man hackt dann und es geht direkt weiter. | Abschnitt 4/5 (`Prologue.cs`, `StoryDirector.Gates.cs`), Halteflächen der Grunts | Ersetzen durch etwas, das man versteht: Die Grunts halten ein Gitter oder Schott sichtbar mit dem Körper auf (wie in STORY.md „Gitter zuhalten“ beschrieben), mit Animation und Zeile, während L-7 hackt. Ohne erkennbaren Zweck streichen. | 2.4 |
| P-13 | In der Waffenkammer sind die Gegner zu dumm zum Treffen, sobald etwas Schrott vor ihnen liegt. | `StoryDirector.Armoury.cs`, `Prologue.Section6.cs`, Sichtlinie der Schützen | Gegner, deren Schusslinie blockiert ist, gehen auf eine freie Position, statt stehen zu bleiben. Schrott, der niedriger als die Waffe ist, blockiert nicht. | 2.6 |
| P-14 | Der Bosskampf ist zu eintönig. Man soll ihm mit Waffen wenig Schaden machen und ihn zu Explosivfässern locken müssen, oder Ike und Bob tragen Fässer zu ihm. | Old Iron, `StoryHeavy.cs`, `StoryDirector.Armoury.cs` | Nach E5: zwei feste Fässer in der Kammer, weitere tragen Ike und Bob auf Befehl heran. Neu: Explosivfass (Requisit, das hochgeht und Schaden im Umkreis macht) und der Befehl „Fass tragen“ für die Grunts. | 2.7 |
| P-15 | Bei der Flucht kann man sich nicht durch die Kisten schießen. | Abschnitt 7, `Prologue.Section7.cs`, `game/scripts/Game.StoryEscape.cs` | Die Kisten im Weg sind zerschießbar, oder es liegen Sprengkisten dort bzw. man holt eine aus dem Gang. | 2.8 |
| P-16 | Bei den Kisten muss man genau auf eine Stelle zielen, erst dann erscheint das Fadenkreuz-Ziel, und selbst dann trifft man schlecht. | Zielerfassung `game/scripts/Game.Aim.cs`, Trefferform der Kisten | Die ganze Kiste ist Ziel (Trefferform = sichtbare Form), und Treffer auf ihr zählen. | 2.8 |

### Akt 1 („Gestrandet“, Wracköde)

**Orientierung und Anzeige**

| # | Punkt | Stelle im Code (Startpunkt) | Maßnahme | Paket |
|---|---|---|---|---|
| A1-01 | Die Scannerkarte unten rechts soll die Umgebung zeigen, mit Fog of War, den man nach und nach aufdeckt. Der Locator deckt die Karte auf. | Bewegungsmelder in `game/scripts/Game.StoryHud.cs`; Draufsicht-Renderer `game/scripts/MiniMaps.cs` (nimmt jede Karte einmal senkrecht von oben auf, gespeichert unter `classic/minimaps/…`) | Das Bild von `akt1.scn` aus `MiniMaps` als Untergrund des Melders, darüber eine Maske, die sich um L-7 (und beim Scannerpuls weiter) aufdeckt. Die Maske gehört zum Spielstand. | 1.5 |
| A1-02 | Auf Tab eine große Karte: dieselbe Draufsicht in groß. | wie A1-01 | Vollbildkarte mit Fog of War, Zielen, Pod und Questlog daneben. | 1.5 |
| A1-03 | Auf Schwer im Story-Modus keine Wegpunkte, nur die Ziele oben, „dann ist es nicht so stumpf, so ein Punkteabgeklapper“. | `StoryDifficulty` in `sim/Machines.Sim/Story/StoryOptions.cs`; Marker in `StoryMarks.cs` / `Game.StoryHud.cs` | Nach E4: Leicht und Normal mit Markern, Schwer ohne. | 1.6 |
| A1-04 | Nach dem Öffnen des Hangars steht kein Ziel mehr da, man ist „ein bisschen lost“. | `sim/Machines.Sim/Story/Act1.cs:493` setzt „Fit out Bob and Ike“, `Act1.cs:501` (`fitted`) setzt `new Objective(null)`: Von da bis zum Morgen (gut zwei Minuten) gibt es kein Ziel. | Auch in der Dämmerung ein Ziel zeigen („Bis zum Morgen am Pod bleiben“ oder schon „Die Gegend erkunden“). | 1.4 |
| A1-05 | Es ist unklar, wo man die „Wrackteile“ findet. Vermutlich lassen Gegner sie fallen, aber das versteht man als Spieler nicht. | BMU aus Wracks, `sim/Machines.Sim/Story/StoryScrap.cs` | Beim ersten zerstörten Gegner einmal sagen, dass seine Teile BMU sind und wozu sie dienen (Flicken, alte Grunts). Im Questlog erklären. | 1.4 |
| A1-06 | Ein Questlog, in dem man genau sieht, was geschafft ist. „Ich bin nicht sicher, ob ich alle Teile auf dem Friedhof gefunden habe. Oben steht 1 von 3, das ist nicht transparent genug.“ | Zieltext in `Act1.cs` (`GoalsObjective`, `CellsObjective`), Funde in `saves/story.json` | Questlog (eigene Taste und auf der Tab-Karte): je Ziel die Teilschritte mit Haken, z. B. Friedhof: Kerne 2/4, alter Rechner ✓, alter Locator ✓, Kapsel ?. | 1.3 |
| A1-07 | Interessante Ziele sieht man auf der Minimap erst nach J. Es sollte darauf hingewiesen werden, dass man J drücken soll, besonders auf dieser Karte. | Scannerpuls (J), STORY.md „Vier Verbesserungen danach“ | Hinweis „[J] Scannerpuls“ am ersten Morgen und wieder, wenn man länger nichts findet. | 1.2 |
| A1-08 | Die Marker der interessanten Punkte haben fast die Farbe des Sands und sind schlecht zu sehen. | goldene Rauten in `Game.StoryHud.cs` | Schwarzer Rand um Rauten und Punkte. | 1.5 |
| A1-09 | Der Scanner könnte als Waffe oben links stehen, damit man sieht, wann er wieder bereit ist. | Waffenliste im HUD oben links (`game/scripts/Game.StoryHud.cs` / Wired-HUD) | Den Scanner als Werkzeug in die Leiste, mit Abklingzeit. | 4.6 |
| A1-10 | Die Symbole von Ike und Bob unten links sollen die des eigentlichen Spiels sein: das grüne Einheitensymbol, das man in der Ego-Sicht rechts sieht. Also die Grunt-Symbole. | Karten der Grunts in `Game.StoryHud.cs` | Die Einheitensymbole des Spiels (Grunt) verwenden. | 4.6 |
| A1-11 | Beim Download am Heckfeld ist unklar, was zu tun ist. Der Tester lief weg, kam zurück, dachte, er müsse Wrackteile sammeln. Man muss am PC stehen bleiben. | `sim/Machines.Sim/Story/Act1.Wreck.cs:76` (`DownloadReach = 25`), `:200` | Ein Ring auf dem Boden zeigt den Bereich, der Zieltext sagt „In der Nähe der Konsole bleiben“, und der Balken hält sichtbar an, wenn man zu weit weg ist („Download unterbrochen: zu weit weg“). | 1.7 |
| A1-12 | „Zum Kraterrand“: Wo ist der? Kein Hinweis, wohin, und der Rand ist breit. | `Act1.RimView`, `Act1.Finale.cs` | Ziel als Ort auf der Karte, auf Leicht/Normal mit Marker. Nach E2 liegt der Aussichtspunkt ohnehin woanders. | 1.7 |
| A1-13 | „Ich will das Lager sehen, vom Kraterrand aus“ ist dumm, wenn man direkt davor steht. | Zeile in `Act1.Finale.cs` | Erledigt sich mit E2 (Heckfeld außerhalb des Kraters). Sonst die Zeile ändern. | 3.1 |

**Welt und Optik**

| # | Punkt | Stelle im Code (Startpunkt) | Maßnahme | Paket |
|---|---|---|---|---|
| A1-14 | Die Konsole im Pod soll erst ein Bild zeigen, wenn der Pod wieder Strom hat. | Innenraum des Pods in `game/scripts/Game.StoryAct1.cs` | Bildschirme schwarz bis zum Strom, dann mit Flackern an. | 3.7 |
| A1-15 | Die alten Pods auf dem Friedhof blasser zu machen ist eine gute Idee, sieht aber nach Plastik aus. Es braucht eine Sandtextur darüber, an manchen Stellen. | Requisiten aus `tools/planet-maker/wrackoede.py`, Material in `game/scripts/Game.StoryAct1*.cs` | Statt nur zu entsättigen: eine Sand- und Staubschicht nach oben gerichteten Flächen und nach Höhe über dem Boden (Shader), plus Sandverwehungen am Fuß. | 3.2 |
| A1-16 | **Trümmerteile überarbeiten** („Nicht vergessen, schreib das auf die Liste“): verkohlte Metallteile, schwarz und glühend. | `sim/Machines.Sim/Story/StorySkyfall.cs`, `game/scripts/Game.StorySkyfall.cs` | Neue Modelle: verbogene, verkohlte Rumpfstücke mit glühenden Kanten, die nach dem Einschlag langsam abkühlen. | 3.4 |
| A1-17 | Die Anzeige für herabstürzende Teile soll nur ein Schatten sein, kein künstlicher Rahmen. | wie A1-16 | Schatten am Boden, der wächst und dunkler wird, statt Rahmen/Ring. | 3.4 |
| A1-18 | Die schwarzen Streifen beim Einschlag eines Meteors oder Wrackteils und der Rauch/Staub nach oben sehen komisch aus. Vielleicht Rauschen über den Rauch legen. | Einschlag in `game/scripts/Game.StorySkyfall.cs` | Streifen kürzer und unregelmäßig, Rauch mit Rauschtextur (Flipbook wie beim Wrackrauch in `Effects.Wreck.cs`). | 3.4 |
| A1-19 | Die alten Grunts, die im Sand stecken, brauchen Waffen, sonst sind sie an einer Stelle offen. Das Modell wirkt außerdem am Kopf und an der rechten Seite (in Blickrichtung) kaputt. | Requisiten in `tools/planet-maker/wrackoede.py`, Modelle aus `tools/blender/recipes` (laut STORY.md Platzhalter) | Waffe an die Requisiten, Modell reparieren (oder die Neubauten der Prototypen vorziehen). | 3.3 |
| A1-20 | Der alte Rechner soll in einem versunkenen Pod stecken, in den man gerade noch hineinkriechen kann. | Friedhof in `Act1.cs`, `wrackoede.py` | Den Rechner in eine der alten Kapseln setzen, Eingang klein, drinnen dunkel. | 3.3 |
| A1-21 | Man kommt zu nah an das abgestürzte Raumschiff heran und sieht, wie schlecht die Texturen aus der Nähe sind. | Wrack im Krater, `Game.StoryAct1.Wreck.cs` | Mit E2 sieht man es nur noch aus der Ferne. | 3.1 |
| A1-22 | Steile Wände: Das Spiel soll großzügiger sein. Eine Stelle mit normaler Sandtextur nahe dem Schiff konnte man nicht hinunterfahren. | Höchste befahrbare Steigung der Bewegung (Stelle noch suchen, Fahrphysik in `sim/`) | Grenze anheben, beim Hinunterfahren großzügiger als beim Hinauffahren. Nur echte Felswände sperren. | 3.5 |
| A1-23 | Die Fackeln unten im Lager sollen weg: Maschinen brauchen keine Fackeln. Außerdem ist es dort gar nicht mehr dunkel. | `game/scripts/Game.StoryAct1.Camp.cs` | Fackeln entfernen, Arbeitsscheinwerfer reichen. | 3.1 |
| A1-24 | Die Spuren, die beim Wrack nach unten zum Trümmerfeld führen, sehen schlecht aus. Weg damit. | Schleifspuren des Schleppers (`Game.StoryAct1.Wreck.cs` oder Kraterdeko) | Entfernen. Für Akt 2 später neu lösen. | 3.1 |
| A1-25 | Über den meisten Teilen liegt ein seltsamer Effekt: Das Raumschiff glänzt viel zu sehr, plastisch, und alle Kisten sehen komisch aus. | Materialien von Wrack und Kisten, Umgebung/Nachbearbeitung der Story-Welt | Rauheit hoch, Metallic runter, Reflexionen (SSR/Umgebung) prüfen, ebenso Schärfefilter oder Ähnliches, das über alles läuft. Vorher und nachher als Bildpaar. | 3.2 |
| A1-26 | Die Barriere stört: der Kreis, in dem man sich nur bewegen kann. | Sperre des übrigen Kraters (STORY.md: „der Rest des Kraters, Bug und Rumpfmitte, bleibt gesperrt“), `Act1.Wreck.cs` | Mit E2 entfällt sie: Felswände und Kraterrand begrenzen, keine sichtbare Wand. | 3.1 |
| A1-27 | Der Krater soll etwas größer sein, das Schiff nur von weiter weg zu sehen. | `tools/planet-maker/wrackoede.py` | Krater vergrößern, Rand als Aussichtspunkte. | 3.1 |
| A1-28 | Die Wände zum Krater sind treppig abgehackt. Es soll wie ein richtiger Krater aussehen. | Höhen des Kraters in `wrackoede.py`, Gelände-Netz | Glatte, gerundete Hänge mit Wall, Geröll statt Stufen. | 3.1 |
| A1-29 | Der Effekt beim Aufsammeln sieht komisch aus. Den braucht es nicht, oder anders. | Aufnahme von Funden (`StoryField`), Effekt im Spiel | Entfernen oder durch ein kurzes, schlichtes Aufblitzen am Fund ersetzen. | 3.6 |
| A1-30 | Feuer in der Ferne: Um die Feuertextur schimmert das Rechteck der eigentlichen Textur. Vielleicht eingefärbt? | `game/scripts/Effects.Wreck.cs:170` (`WreckFire`, Flammen über `DamageFire`) | Ränder des Flipbooks prüfen (Alpha nicht null, Einfärbung, Mipmaps, Blendmodus). | 3.1 |
| A1-31 | Türme stehen auf Türmen. | `game/scripts/Game.StoryAct1.Camp.cs:161` (`Tower`): Gerüst mit dem Raketenturm des Originals (Missile Emplacement 2) obendrauf | Entweder nur das Gerüst mit Scheinwerfer oder nur ein Turm, nicht beides. | 3.1 |
| A1-32 | Der Löscher sieht noch „komplett Käse“ aus. | Kraterrand-Film `data/planets/wrackoede/kraterrand.cut`, `game/scripts/Game.StoryEraser.cs` | Eigenes Modell oder die schwarz-rote Lackierung der Widow (in STORY.md schon offen). | 4.8 |

**Kampf, Klang und Spielgefühl**

| # | Punkt | Stelle im Code (Startpunkt) | Maßnahme | Paket |
|---|---|---|---|---|
| A1-33 | In Akt 1 sind alle Geräusche nicht zu hören, auch die eigenen Schüsse. Die Musik ist sehr laut, Stimmen hört man. Nachdem man in den Einstellungen die Geräusche leiser und wieder lauter gestellt hatte, ging es. | Lautstärken der Busse beim Übergang Film → Spiel: `game/scripts/Game.StoryFilm.cs`, `Game.StoryAudio.cs` | Vermutlich bleibt der SFX-Bus nach dem Landungsfilm leise oder stumm, und erst das Setzen in den Einstellungen stellt ihn wieder her. Reproduzieren (Akt 1 von vorn), beheben und mit einem Test sichern. | 0.2 |
| A1-34 | Einschläge von Meteoren und Teilen müssen viel lauter sein und aus größerer Entfernung gut zu hören. | `game/scripts/Game.StorySkyfall.cs` (Lautstärke, Reichweite) | Lauter, größere Reichweite, ein tiefes Grollen für die Ferne. | 3.4 |
| A1-35 | Warnrufe der Grunts, wenn ein Meteor oder Trümmerteil kommt. | Zeilen `tools/voice/lines.json`, Auslöser in `StorySkyfall.cs` | Ike oder Bob rufen (z. B. „Von oben!“, „Weg da!“), mit Abklingzeit. | 4.7 |
| A1-36 | Neue Sprüche für Ike oder Bob: „Die Teile können wir gut gebrauchen.“ Beim Zerstören: „Das war’s mit dir.“, „Die Waffen nehme ich.“, „Die Waffe krieg ich.“ Oder einer beschwert sich, dass man ihn jetzt, wo man wieder BMU hat, auch reparieren könnte. | `tools/voice/lines.json`, Auslöser in den Story-Beats | Neue Zeilen mit Auslösern: BMU aufgesammelt, Gegner zerstört, Grunt verletzt und BMU vorhanden. | 4.7 |
| A1-37 | Waffe und Beine in der Ego-Sicht zittern beim Bewegen sehr stark. | Kamera und sichtbares eigenes Modell (Ego-Sicht, `game/scripts/`) | Sichtbares Modell und Kamera im selben Takt interpolieren (Physik-Takt gegen Bildtakt). | 4.4 |
| A1-38 | Third Person soll möglich sein, sobald man auf dem Planeten gestrandet ist. Man findet eine kleine Flugdrohne, und die ist die Third-Person-Kamera. So ist es auch erklärt. | Kamera der Story, Ego-Sicht | Nach E3: Fund am ersten Morgen in den Trümmern nahe dem Pod. Die Drohne ist ein Fund, danach schaltet eine Taste zwischen Ego und Drohne um. Die Drohne folgt hinter L-7. | 4.5 |
| A1-39 | Es könnten mehr Grunts über den Friedhof fahren. | `sim/Machines.Sim/Story/Act1.Roamers.cs` (heute zwei Grunt 1 über den Ostteil) | Ein weiteres Paar oder eine längere Runde über den Friedhof. | 4.3 |
| A1-40 | Ike und Bob sind zu stark: Ike hat den Grunt 3 fast allein besiegt. | Werte der Begleiter (`Companions.cs`, Ausrüstung aus dem Pod-Bestand) | Schaden oder Treffsicherheit der KI-Grunts senken. Der Grunt 3 ist ein Brocken, den man gemeinsam knackt. | 4.1 |
| A1-41 | Als L-7 bekommt man manchmal gar keinen Schaden. Beim Lager unten hat die Truppe alle verprügelt und kaum Schaden genommen. | `StoryHarm.cs` (halbe Wucht der Jäger im Dunkeln, volle bei Tag laut STORY.md) | Prüfen, ob die Treffer auf L-7 bei Tag wirklich voll zählen. Das Heckfeld härter machen. | 4.1 |
| A1-42 | Wenn man den Grunt 3 unten ausschlachtet, soll er verschwinden. | `sim/Machines.Sim/Story/StoryScrap.cs` | Ausgeschlachtete Wracks verschwinden (einsinken, zerfallen). | 4.2 |

### Akt 2 („Das Wrack“)

| # | Punkt | Stelle im Code (Startpunkt) | Maßnahme | Paket |
|---|---|---|---|---|
| A2-01 | Man startet wieder am Pod und muss den ganzen Weg noch einmal laufen. „Warum hat man überhaupt einen zweiten Akt daraus gemacht?“ | `sim/Machines.Sim/Story/Act2.cs` (Checkpoint 0 vor dem Pod), Hüllenstück `HULL` in `tools/planet-maker/wrackoede.py` | Nach E1: Akt 2 geht in Akt 1 auf, siehe Phase 5. | 5 |
| A2-02 | Den Hangar zu öffnen ging zu Beginn von Akt 2 nicht. | Hangar in `Act2.cs` (laut STORY.md „der Hangar an der Konsole offen wie am Ende von Akt 1“) | Reproduzieren und beheben. | 0.1 |
| A2-03 | Am abgerissenen Hüllenstück kommt man nicht weiter. | `sim/Machines.Sim/Story/Act2.Hull.cs` | Reproduzieren (Checkpoint 1), Ursache finden, beheben und mit einem Test sichern. | 0.1 |
| A2-04 | In Akt 2 wird es unten wieder dunkel, „so komisch“. | Licht in `Act2.cs` (`Act2.Morning`), Rauch und Dunst des Kraters (`fx_gloom_*` in `Effects.Wreck.cs`) | Licht und Dunst zwischen Ende Akt 1 und Anfang Akt 2 angleichen. | 3.1 |

### Alles, was überall gilt

| # | Punkt | Stelle im Code (Startpunkt) | Maßnahme | Paket |
|---|---|---|---|---|
| G-01 | Die Namen von Ike und Bob sollen nicht anpassbar sein. | `IkeName`/`BobName` in `sim/Machines.Sim/Story/StoryOptions.cs`, `game/scripts/StoryProgress.cs:80`, `StoryProgress.Files.cs:79`, `StoryDesk.cs:174`, `Subtitles.cs:21`, Eingabe auf der Story-Seite | Eingabe entfernen, fest „Ike“ und „Bob“, im Koop nach E8. Alte Spielstände laden weiter. In STORY.md die Entscheidung „Namen der Grunts“ ändern. | 0.5 |
| G-02 | Man muss oft nur ungenau irgendwo stehen, um etwas zu benutzen oder zu hacken. | `sim/Machines.Sim/Story/StoryField.cs:18` (`Reach = 4.5f`), `:21` (`GruntReach = 9`) | Benutzen nur, wenn man hinsieht und nah genug ist: das Ziel wird hervorgehoben, und der Hinweis nennt, *was* man benutzt („Sicherung nehmen“). Reichweite kleiner, Zielen per Blickrichtung. | 1.1 |
| G-03 | Auf Ultra ruckelt es auf einem PC stark, der das Spiel locker schaffen sollte, auf High auch. Vielleicht braucht es genauere Grafikeinstellungen. | Voreinstellungen in `game/scripts/GraphicsSettings.cs` | Erst messen: Bilder pro Sekunde in Akt 1 (Pod, Friedhof, Kraterrand) je Schalter. Dann die teuren Schalter einzeln einstellbar machen (Schatten, Gras, Wolken/Volumetrie, Rauch, Sichtweite). | 0.3 |
| G-04 | Zurückgezogen: „Den Reparaturraum sollte man auch immer zwischen den Wellen aufrufen können, und während einer Welle sollte er einen nicht reparieren. Nee, doch nicht.“ | – | Nichts tun. | – |
| G-05 | Nachtrag 2026-12-13: Alles Aktive mit Abklingzeit (Waffen, Orten, Fähigkeiten, Sprint) soll an einer Stelle des HUD stehen, damit man nicht oben links, unten in der Mitte und rechts nachsehen muss. | Story: `Game.StoryHud.cs` (`StoryTool`, seit 4.6 neben den Waffen). Überleben und Gefecht: `WiredHud.cs` (Leiste unten: `DrawAbility`, `DrawDash`, `DrawSpecial`) | In der Story steht der Scanner schon neben den Waffen. Offen ist Überleben/Gefecht: die untere Leiste als Karten neben die Waffen holen. **Entschieden 2026-12-13: Überleben und Gefecht bleiben, wie sie sind** (Leiste unten). Beispielbilder lagen vor (Schalter `MACHINES_HUD_PREVIEW=beside|under[,demo]`): Fähigkeiten und Sprint rechts neben den Waffen oder in einer Reihe darunter. | erledigt |
| G-06 | Nachtrag 2026-12-13: Die Ladeanzeigen beim Halten sollen gleich aussehen. Beim Hangar und anderen Stellen kam ein grüner Balken, beim Wiederbeleben eines Grunts ein Ring ums Fadenkreuz. | `game/scripts/StoryHud.Holds.cs` (Ring), `StoryHud.Field.cs` (Balken) | Gebaut: Jedes Halten (Stellen auf offenem Gelände wie Hangar, Zellen, Kerne; Rückweg zum Pod; Wiederbeleben; Kabel; Waffenkammer) füllt denselben Ring ums Fadenkreuz. Die Balken von Downloads und Bildschirmen bleiben, das sind keine gehaltenen Tasten. Nicht im Spiel angesehen. Probe: Akt 1 ab Checkpoint 2, Hangar öffnen und B halten. | – |

## Plan

Jedes Paket ist ein eigener Schritt mit Probe. Pakete einer Phase sind voneinander unabhängig, sofern nicht anders
angegeben.

### Phase 0: Was blockiert oder alles verdirbt

| Paket | Inhalt | Probe |
|---|---|---|
| 0.1 | A2-03, A2-02: Akt 2 am Hüllenstück und der Hangar beim Start von Akt 2 | Akt 2 ab Checkpoint 0: Hangar öffnet. Ab Checkpoint 1: alle vier Klammern hacken, Bauplan nehmen, Ziel „Mit dem Trupp zurück zum Pod“ erscheint. |
| 0.2 | A1-33: Geräusche in Akt 1 stumm | Akt 1 von vorn (mit Landungsfilm): Schüsse, Schritte, Zellen sind sofort hörbar, ohne die Einstellungen anzufassen. |
| 0.3 | G-03: Leistung messen, dann feinere Grafikeinstellungen | Messwerte je Schalter stehen in diesem Dokument. Auf High läuft Akt 1 auf dem PC des Testers flüssig. |
| 0.4 | P-06, P-10: Thresher-Licht durch Wände und Verfolgung | Prolog Abschnitt 2: Das Licht endet an jeder Wand. Entdeckt werden, sich hinter jede Deckung des Wartungsdecks stellen: Er kommt heran und erwischt einen. |
| 0.5 | G-01: Namen fest | Story-Seite hat kein Namensfeld mehr, ein alter Spielstand mit anderem Namen zeigt „Ike“ und „Bob“. |

#### Voruntersuchung Phase 0 (12.12.2026)

Aus dem Code gelesen und in der Sim nachgestellt, im Spiel selbst noch nicht geprüft. Die Hilfsprogramme der Läufe
liegen ungetrackt im Worktree `spieltest` unter `build/spieltest-harness/` und lassen sich zu Tests umbauen.

**0.1 Akt 2.** A2-02 ist in der Sim bestätigt: `Act2.cs:180` legt die Konsole an, aber Akt 2 fehlt der Beat, der ihre
Benutzung in den Cue `hangar` umsetzt (in Akt 1 `console_used`, `Act1.cs:496-500`). Die Konsole piept nur und ist danach
weg. Der Hangar-Knopf im Pod geht weiter.

- Maßnahme: den Beat als `Act1.ConsoleBeat` teilen, wie `PodMends()`, und in `Act2.Script` einhängen, mit `Repeat`.
- Test in `Act2Tests.cs`: an der Konsole halten, der Cue `hangar` kommt, beim zweiten Mal wieder.

A2-03 ließ sich in der Sim nicht nachstellen. Ab Checkpoint 0 und 1 kommt man bis „Mit dem Trupp zurück zum Pod“, auch
gefahren statt versetzt, mit Hacks im Tempo eines Menschen und mit Rekruten aus Akt 1. Die Bruchstelle ist 16 m offen,
der Boden eben. Mögliche Ursachen:

1. Rekruten aus Akt 1 rufen den Trupp der Überlebenden sofort. Er rüstet eine Klammer auf, bevor man da ist; die ist
   dann feindlich und muss zerstört werden. Das sieht aus wie Feststecken. Die Tests decken diesen Fall nicht ab.
2. Eine Ausnahme in jedem Frame in `FollowAct2` (über `FollowAct1`, vor `_hud.Refresh()`) friert Ziel und Hinweise ein.
3. Terminals und Konsole sind dunkel und ohne Marker kaum zu finden (Rauten erst ab 12 m), siehe E4.
4. „Hängt fest“ meint ein Ruckeln am Hüllenstück (Nebel, Reflexionssonde, Lampen, 8k-Textur).

Klären lässt sich das mit `godot.log` und `saves/story.json` vom Rechner des Spieltests oder mit einem Godot-Lauf
`MACHINES_STORY=akt2,1` mit Rekruten aus Akt 1 in `MACHINES_STORY_SALVAGE`. Nebenbefund für G-02: Benutzen bricht ab,
wenn L-7 noch rollt, weil `HoldStill` nur die Eingabe nullt und er aus den 4,5 m hinausrollt.

**0.2 Geräusche.** Wahrscheinliche Ursache, aus dem Code (Sicherheit etwa drei Viertel): Die Stille am Ende des
Abwurf-Films (`abwurf.cut:120`, `silence 3` ab 32,7 s) endet genau mit dem Film.

- `EndScene` stellt die Busse wieder her (`FilmCamera.Script.cs:867-870`), beendet aber den Tween aus `Silence()`
  (`:663-683`) nicht. Der läuft im selben Frame noch einmal und setzt alle Busse auf −80 dB.
- Die Busse Effects und Reports leben über das Kapitel hinaus (`GameAudio.cs:43-58`). Akt 1 setzt in
  `StoryAudio.BuildBuses` nur Music, Voice, Thresher, Warning und Film neu.
- Das passt genau zum Befund: Musik und Stimmen laut, Schüsse, Schritte und Zellen stumm, der Regler
  (`GameAudio.SoundVolume`) heilt es. Es tritt nur auf, wenn Prolog und Akt 1 in einer Sitzung laufen.
- Dieselbe Ursache macht die Meldungen eines späteren Gefechts stumm, ebenso das Überspringen eines Films während
  einer Stille.

Maßnahme: den Tween der Stille in einem Feld halten und in `EndScene` vor dem Wiederherstellen beenden. Dazu
`GameAudio.ApplyVolumes()` bei jedem Spielstart (`GameAudio.Create`), das Effects und Reports aus den Einstellungen
setzt. Probe vorab ohne Spieler: `MACHINES_STORY=prolog MACHINES_MAP=prolog MACHINES_CUTSCENE=abwurf --headless
--fixed-fps 60` mit einer Trace-Zeile der Bus-Lautstärken nach dem Film: vorher −80, nachher 0.

Stand 12.12.2026: gebaut auf `spieltest`, beides wie oben. Mit `MACHINES_AUDIO_TRACE=1` schreibt das Log jetzt
`audio buses set: …` bei jedem Spielstart und `audio buses after <Film>: …` im Frame nach jedem Film. Headless mit
Godot 4.8 geprüft (Befehl wie oben, mit `MACHINES_AUDIO_TRACE=1`): Ohne die Behebung stehen nach dem Abwurf bei 60 fps
alle Busse außer Master auf −80, Effects und Reports eingeschlossen. Mit ihr stehen sie bei 30, 60 und 120 fps auf 0.
Die Tests kompilieren diese Dateien nicht mit. Offen ist die Probe aus der Tabelle: Prolog bis zum Ende, dann Akt 1
in derselben Sitzung.

**0.4 Thresher, Licht (P-06).** Sein Scheinwerfer wirft Schatten, aber nicht alles fängt ihn:

1. Die Gerüstreihen (`h`-Zellen) auf Wartungsdeck A und B sind für die Sim feste 8-m-Wände. Im Spiel bestehen sie nur
   aus Eckpfosten und Rohren an zwei Seiten (`DeckLayout.cs:244-252`, ohne Wandflächen). Das Licht scheint durch auf
   jemanden, den die Sim als verdeckt zählt. Das ist dieselbe Stelle wie P-09 und P-10.
2. Die Eckspalten innen werfen keinen Schatten (`DeckView.cs:262`), und die Wandmodule haben nur Vorderseiten. Durch
   die Ecke fällt Licht in den Nachbarraum.
3. Decken werfen keinen Schatten (`DeckView.cs:284-285`). Das zählt beim Gang in Abschnitt 1 (R0 mit 12 m neben R4
   mit 18 m).
4. Andere rote Lampen (der Grunt zum Erschrecken auf Deck A, später Reaper und Commander) haben gar keine Schatten
   (`ActorView.cs:736-746`).

Maßnahme: unsichtbare Schattenkörper aus den Zellen der Sim (Wände und `h`). Dann endet das Licht schon vom Bau her
dort, wo die Sicht der Sim endet. Die Gerüste mit P-09 neu bauen: Stirnwände, Rohre ab 0 m aus ungestreckten Stücken.
Test in `DeckLayoutTests`: Jede Wand und jedes Gerüst wirft bis zu seiner Höhe Schatten. Dazu eine Bildprobe: Thresher
auf `patrol_b_2` nach Norden und in eine Ecke, hinten kein Rot am Boden.

**0.4 Thresher, Verfolgung (P-10).** Nachgestellt ab Checkpoint 4, Runde b auf Deck B. Hinter den sechs Gerüsten im
Nordgang erreicht er einen nie. Er steht 4 s und zielt, dann sucht er auf dem nächsten Feld, auf dem er stehen kann.
Das ist die Mündung der Gasse, 21 m entfernt. Dort schwenkt er 6 bis 12 s hin und her (das „Rumhampeln“) und ist
nach etwa 20 s zurück auf seiner Runde. Ein Fehler im Sinn von Festhängen ist das nicht, eher ein Bündel von Regeln:

1. Die Gassen und der Nordgang sind für ihn absichtlich gesperrt (Zonen „nothresher“, `tools/deck/deck.mjs:403`,
   Test `He_cannot_get_where_the_trio_hides`), obwohl er sichtbar hineinpasst.
2. Die Suche geht zum nächsten Feld statt zu einem, von dem aus er den Ort sieht. Sie ist kurz (15 s) und langsam
   (Tempo 0,4).
3. Bei freier Schusslinie bleibt er stehen, auch jenseits seiner 40 m Schussweite.
4. Ab Checkpoint 5 bewacht er Tor H (`guard_h`, `Prologue.Section2.cs:131`) und folgt nie in Abschnitt 3. Das ist so
   gewollt.

Maßnahme nach E7: Bei Jagd und Suche darf er überall hin, wo er sichtbar passt (wie an Tür D mit kleinerer
Größenklasse; die Prüfung in `deck.mjs` und der Test ziehen mit). Die Suche geht im Jagdtempo zum letzten bekannten
Ort und dauert 20 bis 30 s. Ist der Ort unerreichbar, geht sie zu einem Feld mit Sicht darauf. Bei der Jagd rückt er
auf Schussweite heran. Kommt er einige Sekunden nicht voran, sucht er sich einen neuen Ort. Test über jedes Versteck
von Deck A und B: entdeckt in 20 m, Licht aus, hinkriechen. Er trifft oder kommt binnen 45 s in Berührungsweite, und
er steht bei Jagd oder Suche nie länger als 8 s, ohne zu schießen.

### Phase 1: Interaktion und Orientierung (für alle Akte)

| Paket | Inhalt | Probe |
|---|---|---|
| 1.1 | G-02: präzises Benutzen und Hacken mit Hervorhebung | Prolog Klammer, Terminals, Sicherung; Akt 1 Zellen, Kerne: nur beim Hinsehen aus der Nähe, mit Namen des Ziels. |
| 1.2 | P-04, A1-07: Tastenhinweise (Licht, J, Tab, Questlog) | Jeder Hinweis erscheint einmal im richtigen Moment und verschwindet, sobald man die Taste benutzt hat. |
| 1.3 | A1-06: Questlog | Akt 1 nach dem Friedhof: Das Log zeigt jeden Teilschritt mit Haken, auch nach dem Neuladen. |
| 1.4 | A1-04, A1-05: Lücken im Zieltext, BMU erklären | Akt 1 von Checkpoint 2 bis zum Morgen: Es steht immer ein Ziel da. Beim ersten Wrack sagt jemand, was BMU sind. |
| 1.5 | A1-01, A1-02, A1-08: Karte mit Fog of War auf dem Melder und auf Tab, Marker mit schwarzem Rand | Akt 1: Der Melder zeigt das Gelände, aufgedeckt nur, wo man war. Tab zeigt die große Karte. Rauten sind auf Sand gut zu sehen. |
| 1.6 | A1-03: Wegpunkte nach Schwierigkeit (nach E4) | Normal: Marker zu jedem offenen Ziel. Schwer: keine Marker, nur Text und Log. |
| 1.7 | A1-11, A1-12: Bodenring beim Download, Kraterrand als Ort | Heckfeld: Ring sichtbar, Weggehen hält den Balken mit Meldung an. Ziel „Kraterrand“ steht auf der Karte. |

### Phase 2: Prolog

| Paket | Inhalt | Probe |
|---|---|---|
| 2.1 | P-01, P-02, P-03, P-09: Requisiten (Grunts in den Klammern, Bildschirm, Warnlicht, gestreckte Rohre) | Rundgang durch Abschnitt 1 und 2: nichts schwebt, nichts ist gestreckt, die Grunts fallen aus der Klammer. |
| 2.2 | P-05: Kisten in der ersten Nische | Licht aus, still hinter den Kisten: Er schaut hin und sieht einen nicht, und man versteht, warum. |
| 2.3 | P-07, P-08: Sicherung (nach E6) | Die Sicherung ist sichtbar, der Weg dorthin kreuzt den Thresher. |
| 2.4 | P-12: die zwei Halteplattformen ersetzen | Man versteht ohne Erklärung, was die Grunts tun und warum. |
| 2.5 | P-11: Tür H lässt späte Grunts durch | KI-Grunts trödeln: Die Tür wartet auf sie oder sie schließen auf. |
| 2.6 | P-13: Schützen in der Waffenkammer finden eine Schusslinie | Hinter Schrott stehen: Die Gegner gehen um ihn herum und treffen. |
| 2.7 | P-14: Old Iron mit Explosivfässern (nach E5) | Bolter allein machen kaum Schaden, Fässer entscheiden den Kampf. |
| 2.8 | P-15, P-16: Kisten im Absturz-Lauf | Man schießt sich durch, Treffer auf die ganze Kiste zählen. |

### Phase 3: Akt 1, die Welt

| Paket | Inhalt | Probe |
|---|---|---|
| 3.1 | Krater neu (nach E2): A1-13, A1-21, A1-23, A1-24, A1-26 bis A1-28, A1-30, A1-31, A2-04. Das Heckfeld zieht an eine Rettungskapsel außerhalb. Diese Arbeit ist groß, darum in Teilschritten: (a) Krater größer und glatt, nicht betretbar, keine Barriere; (b) Heckfeld an die Rettungskapsel; (c) Lager aufräumen (Fackeln, Türme, Spuren, Feuer-Rechteck); (d) Licht von Akt 2 angleichen | Je Teilschritt ein Rundgang mit Bildern vom Rand. |
| 3.2 | A1-15, A1-25: Materialien (Glanz von Wrack und Kisten, Sand auf alten Pods) | Bildpaar vorher/nachher an denselben Stellen. |
| 3.3 | A1-19, A1-20: alte Grunts mit Waffen und heilem Modell, alter Rechner im versunkenen Pod | Friedhof: Requisiten sehen ganz aus, in den Pod kann man hineinkriechen. |
| 3.4 | A1-16 bis A1-18, A1-34: Trümmer und Meteore (Modelle, Schatten statt Rahmen, Einschlag, Klang) | Ein Einschlag in 300 m ist deutlich zu hören, der Schatten warnt, das Teil glüht nach. |
| 3.5 | A1-22: steile Hänge großzügiger | Die Stelle beim Schiff (bzw. nach 3.1 ähnliche Sandhänge) lässt sich hinunterfahren. |
| 3.6 | A1-29: Aufsammel-Effekt | Aufnehmen sieht unauffällig aus. |
| 3.7 | A1-14: Pod-Konsole erst mit Strom | Nacht: Bildschirme schwarz, mit dem Strom gehen sie an. |

### Phase 4: Akt 1, Kampf und Spielgefühl

| Paket | Inhalt | Probe |
|---|---|---|
| 4.1 | A1-40, A1-41: Balance (Ike und Bob schwächer, Schaden auf L-7, Heckfeld härter) | Heckfeld ohne alte Grunts ist knapp, Ike allein schafft den Grunt 3 nicht. |
| 4.2 | A1-42: ausgeschlachtete Wracks verschwinden | Grunt 3 ausschlachten: Das Wrack ist danach weg. |
| 4.3 | A1-39: mehr Plünderer auf dem Friedhof | Auf dem Friedhof begegnet man ihnen öfter. |
| 4.4 | A1-37: Ego-Sicht ohne Zittern | Fahren und Drehen: Waffe und Beine laufen ruhig mit. |
| 4.5 | A1-38: Drohne und Third-Person-Sicht (nach E3) | Drohne finden, umschalten, in beiden Sichten spielen. |
| 4.6 | A1-09, A1-10: HUD (Scanner in der Waffenleiste, Grunt-Symbole für Ike und Bob) | HUD zeigt die Symbole des Spiels und die Bereitschaft des Scanners. |
| 4.7 | A1-35, A1-36: neue Sprüche und Warnrufe | Jede neue Zeile fällt im richtigen Moment, nicht zu oft. |
| 4.8 | A1-32: Löscher-Modell | Kraterrand-Film mit dem neuen Löscher. |

### Phase 5: Akt 2 neu schneiden

Nach E1 heißt das: (a) das Hüllenstück als vierte Vorbereitung in die offene Mitte von Akt 1
einhängen (Ziel, Questlog, Funde bleiben gleich); (b) den Brückenkopf mit dem Überfall als Finale von Akt 1 nach dem
Kraterrand; (c) Akt 2 beginnt an einem Einstieg ins Wrack, nicht am Pod, und der Rückweg zum Pod (B) gilt dort auch;
(d) STORY.md, Abschnitte „Akt 1 im Detail“ und „Akt 2 im Detail“, nachziehen. Jeder Schritt mit eigener Probe, die Tests
in `tests/Machines.Tests/Story/Act1Tests.cs`, `Act2Tests.cs` und `Act2BaseTests.cs` ziehen mit.
