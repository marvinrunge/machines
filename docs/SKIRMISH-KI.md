# Skirmish-KI – Review und Plan (Vorschlag)

> Status: Entwurf. Umgesetzt sind die Wahl **Remake-KI / Original-KI** (siehe „Umgesetzt: Original-KI“),
> **Phase 1, die Wirtschaft** (siehe „Umgesetzt: Phase 1“), **Phase 2, das Lategame** (siehe „Umgesetzt: Phase 2“) und
> von Phase 3 **die Stufe Schwer** (siehe „Umgesetzt: Schwer führt Krieg“), dazu **die Erneuerung** (siehe
> „Umgesetzt: Die KI erneuert sich“).
> Phase 0 nur zum Teil: Die Messbank lief, liegt aber noch nicht im Repo.
> Anlass ist das Review eines Testers (gespielt auf 0.7.6 oder kurz danach). Geprüft
> wurde am 2026-12-09 der Stand nach 0.8.1 (`d2a5029`), also **mit** den Skirmish-Verbesserungen aus 0.7.7. Die Zahlen
> unten stammen aus Simulationsläufen ohne Grafik (siehe „Messung“).

## Das Feedback und was davon heute noch stimmt

| Punkt aus dem Review | Befund heute | Kurz |
|---|---|---|
| KI ist zu einfach | **bestätigt** | Die KI fördert nur rund ein Fünftel dessen, was ihre Minen hergeben, und hat nach 60 Minuten im Schnitt 13–15 Kampfeinheiten. |
| Auf Normal keine Ressourcen abgebaut | **noch reproduzierbar** | 0.7.7 hat viel behoben, aber auf m_contrl fördert Rot ab Minute 10 nichts mehr und Blau bekommt nie eine Mine. Dahinter stecken drei Bugs und eine Sperre, die sich festfährt. |
| Schwer war auch zu einfach | **bestätigt** | Schwer multipliziert dieselbe schwache Wirtschaft (×1,5 Einnahmen, ×1,5 Forschung, frühere Angriffe). Das reicht nicht. |
| Kommt nicht ins Lategame | **bestätigt** | Nach 60 Minuten hat eine KI im Schnitt 0,1 (Normal) bzw. 0,3 (Schwer) Einheiten der Stufe 4–5. Sobald die Wirtschaft läuft, greift zusätzlich die endliche Armee der Skripte (`DO`). |
| Baumaterial unendlich, sobald Cap erreicht | **kein Rechenfehler, Originalregel** | Die Bank steht am Limit, weil wartende Transporter und volle Minen sofort nachfüllen. Ausgeben ist nur durch die Baurate begrenzt. Ein Tester meldete das schon am 2026-11-21, der Test `A_full_bank_still_pays_a_factory_its_rate…` hält die Regel fest. Es fühlt sich unendlich an, weil die KI keinen Druck macht. |
| Baumanimation für die Satellitenschüssel | **geklärt, abgesichert** | Gemeint war nicht die Schüssel, sondern der Behemoth: Als der größte Konstrukteur sie baute, zeigte er keine Animation. Er bekommt jetzt immer Fackelstrahlen (siehe Phase 5). |

## Messung

Ein kleines Mess-Programm, das noch nicht im Repo ist (siehe Phase 0), spielt Skirmishes ohne Grafik: 4 KIs auf m_green,
m_desert, m_moon, m_contrl und m_dales, Seed 5, je 60 Spielminuten auf Normal und Schwer. Alle 5 Minuten schreibt es pro
Rasse Bank, geförderte BMU, Minen, Transporter, Kampfeinheiten nach Stufe, Forschung und aufgegebene Squads mit. Ein
Lauf über 60 Minuten dauert etwa 10–20 s.

**Heute** (Durchschnitt der lebenden KIs; „Förderung“ zählt BMU, bei Schwer mit dem Bonus ×1,5):

| | Förderung/min | Minen | Transporter | Kampfeinheiten | davon St. 3+ | davon St. 4+ | KIs tot |
|---|---|---|---|---|---|---|---|
| Normal, 20 min | 70 | 3,0 | 3,5 | 8,1 | 0,2 | 0 | 0/20 |
| Normal, 60 min | 70 | 3,8 | 3,9 | 13,5 | 6,4 | 0,1 | 7/20 |
| Schwer, 20 min | 101 | 3,1 | 3,8 | 6,5 | 2,5 | 0 | 0/20 |
| Schwer, 60 min | 84 | 4,2 | 5,8 | 15,4 | 11,4 | 0,3 | 8/20 |

Eine Mine der Stufe 1 fördert 100 Erz/min. Bei ~4 Minen bleiben also rund 80 % liegen. Die Bank der KI steht fast immer
zwischen 0 und 150 BMU, und oft steht ihre Spar-Sperre (`Hold`) an.

**Gegenprobe** (nur im Mess-Programm): Die KI kauft sich drei Transporter je Mine (30 BMU pro Stück), und Transporter an
leeren Minen werden umgesetzt:

| | Förderung/min | Transporter | Kampfeinheiten | St. 3+ | St. 4+ |
|---|---|---|---|---|---|
| Normal, 60 min | 89 (+27 %) | 11,0 | 16,5 | 8,0 | 0,0 |
| Schwer, 60 min | 149 (+77 %) | 15,6 | 23,3 | 20,2 | 2,7 |

Der beste Fall (m_green, Schwer, Grün) hat nach 60 Minuten 48 Kampfeinheiten, neun davon auf Stufe 5, statt 10. Allein das
Transportproblem macht also viel aus. Die übrigen Bremsen unten kommen noch dazu.

## Ursachen

### A. Die Wirtschaft der KI (Bugs)

