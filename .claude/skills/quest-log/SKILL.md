---
name: quest-log
description: Grundsätze für Ziele, Questlog (Tab/J), Zielmarken und Hinweise in der Story von Machines (Akt 1, Akt 2, Bunker, Grabkammer, neue Level). Lesen, bevor ein Ziel, ein Questlog-Eintrag, eine Marke auf HUD oder Karte, eine Ziel-Einblendung oder ein Hinweis von L-7/Ike/Bob gebaut oder geändert wird.
---

# Questlog und Ziele in der Story

Festgelegt vom Nutzer am 2026-12-19 nach dem Spieltest von Akt 1: das Questlog zeigte ab dem Morgen alle Ziele mit allen
Unterpunkten („das spoilert viel zu viel"). Der Spieler soll selbst neugierig werden.

## Die Regeln

1. **Hauptaufgabe: immer nur der nächste Schritt.** Oben am Bildschirm, als Marke und im Log steht nur, was jetzt dran
   ist („Zum Heckfeld des Wracks"), frühere Schritte als erledigt. Der übernächste Schritt erscheint erst, wenn der
   vorige geschafft ist. Nur die Hauptaufgabe bekommt eine Zielmarke (HUD, Karte).
2. **Nebenaufgaben sind keine Befehle.** Friedhof, Funkmast, Werkstatt, Grabkammer, Bunker, Drohne usw. stehen weder im
   Ziel noch als Marke. Sie erscheinen im Log erst, wenn L-7 in ihre Nähe gekommen ist oder etwas davon besitzt.
3. **Unterpunkte einzeln aufdecken.** Auch bei einer bekannten Nebenaufgabe steht ein Schritt erst da, wenn sein Ding
   entdeckt oder erledigt ist. Beispiel: „4 alte Grunts reparieren" (Werkstatt) erst, wenn der erste Kern gefunden, das
   Fragment gelesen oder die Werkstatt gesehen ist; „wecken" erst, wenn einer repariert ist.
4. **Nichts verraten, auch nicht als Platzhalter.** Kein „? ? ?", keine Zählung „2/5 Schritte", die zeigt, wie viel noch
   unbekannt ist. Zählungen gibt es nur bei einem bekannten Schritt (Kerne 1/4).
5. **Erledigtes klappt zu.** Ein ganz erledigtes Ziel zeigt nur noch seinen Titel.
6. **Leise Hinweise statt Aufträge.** Ziel-Einblendungen sind klein (`Announce(..., small: true)`). Dass sich Vorbereitung
   lohnt, sagen L-7, Ike oder Bob im Gespräch („Drei gegen das ganze Heck? Wir brauchen mehr Hände."), nicht eine
   Liste. Neue Sprachzeilen nur nach Rückfrage (Stimmen nimmt der Nutzer selbst auf).
7. **Log getrennt in „Hauptaufgabe" und „Nebenaufgaben".**

## Wie es gebaut ist

- `sim/Machines.Sim/Story/StoryLog.cs`: das Log je Kapitel. Ein Ziel hat `Known` (sonst nicht gezeigt) und `Side`; ein
  Schritt ist `Open`, `Done` oder `Unknown` (nicht gezeigt). Immer aus dem ableiten, was ein Spielstand wieder hat.
- „Entdeckt" sind stille Marken `seen:<name>` in `StoryRun.Salvage` (`Act1.Seen.cs`: Orte, Radius, ein Beat jede
  Sekunde). Still heißt: ohne Cue, also kein Fund in `StoryProgress.Salvaged`; sie wandern mit in Bunker/Grabkammer und
  sind in den Spielständen. Neue Orte dort eintragen; ein neues Kapitel bekommt seine eigene Liste nach dem Muster.
- Das Ziel oben und die Marken: `Act1.GoalsObjective` (nur Hauptaufgabe), `StoryMarks.SetGoals`.
- Die Anzeige: `game/scripts/StoryHud.Log.cs` (filtert Unbekanntes, Überschriften, Zuklappen).
- Tests: `tests/Machines.Tests/Story/StoryLogTests.cs`; Texte neu in `game/lang/de.po`.

## Hauptstrang Akt 1 (Stand 2026-12-19)

Nacht (Bob, aus dem Pod, 6 Zellen, Strom, Hangar, ausrüsten, Morgen) → zum Heckfeld (oberes Ende des Abstiegs,
Kontrollpunkt 4) → Dozer-Bauplan herunterladen → Kraterrand. Alles andere ist Neben- oder Vorbereitungsaufgabe.
