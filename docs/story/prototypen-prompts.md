# Die Prototypen neu machen: Referenzen und Prompts

Die vier Prototypen aus Akt 1 (docs/STORY.md, „Die Prototypen“) sind in Blender aus Grundkörpern gebaut. Hier stehen die
Referenzbilder und Prompts, um sie mit Tripo (Bild zu 3D) oder Gemini (Bild zu Bild) zu erneuern.

## Die Referenzbilder

Sie liegen in `classic/referenzen/prototypen/`, wie alles Erzeugte außerhalb von git:

| Datei | Wofür |
|---|---|
| `<name>_4-ansichten.png` | Ein Bild mit allen vier Ansichten in einer Reihe: vorne, hinten, rechts, links. Flach (orthografisch), alle im selben Maßstab, auf Weiß. Für Tripo. |
| `<name>_front.png`, `_back.png`, `_right.png`, `_left.png` | Dieselben Ansichten einzeln, für Tripos Multiview-Eingabe mit vier Feldern. |
| `alle-prototypen_gemini.png` | Alle vier Prototypen in einem quadratischen Bild (2048 px), je eine Reihe mit ihren vier Ansichten. Für Gemini. |

Die Namen: `alter-grunt`, `vieraeugiger-ketten`, `vieraeugiger-raeder`, `laeufer`. „Rechts“ ist die rechte Seite der
Maschine (auf der Vorderansicht links im Bild).

Neu machen:

```
blender -b --factory-startup -P tools/blender/recipes/grunt_proto.py -- classic two quad wheels --sheet <ordner>
blender -b --factory-startup -P tools/blender/recipes/walker_proto.py -- classic --sheet <ordner>
python tools/blender/reference_sheets.py <ordner> classic/referenzen/prototypen
```

Die Rezepte schreiben dabei ihre Modelle neu (dasselbe wie vorher).

## Tripo (je Prototyp ein Modell)

Bild: `<name>_4-ansichten.png`, oder die vier Einzelbilder in die Felder Front, Back, Left, Right. Die Prompts sind
englisch, weil Tripo damit am besten arbeitet. Was alle gemeinsam haben, steht am Ende jedes Prompts.

**Alter Grunt** (`alter-grunt`), das Chassis, das Ike und Bob tragen können:

> A small, sturdy 1990s sci-fi combat robot on two tracks, about 3 m long, red. A boxy red lower body that narrows
> upward, a sloped front plate with a round raised emblem and a small square decal. Above it a head that widens upward
> like an upturned trapezoid, with three thin red fins with black stripes sticking up from its top, and in its face an
> eye box with two large round glowing white lamps. On its right side a short gun bracket with a round flange. Wide
> tracks of heavy grey cast plates with a raised block and a groove on each, running round a red frame with five road
> wheels and two end wheels. A ventilation grille on the back. Old military hardware, worn red paint chipped to bare
> metal at the edges, dust and grime in the hollows, small rivets and panel lines. Same proportions and silhouette as the
> reference views, clean game-ready hard-surface model, separate tracks, no weapon in the bracket.

**Vieräugiger auf Ketten** (`vieraeugiger-ketten`), ein Relikt:

> A low, flat 1990s sci-fi scout robot on two wide tracks, red. A wide low hull, its front with a dark band holding a
> row of four round white lamps, a small grey cannon on a mount on its right side, two thin tall swept-back fins at its
> back and two short fins in front of them. Tracks of heavy grey cast plates
> round a red frame with road wheels. Old military hardware, worn red paint chipped to bare metal at the edges, dust and
> grime in the hollows, rivets and panel lines. Same proportions and silhouette as the reference views, clean game-ready
> hard-surface model.

**Vieräugiger auf Rädern** (`vieraeugiger-raeder`), ein Relikt:

> The same low red scout robot as a four-eyed tracked one, but standing high on four big bare off-road tyres with deep
> blocky treads and grey metal hubs with bolts, an axle bar between the tyres under the hull. A row of four round white
> lamps in a dark band on its front, a small green indicator light above them, a small grey cannon on its right side,
> two tall thin swept-back fins at its back and two short ones. Old military hardware, worn red paint chipped to bare
> metal at the edges, dust and grime, rivets and panel lines. Same proportions and silhouette as the reference views,
> clean game-ready hard-surface model.

**Läufer** (`laeufer`), stehend (das Relikt kniet, das stellt das Spiel selbst so):

> A tall, slim humanoid 1990s sci-fi combat robot, about 13 m tall, red. A broad upper chest shaped like an inverted
> trapezoid with a square chest plate and a round emblem, a ribbed dark grey waist joint, a narrow pelvis block. A very
> small square head with two round white lamps and two short antenna horns. Long thin square-section arms hanging down
> almost to the ground, big rounded shoulder pads, grey ball joints at shoulders, elbows, hips and knees, hands of three
> long grey claw fingers. Long thin legs with grey ball joints and flat feet. On its right shoulder a box launcher with
> six white missile heads in two rows. Old military hardware, worn red paint chipped to bare metal at the edges, dust and
> grime, rivets and panel lines. Same proportions and silhouette as the reference views, standing straight in a neutral
> pose, arms hanging, clean game-ready hard-surface model with separate limbs.

Danach brauchen die Modelle den Weg, den die Meshy-Modelle gingen: in Blender auf die Rigs setzen (`meshy_rig.py`,
Grunt 1 für den alten Grunt, Gorilla für den Läufer), die Relikte als ein starres Teil.

## Gemini (alle vier in einem Rutsch)

Bild: `alle-prototypen_gemini.png`, Seitenverhältnis 1:1, Größe 2K oder 4K. Prompt (englisch):

> This is a reference sheet of four old robot prototypes for a game, one per row, each seen from the front, the back,
> its right side and its left side (orthographic, at one scale, on white). Redraw the whole sheet as one high-detail
> concept art turnaround sheet in exactly the same layout: the same four rows and four columns, every robot in the same
> place, the same size, the same pose, the same proportions and silhouette, and every view of a robot consistent with its
> other views. Keep every part where it is: the tracks, wheels, fins, lamps, eye boxes, gun brackets, the missile box on
> the walker's right shoulder, the emblems and grilles. Make them look like real, heavy, old military machines of a
> 1990s sci-fi strategy game: worn crimson paint chipped to bare steel at the edges, dark gunmetal parts, panel lines,
> bolts and rivets, small vents and cables, dust and sand in the hollows and on the lower parts, the lamps glowing white.
> Flat even studio light, no shadows on the background, plain white background, no text, no labels, no frames.

Die Beschriftungen FRONT, BACK, RIGHT, LEFT im Bild helfen Gemini, die Ansichten auseinanderzuhalten; der Prompt sagt,
dass es sie weglassen soll. Wenn Gemini die Reihen vermischt, hilft es, das Bild in die vier Reihen zu schneiden und
jede einzeln mit demselben Prompt zu schicken (dann „this sheet shows one robot“). Das Ergebnis taugt danach selbst als
Referenzbild für Tripo: Reihe ausschneiden, in vier Ansichten teilen.