1. **Transporter bleiben an leeren Minen hängen.** `AiController.Transport` (`sim/Machines.Sim/Ai/AiController.cs:636`)
   weist nur Transporter mit `IdleOrder` zu. Läuft die Fundstelle einer Mine leer, behält der Transporter seinen
   `TransportOrder` für immer und gilt nie als untätig. m_contrl, Normal: Rots erste Mine läuft kurz nach Minute 10 leer. Beide
   Transporter stehen danach 50 Minuten daneben, während die zweite Mine voll ist (120 Erz bereit, 1880 in der
   Fundstelle). Auch der Spieler muss hier selbst umsetzen. Im Szenario steht dazu ein Kommentar der Originalentwickler:
   „artificially high because transporters don't move on to next mine“.
2. **Zu wenige Transporter.** Die Skripte verlangen 2–3 Transporter der Stufe 1, und einer fasst nur 40 Erz. Im
   Original fiel das weniger auf, weil eine KI-Fabrik mit leerer Bank umsonst weiterbaute (siehe „Umgesetzt:
   Original-KI“). Das Remake ließ diesen Cheat bisher weg.
3. **Kein Schmelzer, wenn die Bank voll ist.** Die KI baut nur, was das Szenario plant, dazu Minen. m_moon, Normal: Blau
   hat in Minute 40–50 zehn Minen, aber nur den Pod als Lager, steht bei 500/500 BMU, und die Einnahmen verfallen.
4. **Eröffnung ohne Mine.** Minen werden hinter die Pläne des Szenarios gestellt, solange die Bank mindestens halb voll ist
   (`AiController.cs:484`). Liegt das Startgeld über dem Limit (m_contrl: 800 Start-BMU, Limit 500), baut Blau zuerst vier
   Militärfabriken und ist pleite, bevor die erste Mine steht.
5. **Erkunder fahren in feindliche Basen.** `LocateNearest` nimmt die nächste unentdeckte Fundstelle im Umkreis von
   `RANGE_POD` um den **Erkunder**, nicht um den Pod (`AiController.cs:437`). So wandert er ab. Auf m_contrl sucht Blaus
   Erkunder Rots Fundstelle, und Rot baut eine Mine auf Blaus Fundstelle neben Blaus Pod. Die Mine wird zerstört, und
   Blau kann sein Vorkommen nie bebauen.
6. **Die Spar-Sperre fährt sich fest.** `state.Hold` (`AiController.cs:206`) hält alle Kampfeinheiten an, solange die Bank
   unter 10 BMU steht und irgendeine Mine „wartet“. Wartet diese Mine auf eine Fundstelle, die nie bebaubar wird
   (Feindbasis, besetzt), oder fördert nichts, weil Punkt 1 zuschlägt, bleibt die KI für den Rest des Spiels gesperrt.
7. **Forschung und Fabrikstufen ohne Ziel.** Die KI erforscht alles, was offen ist, in Baumreihenfolge. Verlorene
   Techniker ersetzt sie nicht gezielt, und ihre Fabriken hebt sie nur an, wenn das Szenario es plant. Was ein Squad will,
   aber nicht erforscht ist oder keine ihrer Fabriken bauen kann, wird übersprungen. m_moon, Normal, Blau in Minute
   40–50: volle Bank, aber nur 0–1 von 6 Fabriken arbeiten. In der Gegenprobe steht Grün in Minute 40 mit 2 Laboren bei 2
   erforschten Dingen und vier leeren Militärfabriken.

### B. Kein Lategame

8. **Die Armee ist endlich.** Die meisten Angriffs-Squads der Skripte haben `DO 1–3`. Danach baut die KI sie nicht mehr
   nach (`AiController.Attack.cs:56`). Heute bremst noch die Wirtschaft. Im besten Gegenprobe-Lauf sind nach 60 Minuten
   aber schon 16 von 22 Squads aufgebraucht. Mit einer reparierten Wirtschaft geht der KI also zur Spielmitte das Skript
   aus.
9. **Kleine Wellen.** `MINIMUM 3` je Squad, und jeder Squad greift für sich an. Der Spieler schlägt die Wellen einzeln.
10. **Höhere Stufen nur auf Schwer.** `Upgrade` (`AiController.cs:161`) baut nur auf Schwer die beste erforschte Stufe
    (`_upgrades`, Zeile 70). Auf Normal bleibt die KI auf den Stufen, die das Skript nennt, und das sind am Anfang 1–2.

### C. Schwierigkeitsgrade

11. Leicht, Normal und Schwer sind nur Faktoren auf dieselbe Logik: Einnahmen ⅔/1/1,5, Verzögerung 1,5/1/0,6, auf Schwer
    Forschung ×1,5 und Upgrades (`MatchOptions.cs:186–201`). Normal spielt das Originalskript, aber ohne die Gratis-Bauleistung
    der Original-Fabriken. Die Remake-KI auf Normal ist also schwächer als die Original-KI auf ihrem einzigen Grad.

### D. „Unendlich Baumaterial“ beim Spieler

12. `AddBmu` füllt bis zum Limit (`GameWorld.cs:364`). Was nicht passt, bleibt im Transporter, und der wartet am
    Schmelzer. Volle Minen halten bis zu 4000 Erz. Jede Ausgabe wird also sofort nachgefüllt, die Anzeige „500 / 500 BMU“
    bewegt sich nicht, und dahinter liegt ein unsichtbarer Puffer. Ausgeben kann man nur so schnell, wie gebaut wird:
    75–225 BMU/min je Fabrik und ~100 BMU/min je Bauer. Das ist die Regel des Originals (smartAddBMUs, MachLogFactory). Im
    Original musste der Spieler gegen die KI aber dauernd Verluste ersetzen.

