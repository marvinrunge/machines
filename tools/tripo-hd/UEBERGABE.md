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