### E. Satellitenschüssel

13. Gebäude im Bau stehen heute als pulsierendes grünes Hologramm da, wie im Original
    (`game/scripts/ActorView.cs:1104`, MachPhysConstruction). Die Arbeitsbewegung, also die drehende Schüssel, läuft erst,
    wenn das Funkfeuer fertig ist (`GameWorld.Economy.cs:51`). Der Ionenkanonen-Aufsatz des Pods springt ohne Übergang um
    (`game/scripts/Game.cs:1710`). Nachtrag 2026-12-10: Gemeint war der Behemoth beim Bauen, nicht die Schüssel
    (siehe Phase 5).

## Umgesetzt: Original-KI

Im Skirmish-Menü und in Online-Räumen gibt es unter der KI-Stufe die neue Zeile **Gegner: Remake-KI / Original-KI**
(`MatchOptions.OriginalAi`, Standard: Remake-KI). Die Stufe Leicht/Normal/Schwer gilt für beide.

**Was die Original-KI genau darf.** Laut Quellcode des Originals (`src/libdev/machlog/factory.cpp`,
`MachLogFactory::update`; NightDive-Studio/machines) bekam die KI keine Gratis-BMU auf die Bank. Ihr einziger Vorteil:
Gibt die Bank einer KI-Fabrik nichts mehr, baut die Fabrik trotzdem weiter, mit 1 BMU je Update. Ein Update kommt alle
2,5 s, das sind 24 BMU pro Minute und Fabrik, umsonst. Der Kommentar dort lautet „Cheat for the AI (since it is so
stupid)“. Bauer (`opconstr.cpp`) und Labore (`hwlab.cpp`) zahlen wie bei allen. Dass Labore auch mit leerer Bank
forschen, ist ein Fehler im Original und gilt für jeden. Das Remake gibt es der KI im Skirmish ohnehin.

**Im Remake.** Eine Fabrik einer Rasse, die ihr eigener Computer spielt (kein Ersatz für einen Spieler, der gegangen
ist), baut je Tick mindestens 0,4 BMU/s, höchstens so viel wie ihre Baurate. Spart die KI gerade für eine Mine, rührt die
Fabrik die Bank nicht an und baut nur mit diesen 0,4 BMU/s weiter, statt still zu stehen. Spieler bekommen nichts.
Aufnahmen und Spielstände ohne das Feld spielen mit der Remake-KI. Das Online-Protokoll steigt von 22 auf 23, das Relay
muss also vor dem nächsten Release neu ausgerollt werden. `MACHINES_ORIGINAL_AI=1` schaltet es für Testläufe ohne Menü
ein.

**Gemessen** (wie oben, 4 KIs, 5 Karten, 60 min; Werte der lebenden KIs):

| | Kampfeinheiten gebaut | davon leben | St. 3+ | St. 4+ | Förderung/min |
|---|---|---|---|---|---|
| Remake-KI, Normal | 38 | 13,5 | 6,4 | 0,1 | 70 |
| Original-KI, Normal | 60 | 19,9 | 9,3 | 0,1 | 72 |
| Remake-KI, Schwer | 41 | 15,4 | 11,4 | 0,3 | 84 |
| Original-KI, Schwer | 64 | 18,6 | 14,1 | 0,9 | 91 |

Die Original-KI baut gut 50 % mehr. Sie kommt auch aus dem Stillstand auf m_contrl heraus: Blau baut 156 statt 4
Kampfeinheiten, Rot fördert 2835 statt 766 BMU. Am Lategame ändert sie wenig (Stufe 4+ bleibt selten), und die Bugs aus
Abschnitt A stecken in beiden KIs. Phase 1 und 2 helfen also beiden.

## Umgesetzt: Phase 1

Schalter `MatchOptions.SkirmishEconomy` (Standard an). Er gilt zusammen mit `TunedAi`, also in neuen Skirmishes, und für
beide Gegner, Remake-KI und Original-KI. In der Kampagne, für den Ersatz eines Spielers, der gegangen ist, und in
Aufnahmen und Spielständen ohne das Feld bleibt alles wie vorher. Die Regeln stehen in
`sim/Machines.Sim/Ai/AiController.Economy.cs`, die Eingriffe in `AiController.cs` sind mit `_economy` markiert. Das
Online-Protokoll steigt von 23 auf 24, das Relay muss also neu ausgerollt werden.

| Punkt | Umsetzung |
|---|---|
| 1. Transporter an leeren Minen | Ein untätiger Transporter oder ein leerer, der zu einer Mine ohne Erz und Fundstelle fährt, geht zur Mine, der am meisten fehlt. Alle 15 s wechselt ein Transporter, den seine Mine entbehren kann, zur bedürftigsten Mine. |
| 2. Transporter nach Bedarf | Was jeder fördernden Mine fehlt = Förderrate − was ihre Transporter bringen (Ladung je Runde; Weg zum nächsten Lager ×1,3, 2 s Halt an jedem Ende). Fehlt mehr, als freie und bestellte Transporter bringen, wird einer gebaut, und zwar die Stufe mit dem meisten Erz je BMU. Höchstens 4 je Mine plus 2, insgesamt 30. Eine volle Bank hält das nicht auf. |
| 3. Schmelzer | Neben einer Mine, die weiter als 250 m vom nächsten Lager liegt (100 m von ihr zum Pod hin), oder am Pod, wenn die Bank eine Minute über 90 % steht (bis zu 3 Schmelzer). Kann kein Bauer der Rasse einen Schmelzer bauen (m_moon: nur Planierraupen), wird der billigste erforscht und gebaut, der es kann. |
| 4. Eröffnung | Bis zwei Minen fördern oder im Bau sind, gehen Minen vor die Pläne des Szenarios, auch bei voller Bank. Bauer verlassen dafür andere Baustellen, außer der Fabrik für die ersten Transporter. Andere Gebäude lassen 100 BMU übrig, bis eine Mine fördert. |
| 5. Erkunder | Sie suchen im Umkreis `RANGE_POD` um den Pod und meiden Fundstellen, die näher an einem fremden Pod oder bis 150 m an einer fremden Raketenstellung liegen. Dort plant die KI auch keine Mine. |
| 6. Spar-Sperre | Sie zählt nur Minen, die fördern oder sich jetzt bauen lassen (`WhyCannotPlace` ohne Geldprüfung). Für die ersten zwei Minen hält sie zurück, was diese noch brauchen. Geht 90 s lang keine Mine voran, löst sie sich für eine Minute. |
| 7. Forschung | Jedes Labor mit Technikern hat höchstens 2 Aufträge. Reihenfolge: der nächste Schritt zu dem, was die Squads wollen, dann der Bauer für einen Schmelzer, dann Transporter und Techniker, dann der Rest des Baums. |

Tests: `SkirmishAiTests` prüft jede Regel mit und ohne Schalter und eine alte Aufnahme. Die Golden-Summen G1–G13 bleiben
gleich (G13 jetzt mit `SkirmishEconomy = false`), G14 ist G13 mit Schalter.

**Gemessen** wie oben, aber mit drei Seeds (5, 6, 7): 4 KIs, 5 Karten, 60 min, also 60 KIs je Stufe. Werte nach 60
Minuten für die lebenden KIs. „Anteil“ ist der Median dessen, was die fördernden Minen hergeben und tatsächlich ankommt,
gezählt nur, solange die Bank nicht voll ist.

| | Förderung/min | gebaut | leben | St. 3+ | St. 4+ | Anteil | erste Mine spätestens | KIs tot |
|---|---|---|---|---|---|---|---|---|
| Normal, vorher | 59 | 33 | 9,4 | 4,2 | 0,0 | 26 % | nie (3 KIs) | 17/60 |
| Normal, Remake-KI | 182 | 64 | 18,1 | 11,0 | 1,8 | 88 % | 4,7 min | 26/60 |
| Normal, Original-KI | 187 | 79 | 20,7 | 12,6 | 1,9 | 90 % | 4,7 min | 25/60 |
| Schwer, vorher | 88 | 43 | 14,9 | 11,7 | 0,6 | 29 % | nie (3 KIs) | 24/60 |
| Schwer, Remake-KI | 305 | 82 | 17,6 | 14,7 | 2,7 | 91 % | 4,7 min | 20/60 |
| Schwer, Original-KI | 288 | 82 | 22,5 | 18,3 | 2,8 | 92 % | 4,7 min | 26/60 |

Die KIs fördern also etwa dreimal so viel, bauen doppelt so viele Kampfeinheiten und kommen auf Stufe 4–5. Weil sie sich
gegenseitig härter angreifen, sterben auf Normal mehr von ihnen. m_contrl und m_moon laufen ohne die alten Ausfälle: Blau
auf m_contrl hat seine erste Mine nach 4,7 statt nach 10–40 Minuten oder nie. Die Rechenzeit der KI steigt um etwa
0,4 ms je Sekunde für 4 KIs.

Die Zielwerte aus Phase 0:

- **Keine KI ohne fördernde Mine nach 8 Minuten:** erreicht.
- **Anteil ≥ 60 %:** erreicht bei 53 von 58 KIs (Normal) und 57 von 59 (Schwer). Darunter bleiben KIs, die früh
  überrannt werden (m_green Blau, m_moon Blau mit Seed 6), und Grün auf m_dales. Grün steht dort mit wenigen Fabriken
  10–28 Minuten bei voller Bank und hat nichts, wofür es ausgeben könnte.
- **Nie länger als 2 Minuten leere Fabriken bei mehr als 75 % Bank:** nicht erreicht. Das passiert bei 5 (Normal) und 7
  (Schwer) von 60 KIs, im schlimmsten Fall 20 Minuten lang (m_moon Gelb). Vorher kam die Bank selten so weit (1 und 3
  von 60). Die Ursache liegt bei Phase 2: Die Squads der Skripte sind aufgebraucht (Punkt 8), oder die Fabriken sind
  verloren und werden nicht ersetzt (Punkt 11).

## Umgesetzt: Phase 2

Schalter `MatchOptions.SkirmishLateGame` (Standard an). Er gilt nur zusammen mit `SkirmishEconomy`, also in neuen
Skirmishes, für Remake-KI und Original-KI. In der Kampagne, für den Ersatz eines Spielers und in Aufnahmen und
Spielständen ohne das Feld bleibt alles wie vorher. Die Regeln stehen in `sim/Machines.Sim/Ai/AiController.LateGame.cs`,
die Eingriffe in den anderen Dateien sind mit `_lateGame` markiert. Das Online-Protokoll steigt von 24 auf 25, das Relay
muss also neu ausgerollt werden.

| Punkt | Umsetzung |
|---|---|
| 8. Nachschub | Ein Squad, dessen `DO` aufgebraucht ist, wird nach einer Pause wieder gebaut und zählt sein `DO` neu: Schwer nach 1,5, Normal nach 3, Leicht nach 5 Minuten. Squads ohne `DO` wurden schon vorher immer nachgebaut. |
| 9. Wellen | Ein Squad, der am Sammelpunkt bereit ist, wartet auf die anderen. Sie ziehen zusammen los, sobald alle bereiten Squads zusammen eine Welle stark sind (Normal 6 Kampfeinheiten, je 5 Minuten eine mehr, bis 18; Schwer 8, je 4 Minuten eine mehr, bis 24) oder der erste 2 Minuten gewartet hat. Leicht zieht wie bisher jeder Squad allein los. |
| 10. Bessere Einheiten | Die KI erforscht die nächste Stufe der Kampfeinheiten ihrer Squads (gleicher Typ, z. B. Ritter 3 → 4 → 5) nach Wirtschaft und Technikern. Sie baut für jeden Platz die beste erforschte Stufe, die eine ihrer Fabriken baut: Schwer die beste, Normal eine darunter, Leicht zwei darunter. Vorher tat das nur Schwer. Braucht die Forschung einen besseren Techniker (Stufe 4/5 einen Engineer, Ninja und Ionenkanone einen Brainbox), wird er erforscht und gebaut. |
| 11. Ausbau | Baut keine Fabrik der KI, was sie will (Kampfeinheit, Techniker, Bauer, bessere Stufe), zieht sie den Plan des Szenarios für eine passende Fabrik vor, sonst baut sie eine eigene am Pod, ohne die Bauplätze der Pläne zu belegen. Kann kein Bauer sie bauen, holt sie einen, der es kann. Steht die Bank eine Minute über 90 % und fördern zwei Minen, baut sie eine weitere Militärfabrik (bis 6 eigene), zieht ein Labor des Szenarios vor oder baut ein eigenes der Stufe 3 (bis 4 Labore) und besetzt freie Arbeitsplätze mit ihrem besten Techniker. |
| 12. Ionenkanone und Atomraketen | Auf Schwer setzten die KIs beide schon ein, aber selten und spät. Jetzt erforscht eine Rasse mit einem Squad, der `USE ION_ORBITAL_CANNON` hat, die Ionenkanone 20 Minuten bevor er losziehen darf, und eine mit `USE NUKE` baut dann ein Silo (Plan des Szenarios vorgezogen oder ein eigenes). Der Squad der Skripte darf auf Normal erst nach 60 Minuten feuern, auf Schwer nach 36. |

Zwei Fehler fielen beim Messen auf und sind mit behoben: Auf m_dales stellte die KI ihre erste eigene Fabrik auf den
Platz des Labors aus dem Szenario und hatte das ganze Spiel kein Labor. Auf m_desert wartete eine eigene Fabrik hinter
dreizehn Türmen und hielt 30 Minuten lang die zivile Fabrik auf, die den Engineer baut.

Tests: `SkirmishAiTests` prüft jede Regel mit und ohne Schalter und eine alte Aufnahme. Die Golden-Summen G1–G14 bleiben
gleich (G14 jetzt mit `SkirmishLateGame = false`), G15 ist G14 mit Schalter.

**Gemessen** auf m_green, m_desert, m_moon, m_contrl und m_dales, je 60 Minuten: Duell (2 KIs) mit den Seeds 5, 6 und 7,
also 30 KIs je Stufe, und 4 KIs mit den Seeds 5 und 6, also 40 KIs je Stufe. „alt“ ist Phase 1 ohne den Schalter. Werte
nach 60 Minuten für die lebenden KIs, „je 20 min“ ist, was alle KIs in den drei Abschnitten bauten (Tote zählen mit 0).

| | leben | St. 4+ | gebaut | je 20 min | Forschung | St. 4+ bis Minute 40 | Ion / Atom | KIs tot |
|---|---|---|---|---|---|---|---|---|
| Duell Normal, alt | 24,2 | 2,2 | 67 | 28 / 22 / 7 | 21,6 | 1/30 | 0 / 0 | 10/30 |
| Duell Normal, neu | 33,9 | 4,5 | 97 | 32 / 32 / 15 | 23,8 | 4/30 | 0 / 0 | 11/30 |
| Duell Schwer, alt | 27,5 | 4,7 | 83 | 32 / 28 / 10 | 28,6 | 12/30 | 4 / 3 | 11/30 |
| Duell Schwer, neu | 41,9 | 9,0 | 122 | 37 / 42 / 23 | 33,7 | 18/30 | 2 / 20 | 12/30 |
| 4 KIs Normal, alt | 15,9 | 1,3 | 63 | 27 / 21 / 8 | 21,3 | 4/40 | 0 / 0 | 16/40 |
| 4 KIs Normal, neu | 15,3 | 0,9 | 86 | 30 / 28 / 14 | 24,4 | 4/40 | 0 / 0 | 13/40 |
| 4 KIs Schwer, alt | 15,3 | 1,8 | 79 | 31 / 24 / 11 | 27,5 | 15/40 | 14 / 17 | 12/40 |
| 4 KIs Schwer, neu | 23,3 | 2,6 | 99 | 32 / 31 / 17 | 30,7 | 16/40 | 4 / 18 | 14/40 |

Die KIs bauen also ein Drittel bis die Hälfte mehr, bauen auch in der zweiten Spielhälfte weiter und forschen mehr. Im
Duell auf Schwer hat sie bei Minute 60 doppelt so viele Einheiten der Stufe 4–5, und es fallen 20 statt 3 Atomraketen.
Eine volle Bank über 2 Minuten ohne Ausgaben gibt es kaum noch (1 statt 8 von 30 KIs im Duell auf Schwer). Normal feuert
keine Ionenkanone und keine Atomrakete, weil der Squad der Skripte dafür erst nach 60 Minuten losziehen darf. Dass auf
Schwer unter 4 KIs weniger Ionenkanonen feuern (4 statt 14), liegt an den Partien: Eine geladene Kanone feuert nicht,
wenn nur noch Verbündete übrig sind (geprüft an m_green, Seed 6, Gelb).

Unter vier KIs, die sich gegenseitig angreifen, sagt „leben“ wenig: Die größeren Wellen reiben sich auf. Deshalb dazu ein
Lauf gegen einen Spieler, der jeden Angriff abwehrt (Blau allein, jede losziehende Einheit fällt sofort), Schwer, Seed 5:

| Karte | erste St. 4+ alt → neu | gebaut bis Minute 60 alt → neu | Forschung bei Minute 40 alt → neu |
|---|---|---|---|
| m_green | 34,4 → 31,2 min | 78 → 80 | 31 → 34 |
| m_desert | 41,4 → 37,4 min | 202 → 206 | 26 → 36 |
| m_moon | 34,1 → 30,0 min | 41 → 213 | 27 → 40 |
| m_dales | 37,4 → 40,4 min | 172 → 153 | 37 → 24 |
| m_contrl | nie → nie | 122 → 133 | 21 → 21 |

Abnahme: Stufe 4/5 kommt auf Schwer auf vier von fünf Karten zwischen Minute 30 und 41, und die KI baut bis Minute 60
weiter, statt zu stagnieren. Auf m_dales forscht Blau bis Minute 40 langsamer als vorher (24 statt 37), weil die Bank
nie voll wird und das Geld in Einheiten und Fabriken geht; bei Minute 60 hat es aufgeholt (48 zu 45). m_contrl bleibt
die Ausnahme: Blau hat dort zwei Minen mit zusammen etwa 175 BMU je Minute
und gibt alles für Grunts aus, ohne Phase 2 wie mit. Das ist eine Frage der Schwierigkeit (Phase 3), nicht des Lategames.
Grün und Gelb auf m_moon verlangen in ihren Skripten keine Einheit über Stufe 3 und planen keine Militärfabrik 3. Mit
Punkt 10 erforschen sie jetzt die nächste Stufe ihrer Grunts, mehr als Stufe 3 gibt es für Grunts aber nicht.

## Umgesetzt: Schwer führt Krieg

Anlass ist ein Testspiel vom 2026-12-10 (multidog, 1 gegen 1, Schwer, Original-KI, Ressourcen hoch): „Ich habe einfach ein
paar Laser-Reaper gebaut und habe den Gegner relativ easy besiegt.“ Die Aufnahme zeigt, warum: Die KI saß bis Minute 20
mit voller Bank auf einer einzigen Militärfabrik. Sie schickte ihre 37 Kampfeinheiten in Dreier- und Vierergruppen in acht
Türme und hatte noch sechs, als zwölf Reaper kamen. Ihre Basis verteidigte sie nicht, denn die Skripte kennen das nicht.

Schalter `MatchOptions.SkirmishWar` (an für neue Skirmishes, wirkt nur auf Schwer und nur mit `SkirmishLateGame`), Code in
`AiController.War.cs`. Leicht und Normal spielen wie bisher.

| Regel | Was die KI tut |
|---|---|
| Fabriken | Sobald zwei Minen fördern und ein Militärlabor steht, baut sie für jede Mine und noch eine dazu eine Militärfabrik (bis 6), vor den Türmen des Szenarios. Hat sie Geld, holt sie mehr Bauer. |
| Nie leere Fabriken | Ihre Squads wollen mit der Zeit mehr Einheiten (bis zum Vierfachen). Eine Militärfabrik ohne Auftrag baut ab 30 % Bank die beste Kampfeinheit, die sie kann. |
| Eine Armee | Die Squads der Skripte sind eine Armee. Frühestens nach 9 Minuten zieht eine Gruppe von mindestens fünf los, und nur, wenn sie anderthalbmal so stark ist wie alles, was ihr Ziel deckt. Türme zählen doppelt. Schwach gedeckte Minen, Schmelzer und Transporter kommen zuerst. |
| Zusammen bleiben | Die Ersten warten vor dem Feind auf die Letzten. Verliert die Gruppe klar, dreht sie um. |
| Verteidigung | Steht der Feind in der Basis, kämpfen alle dort zusammen, und Gruppen unterwegs kehren um, wenn es zu Hause nicht reicht. |

**Gemessen:** Duell neu gegen alt auf m_green, m_desert, m_moon, m_contrl, m_dales und multidog, Seeds 5 bis 7, beide
Seiten getauscht, 50 Minuten: Die neue gewinnt 27 von 36, die alte 7, zweimal lag die alte vorn. Die Niederlagen liegen fast alle auf den
schwächeren Startplätzen von m_desert, m_moon und m_dales. Gegen einen geskripteten Spieler mit der Bauordnung aus der
Aufnahme (8 Türme, erste Reaper nach 13 Minuten, Angriff mit zwölf) verliert die alte KI in Minute 22 bis 24, die neue
gewinnt in Minute 15. Baut derselbe Spieler seine drei Militärfabriken schon bis Minute 6, gewinnt er auch gegen die neue,
in Minute 19 bis 25 statt 16 bis 18.

Tests: `SkirmishAiTests` (Abschnitt „the hard computers' war“) und eine alte Aufnahme. G1 bis G15 bleiben gleich (G15 jetzt mit
`SkirmishWar = false`), G16 ist G15 mit Schalter. Das Online-Protokoll steigt auf 26.

## Umgesetzt: Die KI erneuert sich

Anlass ist eine Meldung vom Dezember 2026: Die Wirtschaft der KI wächst nach dem Anfang kaum weiter, und alte Maschinen
behält sie für immer. Schalter `MatchOptions.SkirmishRenewal` (an für neue Skirmishes, wirkt nur mit `SkirmishLateGame`),
Code in `AiController.Renewal.cs`.

| Regel | Was die KI tut |
|---|---|
| Schmelzer | Bleibt die Bank voll, baut sie für jede fördernde Mine einen Schmelzer, drei bis fünf statt höchstens drei. |
| Zweite Mine | Nach 8 Minuten, wenn sie keine freie Mine mehr planen kann, stellt sie an ein reiches Vorkommen eine zweite Mine neben die erste: die beste Stufe, die ihre halbe Bank bezahlt. Nicht bei voller Bank und nicht mit dem Feind in der Basis. |
| Alte Kämpfer | Höchstens alle 30 Sekunden recycelt sie zu Hause einen Kämpfer, der weit hinter dem liegt, was sie jetzt baut (Schwer zwei Stufen, Normal eine), wenn Geld und eine freie Fabrik für den besseren da sind. Leicht behält alle. |

**Verworfen:** die alte Mine abreißen und an ihrer Stelle eine bessere bauen. In 30 schweren Duellen gewann das 13 und verlor
17; die neue Mine förderte erst Minuten später, und fast die Hälfte wurde nie fertig.

**Gemessen:** Duell neu gegen alt auf m_contrl, m_dales, m_desert, m_green und m_moon, Seeds 11 bis 16, beide Seiten
getauscht, 50 Minuten:

| | Neue vorn | Alte vorn | Erz je Minute alt → neu | Gebaute Einheiten alt → neu |
|---|---|---|---|---|
| Schwer | 31 | 29 | 295 → 323 | 45,5 → 47,0 |
| Normal | 34 | 25 (1 gleich) | 264 → 295 | 63,0 → 67,7 |

Der Gewinn ist klein: rund ein Zehntel mehr Erz. Der Vorsprung bei den Siegen (65 zu 54) kann Zufall sein. Zu viert (45
Minuten, Seeds 11 und 12, alle neu gegen alle alt) fördert Schwer 283 → 306, baut aber weniger (82 → 72); Normal bleibt
gleich (201 → 203).

Tests: `SkirmishAiTests` (Abschnitt „the computers renew what they have“) und eine alte Aufnahme in `LogisticsTests`. G1 bis
G16 bleiben gleich (G13 bis G16 mit `SkirmishRenewal = false`), G17 spielt mit Schalter. Das Online-Protokoll bleibt 32,
das noch nicht veröffentlicht ist.

## Plan

Für jede Änderung an der Sim gilt, was sich bei 0.7.7 bewährt hat: Sie kommt hinter einen neuen Schalter in
`MatchOptions` (Phase 1: `SkirmishEconomy`), an für neue Skirmishes, aus für Kampagne, alte Aufnahmen und Spielstände.
`Replay.Load` bekommt die Nachbesserung, die Golden-Summen G1–G12 bleiben gleich, G13 und ein neuer Fall werden neu
aufgenommen. Das Online-Protokoll steigt um eins, und das Relay muss neu ausgerollt werden.

### Phase 0 – Messbank (½ Tag)

- `tools/skirmish-bench`: das Mess-Programm von oben, sauber, über alle 32 Skirmish-Karten (Szenario → Planet richtig
  auflösen), mit mehreren Seeds und parallel. Ausgabe als Tabelle und CSV pro Rasse und 5 Minuten.
- Zusätzlich ein Lauf „KI gegen Referenzspieler“: ein einfacher, geskripteter Spieler (2 Minen, 6 Transporter,
  1 Schmelzer, 2 Fabriken, Grunts in Gruppen von 6). Damit wird „zu einfach“ messbar: Wann fällt welche Seite?
- Zielwerte in Tests (`SkirmishAiTests`, schnell; die vollen Läufe nur per Umgebungsvariable wie `MACHINES_MISSION_RUNS`):
  - Keine KI ohne fördernde Mine nach 8 Minuten, auf keiner Karte, Normal und Schwer.
  - Förderung ≥ 60 % dessen, was die arbeitenden Minen hergeben.
  - Nie länger als 2 Minuten leere Fabriken bei mehr als 75 % Bank.

### Phase 1 – Wirtschaft reparieren (1–2 Tage)

1. Transporter an Minen ohne Erz und ohne Fundstelle (`!WorthVisiting`) oder an verlorenen Minen sofort auf die Mine
   umsetzen, die sie am meisten braucht (Punkt 1).
2. Transporter nach Bedarf statt nach Skript: Je arbeitender Mine so viele, wie Fahrzeit × Förderrate / Ladung ergibt
   (mindestens 2, gedeckelt). Die beste erforschte Transporterstufe bauen. Zuweisen nach Bedarf statt reihum (Punkt 2).
3. Schmelzer bauen, wenn die Bank ~1 Minute über 90 % steht oder eine Mine weiter als ~250 m vom nächsten Lager liegt.
   Der Platz wird nahe der Mine gesucht, mit `WhyCannotPlace` (Punkt 3).
4. Eröffnung: bis zwei Minen fördern, gehen Minen vor die Pläne des Szenarios, egal wie voll die Bank ist (Punkt 4).
5. Erkunder messen von der eigenen Basis aus (Pod) und meiden Fundstellen nahe feindlicher Gebäude oder Türme. Minen nur
   auf Fundstellen planen, die näher an der eigenen Basis liegen als an einer fremden (Punkt 5).
6. Die Spar-Sperre bekommt einen Ausweg: Sie zählt nur Minen, die sich wirklich bauen lassen, löst sich nach spätestens
   ~90 s, und eine Mine ohne Fundstelle zählt nicht als „arbeitend“ (Punkt 6).
7. Forschung nach Bedarf: zuerst, was die Squads und die Wirtschaft verlangen (Transporter, Minen-/Schmelzer-Stufen, die
   nächste Stufe der Kampfeinheiten), danach der Rest. Verlorene Techniker ersetzen (Punkt 7).

Abnahme: die Zielwerte aus Phase 0. m_contrl und m_moon müssen ohne Ausreißer durchlaufen.

### Phase 2 – Lategame (2–3 Tage)

8. Nachschub ohne Ende: Ist ein Squad mit `DO` aufgebraucht, wird er nach einer Pause wieder aktiv (Schwer kürzer,
   Leicht länger). Seine Plätze werden mit der besten erforschten Stufe besetzt. Das Skript bleibt der Bauplan, es geht
   nur nicht mehr aus (Punkt 8).
9. Größere Wellen: Squads, die innerhalb eines Zeitfensters bereit sind, sammeln sich am selben Sammelpunkt und greifen
   gemeinsam an. Die Mindestgröße wächst mit der Spielzeit (Punkt 9).
10. Upgrades auf allen Stufen: Normal zieht mit etwas Abstand nach (z. B. höchstens eine Stufe unter dem Erforschten),
    Schwer baut sofort das Beste (Punkt 10).
11. Ausbau: Wenn das Geld liegen bleibt, baut die KI eine weitere Fabrik oder hebt eine an (Stufe 3/5), statt nur die
    Pläne des Szenarios abzuarbeiten.
12. Prüfen, dass die KI Ionenkanone und Atomraketen wirklich erforscht und einsetzt (die Squads mit `USE ION_ORBITAL_CANNON
    USE NUKE` stehen in den Skripten). Ist das nicht so, die Forschung danach ausrichten.

Abnahme: Auf Schwer gibt es ab Minute 40 Stufe-4/5-Einheiten. Die Armee wächst bis Minute 60 weiter, statt zu
stagnieren.

### Phase 3 – Schwierigkeitsgrade neu einstellen (1 Tag, mit Spieltests)

- Leicht: Phase 1 ganz, Phase 2 gebremst (lange Pausen, keine Wellenbündelung, Upgrades spät).
- Normal: Phase 1 und 2 ohne Bonus. Normal soll einen geübten Spieler fordern, der nebenbei baut.
- Schwer: dazu Einnahmen ×1,25–1,5, kürzere Pausen, frühere und größere Wellen.
- Die Original-KI (umgesetzt) bleibt als zweiter Gegner bestehen. Nach Phase 1 und 2 neu messen, wie weit beide
  auseinanderliegen.
- Danach eine Testrunde mit dem Tester (gleiche Karten, Normal und Schwer, beide Gegner) und die Werte anpassen.

### Phase 4 – Spieler-Wirtschaft (½ Tag)

- Anzeige: Der Tooltip der BMU-Anzeige (`game/scripts/ClassicPanel.cs:234`, `:956`) zeigt Einnahmen und Ausgaben je
  Minute und „wartet am Schmelzer: N“. Dann ist sichtbar, warum die Bank voll bleibt und dass mehr Fabriken schneller
  ausgeben.
- Erst nach Phase 1–3 neu bewerten. Fühlt es sich gegen eine KI, die Verluste erzwingt, immer noch unendlich an, kommt
  eine Option im Skirmish-Menü in Frage (Original / knapper, z. B. Puffer am Schmelzer begrenzen). Das ist eine
  Designfrage, siehe unten.

### Phase 5 – Satellitenschüssel: der Behemoth baut ohne Animation

Geklärt (Nutzer, 2026-12-10): Gefehlt hat nicht die Animation der Schüssel, sondern die des größten Konstrukteurs, des
Behemoth, während er sie baute.

- So zeigt das Spiel einen Konstrukteur bei der Arbeit (`ActorView.Construct`): Die Arme spielen den Bauzyklus
  `construct` aus dem Export (`cycleAnims` des Originals), und aus den Modellteilen `l_jet` und `r_jet` kommen
  Fackelstrahl, Funken und Licht. Fehlt beides im Modell, sieht man nur das Hologramm und hört das Summen.
- Die exportierten Modelle liegen nicht im Repo, daher ist hier nicht prüfbar, was dem Behemoth fehlt.
- **Umgesetzt:** Hat ein Konstrukteur kein `l_jet`/`r_jet`, nimmt das Spiel andere Teile mit „jet“ im Namen. Gibt es
  keine, brennen zwei Fackeln von seinen Flanken zum Gebäude hin. Einmal pro Modell steht im Log
  `constructor <Modell>: no l_jet or r_jet …`, mit Angabe, ob es einen Bauzyklus hat, und mit allen Teilnamen.
- **Offen:** Fehlt auch der Bauzyklus, bewegen sich die Arme nicht. Mit der Log-Zeile (oder dem Modellbetrachter: Die
  Zeile „Building“ erscheint nur, wenn es den Zyklus gibt) lässt sich entscheiden, ob der Exporter Teile verliert
  (`tools/classic-export/exportapp.cpp`, `writeRig`) oder ob das Original-Modell keinen Zyklus hat.

## Reihenfolge und Aufwand

Phase 0 → 1 → 2 → 3 ergibt ein Release für Skirmish (grob 5–7 Arbeitstage). Phase 4 (Anzeige) und 5 passen in dasselbe
Release. Die Optionsfrage aus Phase 4 erst danach.

## Offene Fragen

1. ~~Satellitenschüssel~~: geklärt. Es ging um den Behemoth, der beim Bau keine Animation zeigte (Phase 5).
2. **Bank-Limit:** Bleibt die Originalregel (nur bessere Anzeige), oder soll es eine Remake-Option für eine knappere
   Wirtschaft geben?
3. ~~Cheats~~: entschieden. Es gibt die Wahl Remake-KI / Original-KI, und im Menü heißt sie „Original-KI“.
4. **Welche Partien** hat der Tester gespielt (Karte, 1 gegen 1 oder 1 gegen 3, Startgeld)? Die Messbank sollte genau die
   nachspielen.
