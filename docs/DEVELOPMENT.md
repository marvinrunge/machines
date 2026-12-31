# Machines Remake: development

Everything about building, testing and running the remake from source. Players start with the [README](../README.md).

Design doc: [Machines Remake — Game Design Document](https://claude.ai/artifact/HaZzuN2abszMB1ytkbdQww)

## Status

- **M0 · Foundation: complete.** Every one of the 362 original data files has an importer and loads.
- **M1 · Vertical slice: complete and play-tested.** Red against Blue's original AI on `m_desert`: locate,
  mine, haul, bank, build, produce, research and fight with the original numbers, and drive any machine in
  first person.
- **M2 · Full roster and all maps: complete; v0.1.0 is the first test release.**
  - A skirmish menu with all 32 skirmish and multiplayer maps, under their original names, with planet
    previews and descriptions from your game copy. It offers the original settings: players, colour, fixed or
    random starts, starting BMUs, mineral resources, technology level, and annihilation, pod or timed victory.
    Timed games go to the original score.
  - Area weapons with the original radii: vortex, bee bomb, gorilla punch, ion cannon and nuclear missile.
    Pods arm their ion cannon once it is researched.
  - The Demon Warlord, whose Virus Accelerator the original drew but never finished: researched after the level 5 Commander
    with a Brainbox and built in the level 3 military factory, for what a Judas costs. His virus drains a machine over ten
    seconds and jumps to others near it, five at most; it turns nobody (`VirusRules`, `GameWorld.Virus.cs`). On Normal
    and Hard about every third commander of a computer is one. He is left out of the campaign and of recordings from
    before him (`MatchOptions.DemonWarlord`), and the panel's pictures of him are photographed as a match begins
    (`OwnPictures`). The virus looks like a short circuit, in its yellow: a crackling bolt, arcs over every infected
    machine that leap all over it at each second's drain while it flickers dark and smokes, and a yellow bolt of
    lightning where it jumps (`VirusArcs`, `SupportEffects.Virus.cs`, `Game.ShowVirus`). The original had no sound for it
    either: its own recordings in `game/assets/sounds/virus`, made game-ready as the story's sounds are (the processing of
    `tools/sfx/generate.py`), are defined beside the original's (`SoundTable.Own`): the bolt fired, the tick as it strikes
    and at each drain, the snap of a jump, and the buzz a few infected machines hum with.
    In Wired and in battles the virus is the spies' weapon (Spy 3, Spy 5, Phantom), one on a slot, in the shop and crates
    from wave 12 (`WiredWeapon.SpyOnly`); a hero takes half its drain and a boss a fifth. It is offered only where the
    match has the Demon Warlord (`WiredCatalogue.Offered`), so older runs draw as they did, and no battle bot takes it.
  - Support work: healing, the orb of treachery, repair, capture, deconstruction, recycling, garrisons and
    self-destruct.
  - The original terrain on every skirmish planet, loaded from your game copy by the classic exporter
    (without it, a heightfield with stand-in rock). Sun, sky and fog come from each planet's `.env` and
    follow its day.
- **Polish round before M3: playable, waiting for its play-test.**
  - Sound from your game copy: weapons, hits, explosions, blasts and engine loops by machine type, as the
    original chose them, and the voice reports of your own machines (selected, moving, built, destroyed ...).
  - Animation: machines move their parts as exported from the original engine. Spider legs play their
    walking, turning and resting cycles, wheels roll, track treads scroll, and upper bodies turn to their
    target.
  - Transport by APC: machines board by volume within the APC's capacity, ride along and deploy at a point;
    passengers die with their APC, and an APC near destruction lets them out. Buildings let in only machines
    small enough for their doors.
  - The AI builds as the original did beyond its script: a prioritised list with mines on every found site
    first and its destroyed REBUILD buildings again.
  - Race colours on buildings and machines: textures take their material's colour, and the original's
    `logos.dat` textures switch to the owner's race.
- **M3 · Multiplayer: playable over the network, waiting for its play-test.**
  - Deterministic lockstep: every client runs the same simulation from the same seed and exchanges only
    commands, one turn per tick with four ticks of input delay. The simulation uses its own trigonometry
    (`DetMath`) so every machine computes the same floats, and clients report world checksums the relay
    compares; on a mismatch every player sees the tick the games diverged at.
  - A relay (`server/Machines.Relay`) with rooms. **Host** under **Multiplayer…** runs it inside the game;
    it also runs on its own. Lobby: open a room on the map and settings of the skirmish menu, join, pick a
    colour, get ready; the host starts, and free slots can play the AI.
  - Replays: every match, single player too, is recorded as its commands to `replays/`; **Watch a replay…**
    plays one back to the identical checksum.
  - Dropping out: a player who leaves or loses the connection hands their race to the original AI from the
    tick of their first missing turn. Reconnecting under the same name and pressing **Join** on the running
    match rebuilds it from the relay's log, catches up in fast-forward and takes the race back from the AI.
    Replays record who left and came back.
  - Performance gate: four players with 200 armed machines each fighting on m_green run at 3.0 ms per tick
    on average (p99 15 ms; the budget is 50 ms), measured with `tools/sim-bench`. Path searches share work
    for group orders, know which areas are cut off, and enemies are found through a spatial grid; a machine
    on an attack-move whose target falls takes on the next enemy at once instead of planning its way on.
    It was 1.5 ms before the original's evasion and its attackers moving closer to targets behind cover
    came in.
- **Remake graphics (phase A):** AgX tone mapping, glow, ambient occlusion, soft shadows that follow the
  camera, 16× anisotropic texture filtering and slightly glossy machines; **Remake graphics** in the menu
  switches back to the classic look. The control panel follows the original's layout with its icons.
- **Remake graphics (phase B):** glowing bolts that fly at the weapon's speed with muzzle flashes and sparks;
  explosions of fire, smoke and debris with a flash of light; scorch marks that fade after a minute; dust
  behind moving machines; area weapons glow; selection rings lie on the ground.
- **Remake graphics (phase C):** the moon lights the night as in the original (it was pitch black), with
  stars and moon discs in the sky; buildings light their surroundings and machines switch on headlights
  after dark; water ripples, glints and mirrors its surroundings, waterfalls flow.
- **Remake graphics (phase D, HD textures):** the import ends by enlarging every original texture four
  times with Real-ESRGAN on your GPU (fetched by `tools/texture-upscale/fetch.sh`; Lanczos without it) and
  deriving normal and roughness maps from them, so panel lines, rivets, cracks and grain catch the light.
  They stay in `classic/hd` on your machine. Already imported? **Import again** makes them.
- **Weapons at work and closed buildings:** guns recoil with every round by the original's distances and
  times, and the autocannon turns its barrels on by one per round. Buildings no longer show their interiors
  from outside: as in the original, an interior appears only to first person looking out from inside it.
  The import format is now 6: **Import again** after updating.
- **Remake graphics (phase E, light and air):** the ground casts shadows, so cliffs shade the slopes below
  them; while the sun stands high the ambient light is darker and the sun stronger, so shade stands apart
  from sunlight (at dawn and dusk the ambient returns to the original's); light bounces between nearby
  surfaces (SSIL); a thin volumetric haze in the planet's fog colour gives light shafts and lamp haloes
  (airless planets have none); plasma and pulse rounds light the ground as they fly.
- **Towers and battle damage:** turrets, sentries and launchers turn their heads to their targets at the
  original's MAX_ROTATION, and machines fighting on their own turn their upper bodies to what they shoot.
  As in the original, damaged machines smoke black from 65 % damage and burn from 90 %, buildings smoke from
  40 % and burn from 50 %; missiles trail vapour and burst in fireballs, and bolters, autocannons,
  flamethrowers and electric chargers puff out smoke as they fire. Import again for the towers.
- **Support effects from the original's own meshes:** healers reach their patients with a beam of two
  helices turning against each other, and the patient glows with green crosses; the electric charger
  strikes with spinning lightning while halos run up and down its victim; the orb of treachery opens as a
  ring in the shooter's colour; machines a flamethrower hits burn for 15 seconds; transporters flash with
  rings of light as they load and unload ore. Import again for them.
- **Area weapons as the original drew them:** the ion cannon's beam widens from the sky for six seconds, draws
  in to a thread and leaves a ring of burning cracks; the nuke flashes, its shock wave runs out 220 m and its
  mushroom cloud rises over 16 seconds while cracks tear outwards; the vortex grows into a swirling sphere and
  collapses black. Import again for them.
- **The earth shakes** as in the original (W4dCameraShake): the nuke and the Gorilla's punch shake the view
  hardest, buildings blowing up by their size, weakening with distance in the strategy view.
- **Ground detail (remake look):** the terrain keeps the original's pictures and colours, and textures from
  [Poly Haven](https://polyhaven.com) (CC0) add the grain, pebbles, cracks, relief and roughness of sand,
  soil, grass, rock, mud, snow or metal plates close up; steep faces turn to rock. Each tile's layer is read
  from its original texture's name or colour. Fetch them once with `tools/terrain-textures/fetch.sh`
  (Powered by Poly Haven); without them the ground stays as before. Tufts of grass sway on grass and soil,
  pebbles and stones lie on rock, sand, gravel, mud and snow, each in the colours of the tile beneath; never
  on steep slopes, water, roads or metal, and buildings clear the ground they stand on. Tracks and wheels leave
  marks behind them that fade after half a minute.
- **Painted ground (remake look):** on the natural planets (desert, green, hills, forts, moons, Gracko, ice)
  the ground no longer shows the original's tiles with their hard edges and dark rectangles. A material map over
  the whole planet is read from the old pictures (sand, sandstone, beach, gravel, grass, mossy rock, regolith, red
  soil, dark rock, snow, ice) and painted with Poly Haven materials blended by their height maps, tinted to the
  original's colours; cliffs take their family's rock seen from the side. Each material comes in three looks laid
  in patches by chance and by the ground around: packed sand at the foot of the rock, wet sand and mud by the
  water, drier grass on the slopes, scorched ground by the lava. Water, lava and everything built keep
  their pictures. The same `fetch.sh` downloads them.
- **Photographed skies (remake look):** where the original's sky is a day sky (desert, green, hills, the
  day-and-night forts, the industrial worlds under a blue sky), photographed skies from Poly Haven (CC0) take its
  place, one for each height of the sun from night to noon, blended as it moves and tinted to the original sky's
  colours at that hour. The photographed sun is taken out; a glow lies round the planet's own. The clouds drift,
  stars come out at night, and the sky lends the scene reflections and some of its ambient light. Alien skies
  (moons, Gracko, the dark forts, ice) keep their painted pictures. The same `fetch.sh` downloads them (about
  55 MB). The air's haze now thins with the planet's view distance, so planets that fade to black far off no
  longer look like night by day.
- **An alien sky (remake look):** a planet named in `AlienSky.Planets` (the story's crash planet, `wrackoede`) has
  more in its photographed sky, all of it drawn by `PhotoSky`'s sky shader from what `AlienSky` (Godot-free, tested in
  `AlienSkyTests`) says stands where: thin air (the open sky between the clouds goes dark towards the zenith by
  `ZenithTint`, the brightest stars show by day, and the dust's veil lies thick along the horizon and thin overhead,
  `Haze`, in place of the fog's even 60 %: `FogSkyAffect` is 0 there unless a storm blows), a gas giant with a ring
  that stands still (`Giant`, `GiantAxis`, `Ring`: banded round its axis, lit by the sun's true direction so that it
  shows a phase, the ring before and behind it, the giant's shadow on the ring and the ring's on the giant), up to
  three moons on leaning circles of their own (`Moons`, `MoonAt`; the planet's own moon keeps its light but loses its
  picture), a small second sun beside the sun (`CompanionAt`: a disc and a glow, no light), and wreckage in orbit
  (`Debris`: glints tumbling along a great circle that comes down where the ship did, and `MeteorAt`: a piece burning
  up for a second or two in some stretches of `MeteorEvery` seconds, the same at the same time always). The moons, the
  wreckage and the giant's turning follow the world's clock (`PlanetLook.Create`'s `worldTime`), not the sky's hour,
  which the story may hold still. Behind clouds (grey in the picture, where the open sky has a colour) none of it
  shows by day. Pictures: `MACHINES_STORY=akt1,3` with `MACHINES_SCREENSHOT_STORY=700,2400,322` and
  `MACHINES_SCREENSHOT_LOOK=18` looks at the giant from near the pod; `MACHINES_CLOCK` counts from the hour the act
  holds (the morning: 852 is noon, 2052 the night); `MACHINES_SCREENSHOT_FRAMES=<n>,<seconds>` keeps n pictures that
  far apart, to see a moon move or a piece burn up. The giant's shader code is shared (`PhotoSky.GiantCode`): a space
  part of a cutscene shows the same giant in the space stage's sky with `giant=<yaw>,<pitch>,<degrees>` among its
  options (`SpaceStage.ShowGiant`, lit by the part's sun), as the prologue's `abwurf.cut` does.
- **Weather (remake look, only for the eye):** sand blowing off the desert's ridges and cliff edges, and sandstorms; snowfall,
  snow drifts and blizzards on the ice; rain showers on the green planets, hills and forts that darken and wet
  the ground, and mist in the hollows when the sun is low; ash and embers over Gracko and the red moons; shooting
  stars over the airless moons. Light weather comes and goes, a storm every ten to fifteen minutes, all drawn from
  the match's seed so every player and replay sees the same. Storms close in the fog and dim the sun; the grass
  leans with the wind; wind and rain sound (made from noise, not recorded). The dust machines kick up takes the
  planet's colour. Storms roll billows of sand, snow or ash over the ground. The particles' pictures are from
  Kenney's [Particle Pack](https://kenney.nl/assets/particle-pack) (CC0), in `game/assets/particles`.
- **Graphics, part by part:** **Customize** next to the look in the options opens the Graphics page, where each
  part of the look is chosen on its own: the ground (original; sharpened, the original's tiles with their
  pictures upscaled and given relief and roughness; or painted), the machines and buildings (original,
  overhauled or HD), the lighting and sky, the effects, the weather, and the trees and rocks. The looks set
  every part at once: Classic all original, Overhauled the sharpened ground under the overhauled models, HD the
  painted ground under the remade ones, both with the rest of the remake. Any other mix is Custom, which comes
  back as it was left. Grass and stones grow on the painted ground alone, as they need its finer shape.
- **Depth of field and film look:** two options of the remake's own. Depth of field (off, subtle or strong)
  blurs what lies nearer or further than the ground the strategy camera looks at, and the distance in first
  person; the film look darkens the corners, adds a fine grain and grades the colours.
- **Trailer:** `tools/cinematic/render.sh <out.mp4> [preview]` records a 30-second film of the remake
  (`game/scripts/Cinematic.cs` on `data/maps/trailer.scn`): a camp building its turrets, a reaper horde storming
  it, a long-range missile followed to its strike and the battle, cut on the beats of the original's intro
  music, in 2560×1440 with motion blur. The game's sound is heard from the camera. It needs the soundtrack
  folder set in the options and takes about an hour (a few minutes with `preview`, 1280×720).
- **Model viewer:** **Models** under Extras in the main menu shows every machine and building the game builds, one at a
  time, to look the models over: in the original, overhauled or HD look (for that page alone) and each race's
  colours, turned by dragging and zoomed with the mouse wheel, with Previous and Next stepping through them all.
  It plays what the game plays: driving forwards or backwards and turning on the spot over a grid that moves
  under the machine at its top speed, so legs, wheels and tracks can be seen keeping pace; the upper body or a
  tower's head turning; a constructor building, a building working and its doors; the weapons' recoil in
  bursts; and the one-off actions such as the Gorilla's punches. It says which model the look shows (the Blender
  remake, the Meshy remake, the upgraded original or the original) and its triangles.
- **Maps of the remake looks:** the continent map, the skirmish page's preview and the loading screen show
  the planet as the chosen look draws it, taken from straight above without the machines, buildings, weather or
  the sun's shadow the first time a scenario is played (under the loading screen). Each mix of ground, trees and
  rocks, and lighting has its own, kept in `classic/minimaps/<ground>-<scenery>-<lighting>` (such as
  `sharpened-remake-remake`); the original ground keeps the original's map. `MACHINES_MINIMAPS=1` takes them
  for every scenario at once (`MACHINES_LOOK` picks the look).
- **The planets' artefacts:** the trees, palms, rocks, ruins and other scenery the scenarios set on the
  planets (ARTEFACTS) stand where the original put them, from each planet's own models (`pdata/*.arb`). They
  stand in the way as in the original: machines go round the active ones (their boundaries, turned as they
  stand) and cannot build on them, while scenery (DUMB) blocks nothing. The active ones can be shot down as in
  the original, with the hit points and armour their scenario gives them, and take the damage they pass on
  (ONDESTROY) to the ones tied to them; recordings made before keep them whole, so they play back as played.
- **Campaign:** **Campaign** under Single Player in the main menu plays the original's 25 missions in its five star systems, from
  the training camp to Midian Prime.
  - Players as in the original, each with their own progress (`saves/campaign.json`): a won mission opens the
    ones after it (AFTER), and each keeps its highest score.
  - The choice of mission shows the systems, planets and missions open so far with their films and texts from
    your game copy. The briefing has the speaker's face, the objective, spoken, with its tasks and, once the
    mission has been played, its hints; Start plays the landing film when the mission has one.
  - The missions' scripts run as the original ran them: twelve kinds of condition (timers, places reached, unit
    and artefact counts, BMUs, research, shots fired, flags and their combinations) and ten kinds of action (won,
    lost, voice mails, tasks, reinforcements, squadrons sent to attack, sides changed, explosions, flags, actions
    enabled). Their voice mails wait their turn instead of being cut off. The briefing over the match marks the
    tasks done.
  - A won mission hands on the flags it set and, where the original kept them, its surviving machines (from
    commsat to sat); the missions after it read them.
  - A race the mission disguises (DISPLAY AS) wears another's colours on its machines, buildings, map dots and
    icons, as do the machines its factories make and the buildings its constructors put up, until it changes
    sides.
  - After the mission comes its film of victory or defeat, then the debriefing: its picture, the closing text,
    spoken, with the tasks done and failed, and Restart, Statistics or Continue to the choice of mission.
  - Saved games and replays of a campaign mission bring back what it took over and play out the same.
  - Checked by the tests: every mission loads with only kinds of condition and action the remake knows, and is
    lost once the player has nothing left; tut01, home, desspy and deepspac are won by playing their objective,
    home is lost with its control centre, deepspac's flags send suicide its waves, sat takes over commsat's
    survivors, and finger's APC lands its troops. All 25 play ten minutes, the AI against a simple driver,
    without a fault.
- **Films:** the original's Smacker films play straight from your game copy (`SmackerView`, with the decoder in
  `import/Machines.Import/Video`): the loading and intro films before the main menu the first time, and the
  campaign's films in its menus and between its missions. `tools/film-upscale` makes HD versions of them from
  your copy (`classic/films`, never committed), which every look but the classic one plays. A trailer of the
  remake's own, `films/trailer.ogv` beside the game (Ogg Theora), is all the start shows when it is there, in
  place of the loading and intro films; the main menu left alone still brings the logos and the intro film.
- **Models in motion:** the machines' glowing eyes and turn-to-face sprites, glowing parts such as the
  plasma weapons' green, rotors and turbines that spin, hips that bob and the bee bomber's energy ball, all
  as the original moved them. Hover machines keep their bodies level and swing their jets back as they speed
  up, forward as they brake and against each other as they turn; flyers pitch their bodies at each straight
  stretch, roll into turns and show their red thrust and orange brake lights, all planned when the move begins
  as the original planned them; real shadows replace the flat shadow plates under flyers. In the remake look, destroyed machines burst into
  their parts, which fly, bounce and sink away. Buildings play their working animations as the original
  switched them on: factories while they produce, mines while they fill, smelters as ore arrives, beacons
  and pods all the time. Terrain tiles take the colours of their own vertices, so the dark squares at rock
  corners are gone. Groups ordered somewhere spread out around the target as in the original instead of
  piling onto one point. The import format is now 5: start the import again after updating.
- **Music:** the original soundtrack from your own MP3s (**Music folder…** in the menu, with a volume
  slider), played as the original played its CD: the intro and then the menu tune, each map's own track
  when the match begins and then the in-game tracks at random, a victory or defeat tune at the end. Until a
  folder is picked, a `music` folder beside the game serves. `classic/game_path.txt` may name the game copy
  relative to the game's folder, so a game packed with its copy and soundtrack runs wherever it is unpacked.
- **Closer to the original:** its own mouse cursors, smoothly upscaled (Scale2x); the sun and moons on their
  real orbits, round the sky, with the planets' own pictures of them; barrels and pipes that turn to face
  the camera; turning ore holograms over found mineral sites; new machines come out on the factory pad,
  and a factory's assembly point (B) gathers them; machines walk into labs and garrisons through the door,
  which slides open, and come out by it when ordered, technicians at work in a lab too (`MatchOptions.LeaveLabs`; a
  squadron's order leaves those at work); the AI sends hurt machines into garrisons. Buildings turn with Space while placing.
  Plasma and pulse bolts, missiles and stings fly as the original's own models and do their damage where
  they strike, so slow ones can be dodged; in first person the trigger fires where the crosshair points.
  Rounds leave from the weapons' own muzzles and fly straight at what they aim at, up to flyers too. First
  person has the original crosshair with the target's health and armour bars and the compass, and the
  weapon panels (Tab picks the weapons; the Gorilla never picks its punch alone). The Gorilla's punch
  tears the ground open in burning cracks fanning out ahead of it, and the bee bomb throws up rings of blue
  fire, one after another and ever wider, under its spreading shock wave. Glowing parts (the machines'
  eyes) glow in their texture's pattern. Each planet's own sky dome hangs over it, tinted by the time of
  day, with the stars showing through at night. Clicks make the original's sounds, and a refused order its
  bad click. Buildings under construction stand as a pulsing green hologram while the
  constructors' arms work and their jets throw beams and sparks. Factory and lab queues take any number
  of entries, and a click cancels one.
  Painted night skies can be added in `game/assets/sky` (see its README for the prompts).
- **Fog of war** as the original drew it: your machines uncover the planet by their scanner range; looking
  at unknown ground darkens the view with static down to black, where nothing can be picked and the world
  is silent. A level 1 beacon's map shows only what you have uncovered; a level 3 beacon lifts the fog.
  It is your view only: the AI never had it, in the original either.
- **First start:** the game asks its few questions before the main menu: the game copy to import from
  (`GameLocator` finds it in Steam's libraries, GOG's games, Windows' list of programs and the usual folders,
  and offers it with one button; otherwise the player picks its folder; packaged builds import nothing:
  they start only with CD 1 in a drive, download their sealed assets and open them with it, see "Two variants"
  under Releases), the look (Classic or Overhauled, the default, each shown on the same machines turning side by
  side) and the soundtrack's folder. Each can be left for later; the options change every answer.
- **Keys:** **Change keys** in the options moves the camera's and first person's moves and the commands
  (initiative, assembly point, pause, menus, the views ...) to keys of the player's choice; a key already in
  use swaps, and the hints, the hot keys page and the tooltips show the keys chosen (`[keys]` in
  `user://settings.cfg`).
- **How well the AI plays:** skirmishes and rooms choose easy, normal or hard. Easy AIs think every other
  second, earn two thirds and set out later; hard ones earn half as much again and set out sooner; normal ones
  play as before and as every older recording. The opponent is the **Remake AI**, which pays for everything as the
  players do, or the **Original AI**, which has the one help the 1999 game gave its computers: a factory goes on
  building when the bank is empty, 1 BMU each 2.5 s (24 a minute), for nothing (MachLogFactory::update,
  `MatchOptions.OriginalAi`). The level applies to both. Since 0.8.2 both see to their money
  (`MatchOptions.SkirmishEconomy`, `AiController.Economy.cs`; skirmishes only, recordings from before play
  without it): carriers leave a dry mine for one that digs and are built as the mines and their way to a store
  need, a mine far from every store or a bank full for a minute gets a smelter (and a race of dozers a builder for
  it), the first two mines come before the scenario's plans, locators look round the pod and leave deposits nearer
  another pod alone, saving for a mine lets go after 90 s without progress, and labs take two items at a time,
  what the squads want first. And both play on into the late game (`MatchOptions.SkirmishLateGame`,
  `AiController.LateGame.cs`, the same way off for recordings from before): a squad whose script's DO is spent is
  built again after a pause (hard 1.5, normal 3, easy 5 minutes), squads that are ready wait for each other and set
  out as a wave that grows with the time played (normal from 6 fighters, hard from 8; easy goes alone), the next
  level of the squads' fighters is researched and built for their places (hard the best, normal a level short, easy
  two), the factory or technician a squad's machines need comes before the scenario's plans, a bank full for a minute
  buys another factory, a lab of level 3 and technicians for its stations, and a squad told to use the ion cannon or
  nukes gets them 20 minutes before it sets out. The plan and the measurements are in `docs/SKIRMISH-KI.md`.
- **Superweapons** (the remake's own, a 0.9.2 tester's wish): skirmishes and rooms switch them off for everyone,
  the computers included (`MatchOptions.Superweapons`, `GameWorld.IsSuperweapon`): the pod's ion cannon and the
  nuclear silo, the two the original warned every race of, are then not offered to any lab, no constructor builds a
  silo, a map's own silos and silo plans are left out and its pods get no cannon. On at first; recordings and saves
  that do not name it have them. It came with protocol 28.
- **German:** the options and the first start choose English or Deutsch (at first the system's). The German
  is in `game/lang/de.po`, keyed by the English; the original's own texts come from your game copy, in its
  language.
- **Soak test:** a 30-minute match of four AIs on m_green in the overhauled look ran without an error at
  108 fps on average (lowest 55, RTX 3060 laptop), 2.3 ms of render CPU and 3.9 ms of GPU a frame, its memory
  level after the first minutes.
- 508 tests. Every map runs AI-only for three minutes, and every map whose scripts give orders gets moving.

## Layout

| Folder | Holds |
| --- | --- |
| `import/Machines.Import` | Readers for every original data format: stats, research, factories, scenarios, AI scripts, menus, strings, planets, sounds |
| `sim/Machines.Sim` | The simulation core, plain C# with no Godot types: world, pathfinding on the original obstacles, economy, construction, production, research, combat, the original AI scripts |
| `net/Machines.Net` | Multiplayer messages and framing, the lockstep session and replays |
| `server/Machines.Relay` | The multiplayer relay: rooms, turn forwarding, checksum comparison (`--port`, default 7777; WebSockets and `/health` on `--http-port` or `PORT`), its Dockerfile and Cloud Run deploy script |
| `tests/Machines.Tests` | xUnit tests that pin the importers and simulation to the 1999 numbers |
| `game/` | The Godot 4 client: terrain, units, RTS camera, selection and orders, build menus, HUD, minimap, first person |
| `tools/classic-export` | Exports the original models from your own copy of the game (see its README) |
| `tools/sim-bench` | The performance gate: four players with 200 machines each, timed tick by tick (`dotnet run -c Release --project tools/sim-bench`) |
| `tools/asset-pack` | Seals `classic/` and the original's files the game reads into the asset pack, makes its list for R2, downloads and opens it as the game does, and compares installations byte for byte (the release check; see Releases) |
| `tools/cinematic` | Records the trailer as an MP4 (`render.sh`, needs the ffmpeg of `tools/film-upscale`) |
| `data/original` | Original design data, copied unchanged (see `data/README.md`) |
| `classic/` | Local-only (git-ignored): models and planet terrain exported from your game copy, and every look made from them; the packaged game downloads it sealed from R2 (see Releases) |
| `references/` | Local-only (git-ignored): OpenMachines mod, fan Blender models, screenshots, manual scans |

## Requirements

- .NET 10 SDK
- Godot 4.8, **.NET edition** (the standard edition cannot run C# scripts)
- Optional: your own copy of the game and the classic exporter, for the original models and textures.
  Without them the client shows simple race-coloured shapes.

## Build, test, play

```bash
dotnet test Machines.sln
```

Open `game/project.godot` in the Godot .NET editor and press Play. Godot builds `Machines.sln` from the
repository root (`dotnet/project/solution_directory`). The game opens on the main menu: Single Player, Multiplayer, Load Game, Extras and Options. Single Player holds
the story, the campaign, skirmish, Wired and Battle; Extras the replays and the model viewer. Campaign leads to the
players, the choice of mission and its briefing, Skirmish to the maps (double click starts one) and settings,
Options to the look (Customize to each part of it), volumes, window and the import
from your game copy. Options' Menu size is the largest the menus are drawn: a page that would not fit the window at that
size (a tall page, or a narrow 4:3 or 5:4 screen) is drawn smaller, so no button is ever cut off. When the relay
refuses the game's protocol, the multiplayer page says so big: update the game, or wait for the relay.

To look the machines over without loading a map, `powershell -File tools/showroom.ps1 [-Only GRUNT]` opens the
showroom (`scenes/Showroom.tscn`, `Showroom.cs`): every machine of the original, Wired and the story in a row of its
own, its original, overhauled and HD look side by side, idling, with a free camera (right mouse button: look; WASD,
Space/Q: fly; N/P: next or previous machine; 1/2/3: close up to a look; F: its eyes; T: turn them all). It is full in
about 15 seconds. `MACHINES_STUDIO=<folder> MACHINES_STUDIO_LINEUP=original,overhauled,hd` on `scenes/Studio.tscn`
writes the same machines as one picture sheet per look (`Studio.Lineup.cs`).

For automated checks, `MACHINES_MAP=<scenario>,<planet>` skips the menu, `MACHINES_SCREENSHOT=<file.png>`
saves a screenshot and quits (without fog of war unless `MACHINES_FOG=1`),
`MACHINES_LOOK=<look>[,terrain=original|sharpened|painted,models=original|overhauled|hd,lighting=on|off,effects=on|off,weather=on|off,scenery=on|off]`
picks the look for one run without saving it, `MACHINES_FPS_LOG=<file.csv>[,label]` measures the frames from 8 s into the match for 10 s, appends a line
to the file and quits (`Game.FpsProbe.cs`; `tools/bench/story-fps.ps1` runs it at three places of act 1 with each part of the look off in turn),
`MACHINES_STEP_LOG=1` prints how evenly each moving machine is drawn between the sim's ticks (`MACHINES_STEP_SPRING=1` brings the old spring back), `MACHINES_QUALITY=fastest|low|medium|high|ultra` the graphics quality (see
`GraphicsQuality.cs`; until the player chooses one, the first start measures the computer and picks it, see
`QualityProbe.cs`, and `MACHINES_QUALITY_PROBE=1` prints that measurement without keeping it), and `MACHINES_SCREENSHOT_PLAY=punchA,3` plays an animation 3 s in (see `Game.cs` and
`MenuScreens.cs` for the other `MACHINES_*` switches; `MACHINES_MENU_SCREENSHOT=<file.png>,<page>,<W>x<H>` saves a
menu page at any window size, and on the `models` page `MACHINES_MODEL=<id>[,hd,blue,forward,work,fire,punchA,...]`
picks a model and sets it going, see `ModelsPage.cs`). `MACHINES_CAMPAIGN=<mission>` plays a campaign mission
for the campaign's current player, and with it `MACHINES_SCREENSHOT_MENU=briefing` or `debrief` shows its
briefing or debriefing; the menu pages `campaign`, `missions` and `briefing` can be saved as above.
`MACHINES_MISSION_RUNS=<report.txt> dotnet test --filter CampaignRunTests` plays every mission for ten minutes,
the AI against a simple driver of the player's side, and writes how each went.
`MACHINES_TAA=0` leaves the remake light's temporal smoothing out for a run (see `PlanetLook.Smooth`), and
`MACHINES_SCREENSHOT_EXPLODE=<seconds>,<size>` blows something of that size up where the camera looks, that far into the match.
`MACHINES_NO_BORDERLAND=1` leaves the hills beyond the map edge out (`Borderland.cs`, on every planet under an open sky), to compare.
`MACHINES_SCREENSHOT_FRAMES=<n>,<seconds>` keeps n pictures that far apart, and `MACHINES_SCREENSHOT_TURN=<degrees>` turns the camera after each.
`MACHINES_SCREENSHOT_STAND=x,y,towardsX,towardsY` with `MACHINES_SCREENSHOT_FIRSTPERSON=1` sets the driven machine down at a
point of the planet, facing another, to look at a place of a map from where it shows best; `MACHINES_SCREENSHOT_STILL=1`
keeps the real mouse from looking or turning, so the same picture comes out each run (for before and after comparisons).
`MACHINES_SCREENSHOT_RESEARCHED=1` has the player's machines all researched, to look at what a factory offers, and with a
weapon combo (`L_PULSE_CANNON_R_VIRUS`) all but those that carry it, to look at them in a lab (which needs a Brainbox).
The remake's own skirmish maps are listed in `data/maps/maps.txt` (scenario, planet, title; the title is translated in
`game/lang/de.po`) and appear under TEST MAPS on the skirmish page. The **test range** (`testgelaende` on `m_moon`, Skirmish →
TEST MAPS → "Test range", or `MACHINES_MAP=testgelaende,m_moon`) gives whichever start you take every building and every
machine the research tree offers (each chassis level and weapon variant, the Demon Warlord too) in rows from the pod, all
research done (`data/maps/testgelaende.rsi`; `GameData.LoadResearch` takes a research file from `data/maps` before the
original's) and 10000 BMUs. The other starts hold the same arsenal with no AI script and no allies: targets that stand
still and only fight what comes near them; nothing of theirs is built or sent out. `dotnet run --project tools/test-range [-- <planet>]` writes the
map anew (after a change of the research tree or the model list); `TestRangeMapTests` checks it.
The remake's own planets with heights of their own (`data/planets/<name>` with `heights.bin`, `materials.png` and
`sky.txt`) are made by `tools/planet-maker` (act 1's crash planet: `python tools/planet-maker/wrackoede.py`, then
`MACHINES_MAP=akt1,wrackoede`); the game builds their ground from the heights (`ClassicAssets.OwnPlanets.cs`) and sets
story props named by a scenario's artefacts on them.
`MACHINES_OPTIONS=gamma=1.8,reverse_keys=on,reverse_mouse=on,selection_2d=on,sound_3d=off,dof=strong,film=on` sets
the options (see `GameOptions.cs`) for one run without saving them, `MACHINES_LANG=de` or `en` the language,
and `MACHINES_AI=easy`, `normal` or `hard` how well the AIs of a `MACHINES_MAP` run play, `MACHINES_ORIGINAL_AI=1`
that they play as the original AI. `MACHINES_PERF=<seconds>`
logs what each second's frames cost for that long, then sums it up and ends the game (see `PerfLog.cs`); each
second it also says what the slowest frame spent its time on (the tick, the collector's pause, path searches),
`MACHINES_PERF_SIM=1` adds the parts of the tick, and `using var _ = PerfLog.Timed("...")` in a node times it too.
A 10-against-10 battle of bots on High (`MACHINES_BATTLE=m_desert,team=10`) ran at 144 fps on average at
1920×1080 (RTX 2070 Super) with no frame over 33 ms once the fight was on, where it had stopped for up to 350 ms:
the path searches a tick's commands need run between the ticks on other threads (`NavGrid.SearchAhead`, exactly
as the tick would, so no recording or golden sum moves), the radar no longer reads its blips' pictures back every
frame, and the first generation of the garbage collector is gathered every 4 MiB (`GarbagePacer`).
In a match a round meets an artefact (a wreck lying askew, a long rock) where its own outline stands, not in the square
round its farthest corner (`GameWorld.EntryIntoPrism`); a story's fights keep the squares' cover they were weighed with
(the prologue's escape needs it). What flies and what drives pass over and under each other (`GameWorld.Flies`), and a
round of Wired's spread that went past everything is drawn flying on into the ground or out of sight instead of bursting
in the air (`Game.ShotOn`).
`MACHINES_STORY_ARMOURY_TEST=1` with `MACHINES_MAP=prolog` and `MACHINES_STORY=prolog,9` (or `,10`) runs through the
armoury's view and sound once section 6 shows, by the view alone: the lockdown's klaxon, bolts and lamps dipping, a batch's
doors, gate N, the workbench's strip, mount and mend held, a wreck with its gun stripped bare in sparks, Old Iron's motor,
rev, scrape, crash and stun, the lift's hum, an electric crackle, gate N straining and the power dip, each step printed as
`armoury test: <seconds> <step>` (with `MACHINES_AUDIO_TRACE=1` every sound prints its `audio story-sfx` line too; see
`Game.StoryArmoury.Test.cs`).

The arena's ground (planet and scenario `arena`) is made whole by `tools/planet-maker/arena.py` (numpy only; `--plan <png>`
draws the plan): heights every 2 m, closed ground, kinds of ground, rocks, palms and the mode's places come from one list of
circles and ways, whose western half is mirrored cell by cell. `water.txt` gives an own planet a water level, `map.png` the
picture shown until the game has taken its own (and in the Classic look). A rock of the original's stands at any size as
`hrock1@<name>` (its artefact's box) or `hrock1@9x7x5` (across, deep, high). `ArenaGroundTests` checks that both halves are the same
and every place is reached by the smallest and largest hero. `MACHINES_MAP_TOUR=<folder>;<name>=x,y,up,towardsX,towardsY,towardsUp;...`
takes pictures of a map from many places in one run, without the HUD, and logs each one's frame time (`MapTour.cs`).

The prologue's escape (section 7) has two switches of its own, both with `MACHINES_MAP=prolog` and
`MACHINES_STORY=prolog,12` (or `13`, `14`). `MACHINES_STORY_ESCAPE_TEST=lift|crates|breach|hold|shutter|jets|bridge|bay` (offline
only) puts the unhurtable trio where that set piece plays, looking at it, a few ticks into the match, with the world as a
run that got there has it (the Kühlschlange's crate walls shot through from `breach` on, the Notgang caved in and door P
open from `hold` on, the jets started from `jets` on); the
director's own beats then play it, and every second the console prints the hazards (`escape: t=... rails [...] shutter
... jets [...] collapsed ... bridge ...`; see `Game.StoryEscape.cs`). With `MACHINES_STORY_DRIVE=<folder>` the driver
runs section 7 on its own legs to the bay (`StoryDriver.Escape.cs`), printing each beat with the seconds left
(`story drive: escape: <beat> at <s> s, T-<left>`) and the launch; `MACHINES_STORY_DRIVE_SHUTDOWN=1` or `2` has it stand
in the hold's west landing until the Notabschaltung has come and gone that often (after 40 s without one it shoots its
own Locator down, counted as a fallback). `MACHINES_OPTIONS=soft_list=on` turns on Soften the list for a run.

Act 1 (`MACHINES_STORY=akt1`, or `akt1,1` for the first night's checkpoint, `akt1,2` for the pod with its power back, `akt1,3` for the morning, `akt1,4` for the top of the way down into the crater) is played on open ground, the crash planet
wrackoede, without a deck: its seats start at places of its own (`StoryScripts.OpenSpawns`), its spots to use are
`StoryField`'s, and `MACHINES_SCREENSHOT_STORY=x,y,angle` sets the trio down on it as on a deck. `MACHINES_SCREENSHOT_LOOK=-30` tilts the view down that many degrees with it. Its pod is the game's
Pod drawn by the view alone (`Game.StoryAct1.cs`), leaning with the pad the generator tilts under it; in the sim it is a
ring of invisible wall artefacts on the nav grid's 4 m cells with its door open to the north (`Act1.PodWalls`). The view
moves its door leaves itself (`RigView.Animate`, as no building of the sim does); `MACHINES_SCREENSHOT_POD_POWER=<seconds>`
shows its power coming back that far into the run (lamps flickering on, the door shutting and opening again), for pictures.
`MACHINES_SCREENSHOT_PULSE=<seconds>` sends out L-7's scanner pulse that far into the run: on the crash planet it shows every
find within its reach for ten seconds (StoryHud.PulsedFinds; the pulse's event is handled in Game.Story, since the Wired
HUD that shows it elsewhere does not exist in a story).
Inside the shell the view lays a floor of its own over the pad (`PodFloor`): the prologue's deck plating (`kit_floor`'s
material, tiled at the deck's 4 m) with black-amber bands across the door and the open arch at the back, 4 cm over the
sand, as a child of the pod so it leans and hides with it; the ground's stones are cleared from under it.
From inside, the pod is the original's own interior of the Pod (the HD model keeps the classic `interior` node: red walls
with their arches, the grilles, the mast of screens under the roof, its lamps), shown while the faceplate is within it and
the shell then only casting its shadow, as `ShowInteriors` does for any building. The original closed its doorway (black
`chim1` planes and the gate painted behind the doors); `RigView.OpenInteriorEntrance` cuts the planes across the doorway
away below its ceiling and draws the door leaves from inside too, so the world shows through the open door. Without the
pod's power its interior's lamps stay dark (`RigView.InteriorDark`).
The act opens with the pod's landing (`data/planets/wrackoede/landung.cut`, the beat `landing` at checkpoint 0): the view
plays it once the match shows, with the pod and the trio hidden, and lifts the black over the pod after it; a picture that
sets the trio down (`MACHINES_SCREENSHOT_STORY`) goes without it. The pod falls for ten seconds and is in the picture
all the way: a wide take from the ground; a long lens from its side for seven seconds, which lets it go over its last
two (`letgo=` on a take: the pan slows to a halt and what it followed runs out of the picture, here half a second
before the cut); then it strikes before a low camera 40 m off, which stays for seven seconds, and is last seen from
above. A ride beside the pod between the long lens and the strike is out again (user 2026-12-07; a `chase` take's
`to=` on its offset, which let the pod come down past the camera, stays in the scripts' language). Close by it falls
at 270 m/s. Its trail is a cloud of glowing motes (`motes=1` beside a prop's `trail=`, `FilmCamera.MoteTrail`), where
a band (`TrailMaterial`, which the prologue's film and the falling wreckage keep) read as one straight stroke: 3600 a second are shed along
its way, evenly between one frame and the next, each drifting outward and slowing, cooling from white through orange
to red and going out, half of them within about half a second, a quarter after five and one in ten after ten seconds,
the long-lived cooling and fading more slowly (user 2026-12-08: longer, fewer and fewer towards its end but not all
gone, and smaller motes), so the trail is dense at the head, widens and thins within the hundred metres a long lens
shows, and runs on far behind in ever fewer single sparks (the prologue's pod keeps its band: the motes in its entry,
seen from beside it at 3 km/s, looked wrong to the user, 2026-12-08: "weglassen"). Only the motes
still alight are kept, in the script's own list, and drawn as one MultiMesh; far off a mote is drawn two pixels across and as much
dimmer, so the trail does not flicker out when seen from kilometres away. Before the strike the roar of re-entry is heard (`amb_reentry`, as beside the
mothership in the prologue's film), not the wind of a pod let go. The film has its own music, Deep Sands, Deep Drums
(`story/music/deep_sands_deep_drums`; Glass Ruin before it), placed so that its great drum, which comes in 12.48 s into it, falls on the strike: a `music` cue's
`beat=` and `on=` name a second of the track and the second of the part it is to be heard at, the track starts as far
into itself as the part is short of that, and until the beat has come `FilmCamera.KeepBeat` holds it to the picture
(more than 25 ms apart it plays faster or slower, by 2 to 6 % as the time to the beat asks, and where that cannot
bring it right, or half a second apart, it is set right at once; a frame that takes long stops the picture's clock
and not the music's). In a recording the track is where it is planned to the sample, in
the flash's frame, in play 7 to 16 ms off. The music is not faded out: a `music` cue's `after=` (dB) lets the track
play on when the cutscene is over, into the play and to its end, eased to that level over five seconds, and with
`back=1` the story's own music, which a cutscene's music silences, comes back when the track is over (without
`after=`, when the cutscene ends). The landing's plays on at the level the options' music volume gives it and nothing on top
(`after=0`, the user's choice; the film lifts it by 4 dB, and the file is 6 dB louder than the night's music). The next cutscene's music
takes its place (`FilmCamera._playingOn`). While it plays, four and a half minutes, the night's and a fight's own
music stay silent. `music off fade=` still lets a track go slowly (what is heard falls with the square of the time
left; a `silence` after it would let it go on, taken off its bus and played straight out at the level it had).
Nothing of the match is heard under the film (its script's
`world -80`): a script that takes the world out, at -60 dB or lower, has its own sounds played beside the world's bus
(`StoryAudio.FilmBus`, `FilmCamera.OwnSounds`), so the storm's wind, the trio's engines and Bob's fire in the pod on
its pad are silent while the film shows that pod falling, and come back over 2.5 s after it. The film plays no bed of
noise of its own (the far fire's crackle is gone, the pod's burn lies under the music), and no `silence` is cut into
its end: with one, the sound fell into a hole, and the match's sounds burst back in on the last frame. The weather's
wind and rain play on the effects' bus (played straight out, the wind blew on through every cutscene's silence). Act 1
has none of the deck's ambience (`StorySounds.Look`): by its section number the dark bay's hall and ventilation
hummed on the planet, a steady rush under the film and the play. Bob, who lies broken as the act begins, is knocked
down without his bark (`KnockDownForStory(quiet: true)`): it spoke into the film. The strike's glare stands before the pod
and outshines it (the `flash` cue's `before=14`: the flash is drawn so many metres nearer the camera at the size it
has from there, the shader's `nearer`; it goes off in the pod's middle, and the hull cut a dark shape out of it). The
strike's sound is the user's own mix of it (`pod_impact_hall`, made in REAPER from `pod_impact`, 13 s: its hall and
its lower layer are in the file, so it plays once and as it is; `pod_impact` stays for the prologue's film and the
wreckage). A hall in the game was tried first (a bus with a reverb, and the same sound at `pitch=0.5` under it) and
is gone again; what it taught: Godot's reverb at RoomSize 1 hardly dies at all and piles a low sound up into a drone,
half of what a layer an octave down carries lies below hearing (the strike's own weight is at 20-30 Hz), and in the
strike's first second the output's limiter holds the strike and the music's drum at its ceiling together, so more
level changes nothing there. The film's sounds for mixing outside the game (raw WAVs, the picture without sound, a
list of each cue's time, level and pitch) are made by hand with ffmpeg from `game/assets/story/sfx` and the script.
The embers that drift about the pod once it is down (`Effects.HeatEmbers`) and the smoke rising from it (the
script's `smoke pod`) are the world's, not the prop's, and went on where it had stood when the film was over, through
the inside of the pod the trio wakes in: a cutscene's end now takes away what its props left in the match's world
(`SceneProp.Leave`; a `smoke` cue at a prop's name is that prop's). Smoke at a place of the map stays, as the wreck's
column far off does. A click no longer skips a cutscene while a
movie is written (`OS.HasFeature("movie")`): the recording's window stands on the desktop, and a click meant for
something else ended two recordings halfway. The cameras of the strike stand where none of the wreckage round the
pad lies before them (the ring of crates and hull panels 35 to 55 m off the pod is open to the north-west). A prop that lands (`land=`) throws the ground up (`Effects.SandFountain`), and when it is as large as a
hull (3 m or more from its middle to its wall, measured from its model) it does so in a ring round itself, not out of
its middle, where sand, dust and sparks came out through its walls: the fountain and the dust (`DustBurst`) take the
hull's radius (`around`, `Effects.Ringed`: the particles start in a ring outside it and drift away from it), and in
place of `Explosion` it sets off `RimBlast`, the blast's light, shock ring and sparks along the wall, without its
balls of fire. The fountain is a column of sand about
`land` times 14 m high with a crown round it (its clouds fade over a seventh of that height where they meet the
ground, so those that come down again are not cut off along it; the clods fade out where they lie), grains (`FxShaders.GrainDot`: small round dots, thousands of them, the air tugging at them, gone where they land; as streaks they read as scratches, and so did the sparks and embers, now `SparkDot`) and clods on their
own arcs under a gravity of 14 m/s², all of it turning over and coming down, then for some seconds a rain of grains and
thin veils out of the air over the strike; lit by the strike's fire at first, else as dark as `PlanetLook.Night`
makes it. The low ring of dust (`DustBurst`) rolls out under it. The pod's way has two legs, changed on a cut (a second
`prop` cue of the same name replaces the first): far off it slants in with its base leading exactly along its way
(`nose=-y`), close by it falls with `stand=1`, which holds a prop as the ground lies under its goal
(`FilmCamera.GroundLean`, the same lean act 1's pod gets) and lets it fall along that axis from as far off as the
cue's start is, so its trail stands straight behind it on both legs and the pod the film leaves stands as the pod the
trio wakes in. It drives 8.5 m into the ground (`sink=`, up to where the capsule is widest) and throws up a wall of
sand: the cue `event crater` at the strike tells the game (`Game.StoryAct1.Crater.cs`), which shows a rim of loose,
burnt sand round the capsule, its crest a metre and a half off the hull and about 4.6 m high, and keeps a wider,
lower one round act 1's pod from then on, open before its door, with a burn on the ground inside it; the ground itself
is not dug (it is the sim's). The rim is a mesh over the planet's heights, uneven all round in its height, its crest
and the reach of its tongues, floating a third of a metre over the ground (lying on it, it met the ground's triangles
in a chequer of patches, and dipping under it, it ended in a hard line). It is drawn solid, so the glowing hull does
not shine through it, and towards its feet the shader leaves more and more of it out in tongues and specks, as thrown
sand thins out; its pattern and bumps come from a simplex noise texture (a hash per square metre showed as a
chequerboard). While a film plays the pod's console is
hidden with the pod. `heat=` makes a prop's bow glow and nothing
else of it (`HeatShader`, a material overlay over the lower third of the hull): white-hot in flight, cooling within
seconds of the landing to a dull red that stays, with a light on the ground about it (above what `sink=` buries, and
kept bright enough to show the sand round the hull) and embers adrift in the hot air (`Effects.HeatEmbers`). The prologue has no film outside any more
(`StoryFilm.Outside`): its card follows the black of "Abwurf" in the story's own match.
By day wreckage comes down on act 1's plain (`StorySkyfall`, `GameWorld.StorySkyfall.cs`; not at night, not in act 2):
from 45 s after the morning a piece is announced every 35 to 75 s, 5 s before it strikes (the cue
`skyfall <number> <ticks> <reach> aimed|stray` at the place, then `skystrike <number>`). While the Locator travels
(2.5 m/s or more over the last second), nobody of the ship hunts the trio and the piece's chance says so (0.6), it is
aimed at where the Locator will be if it keeps going, up to 8 m off; else it is a stray 70 to 260 m from the Locator
and no nearer than 45 m to any of the trio. None falls within 150 m of the pod or 30 m of a spot of the story (a
find, a console; a place that fits neither is left out and the piece falls as a stray, or not at all after six tries).
A strike takes 30 % of a machine's hit
points within 6 m, falling to 6 % at its reach of 15 m, armour ignored (`HazardHit`), from the ship's machines as
from the trio; the computer's Grunts and the squad's recruits lose 0.35 of that, and a machine that hangs in a
maintenance clamp is spared. Its numbers come from a hash of the
piece's number and the tick the morning came, not from the world's random stream, so nothing else in a run changes;
its state goes into the checksum once the first piece is on the clock. The view shows each piece (`SkyPiece`): a
glowing lump of the hull with the film's trail, falling at 230 m/s 36 degrees under the horizon the way the wreckage
goes in the sky (from the north-west towards the crater, so it passes over a trio bound for the crater from behind),
a soft ring of light on the ground, its band where the strike's reach ends, that beats faster as it nears (no sharp
line in it: seen from a machine's height a hard rim read as a flat bar), the console's line "Wreckage coming
down: n m" when it falls within 60 m of this screen's hero, the strike (`Explosion`, `SandFountain`, `DustBurst`,
`Scorch`) and the lump left half buried for two and a half minutes. Its sounds are the landing film's
(`pod_drop_wind`, `pod_impact`, pitched up). `MACHINES_SCREENSHOT_SKYFALL=<seconds>,<metres>` shows one coming down
that far before the hero, the view's alone. The act 1 driver stands or backs off when one is announced near its way
(`StoryDriver.Act1.cs`, `Travel`). In the sky a piece burns up every ten seconds or so on the crash planet
(`AlienSky.MeteorEvery` 5, `MeteorChance` 0.5; it was one in thirty).
Scene 3 (checkpoint 2, the power back) has the pod's hangar: its console (`Act1.Console`, a `StoryField` spot) opens the
story's hangar over the match (`StoryDesk`/`StoryHangarHost` on the hangar's page; the Hangar key opens it again in the
pod). It fits a hero of the trio out by `StoryRefitCommand` (chassis and a weapon per mounting) from the parts the trio
owns together (`StoryParts`: the seats' own chassis, the pod's stock `Act1.PodStock` of two Grunt 2 chassis, and the
host's kept salvage, `StoryProgress.Salvaged`, which goes into the match as `StoryOptions.Salvage` for every chapter after
the prologue); the world refuses parts not owned or worn by another, a chassis of the wrong kind (the Locator stays a
locator), anyone outside the pod, and a chassis put on for the first time without the BMU for it: half its Wired price
(`StoryParts.Price`, user 2026-12-19, "BMU ersetzt Erfahrung"; the seats' own chassis and the pod's stock are free), paid
once for the story and kept as the silent mark `paid:<chassis>` in the salvage. The screen shows the trio's BMU at its
head and the price on each chassis not paid for yet. Modules and abilities (user 2026-12-19: all found, none bought) are
parts too (`module:<id>`, `ability:<id>`, Wired's catalogue): the refit carries them as slot lists (`Modules`,
`Abilities`, comma-joined, blank = empty slot, null = keep), checked against the chassis' module slots and the two ability
slots, one of each to a hero; the outfit an option carries is `chassis|left|right|top|modules|abilities` (an old one of four
fields still dresses). Act 1's finds: `Act1.ModuleFinds` (night vision at the old Locator, plates in the stern field,
repair at the workshop, each a spot; the view draws a torn-off junction box with a pulsing light, `Game.StoryAct1.Modules`),
the canyon store's drive (`Act1.OutpostDrive`), the bunker's targeting computer (`Bunker.Targeting`) and the tomb
guardian's Supercharge (`Tomb.Supercharge`), the last three each by a beat that also gives it to one who took the store,
the cannon or beat the guardian before. Supercharge in the story mends the others of the trio in reach as well. The HUD
draws the hero's abilities beside the BMU (`StoryHud.Abilities`); `AnnounceStoryFind` says a module or ability kept.
`MACHINES_SCREENSHOT_STORY_HANGAR=l7|ike|bob|both` (with `MACHINES_STORY=akt1,2` and the trio set
down at the console, e.g. `MACHINES_SCREENSHOT_STORY=603,2514,180,-6`) uses the console at once and puts that hero on the
bench, a Grunt fitted out with Grunt 2 (`both`: Ike, then Bob, then Done, and seven seconds later the morning), printing
`act 1 hangar: ...` lines; from checkpoint 3 `bolter` puts an old Bolter on Ike and `old` puts Bob on the old Grunt with
one and closes the hangar four seconds later, `module` puts the first module found into Ike's module slot with that shelf
shown, `ability` the first ability into the Locator's first slot and closes the hangar, given the finds by `MACHINES_STORY_SALVAGE=<find>,...` (a chapter after the prologue starts with these as if the save
had kept them, e.g. `weapon:BOLTER@grave_bolter_a,chassis:grunt_proto@grave_chassis_a`).
Act 1's sky runs (user 2026-12-19): `GameWorld.RunSky(hour, rate)` lets the sky go from an hour at a share of the game's
time (`SkyTime = SkyHour + (Time - SkyFrom) * SkyRate`, saved and checksummed like the rest; `HeldHour` still wins where
set, as in act 2). `Act1.Night` runs it from `Act1.Midnight` at `Act1.SkyRate` (a third), `Act1.Day` (checkpoints 3 and
4) from `Act1.Morning`. The beat `storm_over` drops the storm flag at `Act1.StormEnds` (the view's storm dies down before
it, `Act1.StormLeft`, Weather.Asked); the beat `sunrise` fires on `Act1.Light` (the planet's darkness under half, some
14 minutes after midnight; `Act1.Sunrise`, the sun at the horizon, comes 2.5 minutes earlier and is still pitch dark):
the stealth flag goes, daylight comes, L-7 says `A1_L7_DAWN`, and the night watch (`Act1.NightPatrols` in `Act1.Night.cs`: two Grunt 1 on the debris field's north round, one on its
south round, a Reaper 2 with a plasma rifle on the wide round, searchlights on, kept to their rounds by `night_home`; the
Schlepper's place until 2026-12-19) is sent off blind (`Withdraw` to `Act1.NightOff`) and taken off the map once 220 m
from all the trio or 90 s after sunrise (`night_off`), whatever the night's progress. Scene 4: both Grunts above Grunt 1,
`Act1.FittedSeconds` (1 s) later the beat `morning`, by night or by day: checkpoint 3; nobody is moved. `SetUp` for checkpoint 3 runs the sky
from `Act1.Morning` and sets the trio before the pod's door (`Act1.MorningSpawns`), with the hangar's console open and both Grunts on the pod's Grunt 2. The open middle's three
goals stand at once (`Act1.Goals`: graveyard, radio mast, wreck, each with its done flag `graveyard_done`, `mast_done`,
`wreck_done`); the objective "Explore: ... (n/3)" has no place of its own but goals (`StoryMarks.SetGoals`/`Goals`, flags
`goal:<n>:<name>@<place>` cleared with the objective), which the HUD marks each by name in the view and as gold notches on
the motion tracker's rim (`StoryReadout.Goals`); the beat `goals` keeps count and marks up every second, the graveyard's
moving to its nearest find left while the Locator is on its plain. The beat `finale` waits for all three flags (see the
finale below; the mast's and the wreck's stages set their flags). The graveyard
(`Act1.GraveWrecks`, `Act1.OldLocator`): four old Grunt wrecks to strip and the old Locator to read, `StoryField` spots
whose finds `Then.Keep` puts in `StoryRun.Salvage` (cue `kept <find>`, which the host's view saves at once,
`StoryProgress.AddSalvaged`). A find is named for its wreck after an `@` (`weapon:BOLTER@grave_bolter_a`;
`StoryParts.Plain` drops it when counting parts), so two Bolters are two parts and a find kept is not offered again; the
fragment is kept as `lore:graveyard_fragment` and its line `A1_HUD_FRAGMENT` (text only, speaker hud) shows as a subtitle.
The fragment and both Bolters kept set `graveyard_done`. The old Grunt chassis is `grunt_proto`, a chassis the story
alone has (`WiredCatalogue.StoryChassis`: `FindChassis` finds it, no list of Wired's or Battle's has it): Grunt 1's body
with `HitPointShare` 1.5 and `SpeedShare` 0.75 (two knobs of `WiredChassis` that are 1 for every other chassis), and the Machines demo's two-eyed Grunt on tracks as
model (`AGGRESSOR_1_GRUNT_PROTO`, tools/blender/recipes/grunt_proto.py; the Grunt 1 where it has not been built).
The relics on the plain are scenario artefacts (`wrackoede.py`'s `graveyard_field`): `pod_drop@old`, a story prop that
`Props.Lean` tilts as every `@old` prop, and `relic@<kind>` (grunt, grunt_quad, walker, dozer, behemoth,
locator), old machines that the view shows by their models, unarmed (`Game.Relic`, `OldMachine`): the demo's prototypes
(the old Grunt, the four-eyed ones on tracks and on wheels, the tall walker knelt down at 0.6 of its size; see
tools/blender/README.md) and the original's Dozer, Behemoth and Locator; both are weathered (`Weathered`: faded, no glow,
a veil of dust). `MACHINES_SCREENSHOT_STORY_USE=<spot>` has the Locator hold Use on that spot as soon as it stands at it,
for pictures of a strip or the fragment (or a find of the stern field: `stern_blueprint`, `stern_charge`, `stern_chassis`).
Goal flags are not saved, only kept finds are: `SetUp` from checkpoint 3 on sets each goal's flag whose finds the story kept
(`Act1.Found`: the fragment and both Bolters, `lore:mast_core4`, `blueprint:dozer1`), and the goal beats fire only for a
goal not yet set, so a goal done before is not announced again; likewise a find's own beat (a strip, the fragment, a find of
the stern field) fires only for a find taken now (`Act1.Taking`: its spot done and the find not kept before), so a kept
blueprint or fragment says nothing at a checkpoint. The open middle's beats have span 4, so they run from
checkpoint 3 and again from 4 (the director counts beats of a lower span fired at a later checkpoint).
The radio mast (`Act1.Mast.cs`): `tools/planet-maker/wrackoede.py` sets `radio_mast` on the mesa's top, an artefact 5 by
5 m and 48 m high (in the way and of sight) shown by the story prop `radio_mast.glb` (`tools/blender/radio_mast.py`: a
lattice tower banded red and white, two dishes, a beacon, the cabinet between its legs; the view adds a solid banded shaft
beyond 140 m, where the lattice is thinner than a pixel, and the beacon's red glow). The beat `mast_target` registers the
hack target `radio_mast` at the cabinet (`HackDesk.Registered`, a tower's board: three target chips in order) unless the
story kept the mast's finding; there is no deck marker for it, so the field HUD prompts for it (`StoryHud.Field`, "Hack
the radio mast") and marks it. Hacked (`mast_hacked`): the lines `A1_HUD_MAST_NET`, `A1_HUD_RESTORE` (shown as the HUD's
own bar, as the prologue's `P_HUD_DECRYPT`, counting up to `Act1.CoreRestore` = 4 %: `StoryHud.Restore`), `A1_L7_BACKUP`
and Bob's `A1_BOB_MAST`, all text only, and `lore:mast_core4` is kept; then `mast_done`.
`MACHINES_HACK_SCRIPT=radio_mast[,<png>]` (with `MACHINES_STORY=akt1,3`) plays its board for pictures.
The wreck (`Act1.Wreck.cs`): the crater is closed but for one way down (`wrackoede.py`'s `CRATER_WAY`): a cut about 16 m
wide that falls evenly (some 12 degrees) from the plain south of the rim through a breach in it to the floor south-east of
the stern, its sides cliffs; at its foot the stern field (`STERN_FIELD`, an ellipse of about 128 by 104 m, `Act1.FieldMiddle`),
which the obstacles leave open in the crater's closed floor, with the stern's wreckage strewn along its edge and some
inside for cover (`stern_field`: `<prop>@stern` artefacts). Reaching the way's top (`Act1.WayTop`, within 24 m) is
checkpoint 4 (the beat `rim`, span 3, once); `SetUp` for 4 sets the trio there (`Act1.RimSpawns`) with each Grunt on
Grunt 2 and a light weapon the story kept (an old Bolter first), as the pod's hangar is far. The wreck goal's mark points
at the way's top, and at the blueprint once the Locator is in the crater (`Act1.InCrater`: within 486 m of its middle).
Three guards (`Act1.Guards`: a Grunt 2 and two Grunt 1, Bolters) walk rounds over the field (`StoryStealth.Rounds`,
`wreck_west`, `wreck_east`, `wreck_middle`), searchlights on (`StoryWatch` makes them searchlight seekers; the view's
`ActorView.Searchlight` and `ActorView.DayLamp` show their cones by day in the crater's smoke). The sneaking's flag
(`StoryMarks.Stealth`) is set while the Locator is in the crater only (beat `crater_stealth`), so there they see by the
Thresher's rule; seen, they hunt, call each other and fire (half harm, slowly), and a guard with the Locator in its sight
within 6 m of it has caught it (`GuardCatches`: cue `wreck caught`, `LocatorLost`): the act starts again at checkpoint 4,
with what was kept. A guard that hunts or searches more than 150 m from the field gives up and goes back to its round
(`guards_home`), so the rim stays safe. The field's finds (`Act1.SternFinds`, `StoryField` spots): `stern_charge`
(`weapon:ELECTRIC_CHARGE@stern_charge`), `stern_chassis` (`chassis:grunt3@stern_chassis`) and, by the hole in the stern,
`stern_blueprint`: the first blueprint, kept as `blueprint:dozer1` (cue `blueprint dozer1`: "Blueprint found: Dozer",
and L-7's `A1_L7_BLUEPRINT`); kept, `wreck_done`. Blueprints are kept as any find and shown apart on the story page
("Blueprints: ..."); they are to unlock what later RTS missions can build. Ike's line at the rim differs by whether the
mast was hacked first (`A1_IKE_BACKUP`, else `A1_IKE_WRECK`). The view (`Game.StoryAct1.Wreck.cs`) draws the Schlepper's
drag marks from the way's top down to the hole in the stern (`Act1.DragMarks`), a console with the blueprint blinking, the
charge by a crate and a Grunt 3 lying on its side.
The survivors' camp (`Game.StoryAct1.Camp.cs`, the view's alone) stands on the crater's closed floor north-east of the stern
field and grows with the goals done (`Act1.CampStage`, 0 to 3 from the run's flags, so every peer shows the same): work
lights on poles, a generator and crates at first; a working SMELTER_1 with its furnace's glow; a MINE_1 and more lights; four
watch towers (a scaffold with a Missile Emplacement 2 turret and a sweeping searchlight). The crater's gloom (`fx_gloom`, a
FogVolume of smoke-brown haze, `Effects.GloomDensity` 0.025 at its bottom, thinned from a near-black 0.08 so the walls and
the wreck still show) dims it, so each light has an unfogged glow dot that keeps a few pixels far off (read from the
rim and the way's top), lights the smoke round it (`LightVolumetricFogEnergy`), and a FogVolume of negative density over
the camp thins the gloom there, so its buildings show from close by.
The finale (`Act1.Finale.cs`, scene 7 "Der Kraterrand"): with all three goals done the beat `finale` says L-7's
`A1_L7_RIM` (text only) and sets the objective "To the crater's rim" at `Act1.RimView` (2298,1248, the rim's crest just
east of the breach, out of the crater and beyond the guards' leash, with nothing of the rim between it and the camp or the
bow; `GoalsObjective` no longer sets the count once all three are done). The Locator within `Act1.RimViewReach` (14 m) of it
fires `crater_rim`: the objective goes and the cue `rim view` is given. Since 2026-12-19 (user: the Löscher's scene out
for now, act 1 does not end there, "A") no film plays and no card stands: `Act1.RimLookSeconds` (4) later the beat
`act_end` travels on into act 2 from its start (`Then.Travel` to `akt2`, 0, as the tomb and the bunker are entered), and
`FollowStoryTravel` notes act 1 done and act 2 reached in the host's progress before act 2 is built behind the loading
screen with what the story kept, the BMU and the outfits. What follows describes the film as it was, unplayed now and
kept for act 2: the trio held (`Hold`) and the cue `cutscene kraterrand` played the film
(`data/planets/wrackoede/kraterrand.cut`, its outside part, in the act's own match, ending black: `StoryFilm.Of(akt1)` is the
act's last cutscene, without a film outside). `Act1.FinaleSeconds` (25) later the beat `act_end` ended the act
(`StoryEnding.Escaped`); the view's `FollowStoryEnd` then notes act 1 done in the host's progress and shows the act's card
over the black ("Act 1 complete", „Gestrandet“, "Act 2 is coming.": `StoryProgress.Completion`), and Continue leaves for
the story page. Leaving for the menus is deferred to the frame's end (`LeaveStoryFilm`): changing the scene at once from
`_Process` took the match out of the tree mid-frame (a one-frame `!is_inside_tree` error and a NullReferenceException in
`UpdateHover`). While a film of act 1 plays the trio's views stay hidden (`ActorView.FilmedAway`, which the views apply each
frame). The film: from the rim over the crater (the wreck in smoke and fire, the camp's lights), down to the camp, from the
rim again panning to the bow and closing in (fixed takes with the format's new `to=` glide, `lookto=` pan and `fovto=`
zoom), the Löscher walking up the bow's deck to its broken end (`Act1.BowTop`, 2398,748, some 53 m over the plain) and
turning to look up at the rim (prop cues with the new `walk=1`, `turn=`, `paint=` and `eyes=`), the HUD's
`A1_HUD_ERASER` ("ID: ERASER. Status: active."), and black. The Löscher is Wired's Widow
(`AGGRESSOR_6_ASSASSIN_LR_PLASMA_RIFLE_X2`) at 1.5 times its size, painted dark and with red eyes, until he has his own
black and red. Heights in a cutscene's points outside are over the ground below but never under 0 (`FilmCamera.Ground`),
so in the crater they are the plain's own (the floor -59.5, the bow's deck +47 to +55). For pictures of the film,
`MACHINES_STORY=akt1,4` with all three goals' finds in `MACHINES_STORY_SALVAGE` and `MACHINES_SCREENSHOT_STORY=2298,1250,-84`
starts it at once; `MACHINES_SCREENSHOT_AFTER` is then about the film's own seconds (`MACHINES_CUTSCENE_STILLS` hangs on
open ground).
Act 2 (`MACHINES_STORY=akt2`, or `akt2,1` for the hull section's break, `akt2,2` for the squad back at the pod) is played
on act 1's ground: `StoryOptions.ScenarioOf(akt2)` is `akt1` (the scenario, which `MatchRequest.ForStory` loads) and
`PlanetOf` is wrackoede, so nothing of the map is copied. Its sim is `Act2.cs` and `Act2.Hull.cs`; the view's
`Game.StoryAct1.cs` runs for both chapters on the crash planet (`StoryOptions.OnCrashPlanet`: the pod, its console and
hangar, the camp, the mast) and calls `Game.StoryAct2.cs` for the act's own. `SetUp` holds the hour at `Act2.Morning` (the
sun some 14 degrees up), sets the pod's power, hangar and console as act 1 left them, the three goals' flags (so the camp
stands at stage 3), both Grunts on Grunt 2 with a kept light weapon each, and the flag `StoryMarks.Daylight`: by day,
outside the sneaking, the ship's seekers see the trio as machines see each other (lit, their full scanner's reach;
`GameWorld.StoryPerceives`), or the survivors would be blind by day. Give a chapter after the prologue what act 1 keeps for
pictures, e.g. `MACHINES_STORY_SALVAGE=weapon:BOLTER@grave_bolter_a,weapon:BOLTER@grave_bolter_b,lore:graveyard_fragment,lore:mast_core4,blueprint:dozer1`;
a recruit kept is `recruit:<kind>@<clamp>` (`recruit:grunt2@hull_clamp_c`), one destroyed `lost:<clamp>`.
The hull section (`Act2.Hull`, 1872,1844, its outer walls 1844..1900 by 1828..1860) lies where the plan has `HULL`;
`wrackoede.py` levels the ground under it (`HULL_BOX`, then regenerate the planet). In the sim it is a ring of invisible
`hull_wall` artefacts, one per 4 m cell (`Act2.Walls`: a shot or a look is stopped by an artefact's square box round its
middle, as wide as its farthest corner, so one long wall artefact would block everything tens of metres either side),
open only at the 16 m break in the west. The view builds it in code (`Game.StoryAct2.cs`, no model file): the shell is an
outline extruded along the hull (flanks bulging above machine height, a ridge on the back), rolled 3 degrees, in the
mothership's own red panels (a strip of `mothership_wreck_basecolor-8k.jpg` and its normal map, tiled mirrored in metres by
the shader `HullShader`, with sand, grime and soot), its torn west face burnt black with frames, stringers and deck slabs
sticking out; inside, the bay of the prologue's deck kit (floor plates and grates, walls, a ceiling at 8 m), four `clamp`s
with a `clamp_terminal` each and a status lamp (amber blinking: waiting, fast while being updated; dark: freed; red:
updated), the `core_console` with the blueprint blinking blue, red emergency lamps that stutter, a `ReflectionProbe` that
sets the bay's own dim red ambient light (the sky's would light it as outdoors), a dust `FogVolume`, sand blown in at the
break and a torn cable throwing sparks. Reaching the break (within 20 m of `Act2.BreakOutside`) is checkpoint 1. Each clamp
is a hack target registered at its terminal (`HackDesk.Registered`, a Grunt's board); `MACHINES_HACK_SCRIPT=hull_clamp_a`
(with `MACHINES_STORY=akt2,1`) plays one for pictures, and the field HUD prompts "Hack the clamp". Hacked, its machine
(hanging inert of the ship's race: `StoryInert` covers `StorySquad.Hanging`, nothing fires at it or hurts it) is withdrawn
and a recruit of the trio's race set down in its place (`GameWorld.AddRecruit`), kept as `recruit:<kind>@<clamp>`. The
squad (`StorySquad`, in the checksum once it holds anything; `GameWorld.StorySquad.cs`) thinks every half second: a
recruit follows in a line (each the one before it; the first behind the one of the trio's Grunts that follows the Locator
and is furthest from it within 45 m, else behind the Locator itself, so it does not want the spot the nearer Grunt keeps
to) at DefCon Low and fights what it meets within 45 m of the Locator. Following, a recruit flows along as the Grunts do
(`StoryFollow`, its way planned again every quarter second while it rolls) and sprints once it is 8 m beyond its place in
the line until it is within 2 m of it (`Recruit.KeepUp`, 1.3 times the Locator's top speed as a share of its own, through
`GameWorld.StoryPace`). After the prologue the computer's Grunt following the Locator sprints without heating its drive
and turns at twice its rate while it catches up (`StoryDrive.CatchUpTurn`), and one still turning on the spot to a way its
place has left by 12 m takes the way to where that is now, once a second at most. A rolling follower keeps the way it is
on where the new one begins more than a sharp corner off its heading (it turns at its way's end if it still must): on the
planet's 4 m grid a way begins at the middle of the follower's cell wherever the straight line on is not free, and on the
ridge before the radio mast that middle lay behind a Grunt at speed, which stopped, turned right round for it, was given
the straight way again, turned back and stopped at the same place, for good. The prologue keeps its drives and follow as
they were. Act 1's old Grunts are set down sturdier than the plain Grunt 1 (`Act1.Harden`: 54 hit points and
45 armour) and mend themselves, 2 % of their hit points a second once nothing has hurt them for 8 s
(`Recruit.SelfMend`, `GameWorld.SquadMendAfter`); act 2's recruits from the clamps are plain machines as before.
One that mends itself also gives way when badly hurt (`Recruit.FallingBack`): below 55 % of its hit points and armour
together (`SquadFallBackBelow`) it sprints 12 m behind the nearest of the trio's Grunts within the leash, on the side
away from the nearest enemy (`SquadFallBackBehind`; behind the Locator when no Grunt is near), stands its ground there
at DefCon High, which only shoots what it can from where it stands, and charges again from 80 % (`SquadFightAgainFrom`).
Alone against two roamers it comes through in 8 of 8 seeds that way (7 of 8 before), four of them in 32 of 32.
Told to wait it holds where it stood; told to attack it goes for the target and follows again once it has
fallen; a fight through the hull's wall goes round by the break (`Act2.WallBetween`). The orders are the Grunts'
`StoryOrderCommand` (Z follow and V wait reach the recruits too, a distraction stays the Grunts') and the new
`CompanionOrder.Attack` with its `Target`, on the story's key T (`KeyMap.Act.SquadStrike`, "Squad: attack my target", only
with a squad; the orders' tab shows it then); the HUD draws the squad's plate beside the Grunts' (`StoryHud.Squad.cs`). A
recruit destroyed is lost: off the squad, `lost:<clamp>` kept in its place (cues `lost <find>` and `kept <find>`, which the
host's save follows: `StoryProgress.RemoveSalvaged`). With a recruit (freed now or kept) and a clamp still holding its
machine, `Act2.TeamAfter` (4 s) later the survivors' team (`Act2.Team`, role `survivors`) is set down 120 m north-east of
the hull and drives to the nearest clamp still holding its machine (`TeamThink`); one standing within 6 m of it for
`Act2.UpdateSeconds` (5) updates it (cue `updated <clamp>`): its machine turns the ship's, armed (role `updated`), and is
lost as a recruit. The factory's blueprint is the spot `hull_blueprint` at the console (`MACHINES_SCREENSHOT_STORY_USE=hull_blueprint`
takes it for pictures), kept as `blueprint:factory1` (cue `blueprint factory1`, "Blueprint found: Factory"). With it kept
and no clamp holding its machine, the objective is "Back to the pod with the squad"; the Locator within 26 m of the pod's
door with every recruit within 40 m of it is checkpoint 2, where section 2, "Brückenkopf", begins (`Act2.Base.cs`,
`StoryBase`, the view in `Game.StoryAct2.Base.cs`, `Act2BaseTests`). Its state is `run.Base` and what stands is kept as
finds (`base:dozer`, `base:<site>`, the fabricator's Grunts as `recruit:grunt1@fab_<n>`). Spots: `fab_dozer` and
`fab_grunt` at `Act2.Fabricator` in the pod, `site_<name>` at each of `Act2.Sites`' posts, `watch` at the pod's door;
a beat every half second (`BaseThink`) offers them, drives the Dozer and runs the night's raid (role `raid`, cues
`dozer out`, `site ordered|building|built <name>`, `act2 dusk`, `raid wave <n>`, `act2 held`). The watch kept is
checkpoint 3 (the held hour runs to `Act2.Night`; `StoryMarks.Daylight` stays set, the fight is an open one), the
morning after the raid checkpoint 4. For pictures: `MACHINES_STORY=akt2,2` or `,3` with
`MACHINES_STORY_SALVAGE=blueprint:dozer1,blueprint:factory1,base:dozer,base:wall_n,base:light_ne,...` and
`MACHINES_SCREENSHOT_STORY=x,y,angle,ahead`. `Act2.StageEnd` (6 s) after checkpoint 4 the act ends as won. Section 3 is
not built yet: `StoryFilm.Of(akt2)` has no film, its card says "Act 2: to be continued", and `FollowStoryEnd` notes the
chapter reached at checkpoint 4 instead of done (`StoryProgress.ToBeContinued`), so Continue goes on from there (and,
until section 3 exists, ends again after those six seconds). Act 1's card leads on into act 2 (`StoryProgress.Chapters`
has `akt2`; "Act 2 follows: Continue on the Story page."). A chapter lost goes on from its checkpoint with what the story
kept since the match began (`Game.FromCheckpoint` passes the run's salvage, not the options' first), so a recruit freed or
lost before the Locator fell counts. No `NetJson.Protocol` change: the story relay offers the prologue only.

Played alone, the story has saved games that restore the exact state (`Game.StorySave.cs`). `WorldState` (sim) writes the
whole `GameWorld` by reflection, all but what it was built from (`Anchors`: data, planet, options, script) and fields
marked `[Kept]`; it is loaded into a world freshly built from the same match, and the checksum must agree. A new field
of the sim is saved without doing anything; one that only the view or a cache needs may be `[Kept]`. `Replay` carries it
(`State`, with the `StoryProgress` in `Story`) in an ordinary `.msave`. A state that does not fit this version
(`StateMismatchException`) goes on from the checkpoint it had reached. The view is told nothing: what it shows must be
worked out from the world, or put right in `ShowPutBack`. The game saves by itself to `saves/Story Autosave.msave` (the
one before: `Story Autosave 2`); `StoryProgress.LastSave` names the one Continue loads. For checks:
`MACHINES_AUTOSAVE=<seconds>` saves that often, also while pictures are taken, and `MACHINES_SAVED=<file>` loads one.
What the trio wears goes from level to level in `StoryOptions.Outfits` (`StoryParts.Dress`).
Each save of the game's own is said for a moment in the top right corner (`StoryHud.Saved`). A level is built anew on the
way between act 1 and the bunker or tomb; what act 1 keeps of itself goes along as marks in `StoryRun.Salvage` with no
cue, so they are no finds of `StoryProgress.Salvaged` (`Act1.Beaten.cs`): `beaten:<role>#<n>` for each roamer and stern
guard gone (set down that many fewer), and `act1:rim` once the way's top was reached (`Then.Travel` brings the trio up
at checkpoint 4, still before the way out it came by).
The quest log (`StoryLog`, drawn by `StoryHud.Log.cs`) names only the main task's next step and a side goal or step
once the trio has come upon it (silent `seen:<name>` marks, `Act1.Seen.cs`); the rules are the skill
`.claude/skills/quest-log`. `MACHINES_STORY_LOG=1` opens the log at the start, for pictures (with
`MACHINES_STORY_SALVAGE=seen:graveyard,...` for what was come upon).
The prologue's section 2 (the Thresher) has two switches of its own, with `MACHINES_STORY=prolog,<checkpoint>` and
`MACHINES_MAP=prolog`. `MACHINES_STORY_STOMP_TEST=1` (offline) puts L-7 in the niche off deck A (`=x,y` elsewhere), its
lamp off, unseen and unhurt, while the Thresher walks his round past it, and prints a line for each plant of his feet: the
gap since the last, distance, the walls and grates between, gain, the shares of the near, middle and far families and whether the sub came with it
(see `Game.StoryStealth.cs`, `StorySounds.Thresher.cs`). With `MACHINES_STORY_DRIVE`, `MACHINES_STORY_DRIVE_STEALTH=caught`
tells the Grunts to wait on deck A's lane once, so one goes down and is put together again, and `=die` walks L-7 into his
light with its lamp on until it is lost, then says how far he is after the restart; without it the driver fails the run
when he is sure of L-7 (see `StoryDriver.Stealth.cs`).
The driver's clocks (a leg's allowance, "no headway") count real seconds, the world game seconds, so the driver draws
without waiting for the screen, at sixty frames a second: with the screen off or the window covered, a window that waits
for it draws two or three frames a second, the world runs at half pace and slower, and legs look stuck that are not.
While it waits it says every half minute who stands where (`story drive: waiting for <what> at <s> s: ...`).
The driver plays act 1 too: `MACHINES_MAP=akt1 MACHINES_STORY=akt1[,<checkpoint>] MACHINES_STORY_DRIVE=<folder>`
(`StoryDriver.Act1.cs`; the whole act takes half an hour, from checkpoint 3, the morning, some 25 minutes, from 4 five). By night it puts Bob
together, takes the six cells from the debris while it keeps off the nearest of the night watch (it plans its way round
it and waits where one stands by a cell), puts them in at the pod's back, calls both Grunts into the pod and opens the hangar at the console;
in the hangar it clicks each Grunt onto the Grunt 2 chassis through the page's own cards (`hangar: Ike on grunt2`) and
waits for the morning. By day it takes the graveyard's cores, fragment and computer, hacks the radio mast, mends and wakes
the workshop's old Grunts while the BMUs last (with too few for the first it hunts a roamer), goes down the way into the crater, takes the
blueprint, holds by the console through the download, takes the field's other finds and drives up to the rim's view; then
the card and the story page as after the prologue. It reads each next step from the act's flags, field spots, hacks and
beats, so it starts from any checkpoint (from 4, the rim, it goes down the way at once). Its way is the planet's own grid (760 by 760 cells, searched whole, replanned
every eight seconds on a long leg). The Locator is no fighter (36 hit points, nothing mends it but the pod): in a fight
it keeps some metres behind the one of its squad nearest the foe and shoots from there, waits for a squad that fell more
than 45 m behind, takes a guard that has not seen the trio for a foe only within its own guns' reach, drives over wrecks for their BMUs, and under half its hit points holds the key of the way back and
stands in the powered pod until it is whole. Its lines: `beat <name> at <s> s (BMU n, recruits m)` once for each beat,
`on '<leg>' at <s> s: L-7 at x,y with hp/max, N m to go` every half minute of a long way, `fight at`, `fighting at`
(every twenty seconds) and `fight over at` with the squad's distances and who is left, `hurt (...): back to the pod` and
`mended in the pod to ...`, `at <spot> (d m) Use takes <other> first` where Use offers something else than the spot it
stands at, and `down the way at ... recruits m` at the crater. The run writes the checkout's own `saves/story.json` as a
played act does (salvage, recruits woken and lost): put a copy back afterwards if the save matters.
The story's thread on what L-7 knows (docs/STORY.md, "Was der Locator weiß") is told by inner lines that are text only so
far (subtitles, no voice: `tools/voice/lines.json` marks them "text only, not voiced yet"). Prologue: `why_grunts` at the
boot's end, `names` at the first Grunt's terminal, `why` once both are awake, `key` on the core's third board and `burned`
eight seconds into the flight (`Prologue.cs`); the ship calls the Löscher 15.5 s into the alarm (`Prologue.EraserCall`).
He hangs switched off in `Prologue.EraserClamp` (clampA_s4, across the lane from the empty bay n4 the Locator leaves the
lane by), a Widow under the role `Prologue.EraserRole`, painted dark by `Game.StoryEraser.cs` and with red eyes
(`Game.StoryEyes.cs`); within `EraserReach` the HUD knows him (`eraser_seen`). The rows' machines hang fast (`Rows` in
`Prologue.Section2.cs`): the director holds them, so none makes way for a Grunt, and the grid has their footprints, so a
way is planned round an occupied bay. The bays the trio crosses by are empty: n2, n4, n6 and n7 on deck A, B4 to B6 on deck
B. Before, the Grunts squeezed through n6 and n7 past the machines hanging there and shoved them out of their clamps; one
machine more aboard shifted the ticks the senses look on (`Alert.NextLook` goes by the id) and Ike stuck behind the Grunt 3
shoved into the Graben (`CompanionStealthTests`). A hack's panel can carry a note under its
title (`HackNotes.Of` in `HackBoard.cs`): the core's goal, Ike's "Update pending: 0 %" and Bob's "Update broken off at 12 %"
(`Prologue.BobUpdate`). The armoury's stash marks the electric charge alone (`StoryDirector.Armoury.cs`). Act 1: the first
night's remarks and the morning's plan are beats in `Act1.cs` (`came_to`, `bob_up`, `why_cells`, `storm_remark`,
`power`, `hangar`, `fitted`, `plan`); the mast's bar is followed by the line that the decryption stands
halted (`StoryHud.Restore(percent, halted)`), and the finale shows the bar again at `Act1.CoreRestoreRim` for everyone,
with `A1_L7_RIM` for who hacked the mast and `A1_L7_RIM_FIRST` for who did not; act 2's morning likewise says
`A2_L7_RADIO` or `A2_L7_SEEN`.

The interiors of the acts after the prologue are decks too (`data/planets/<chapter>/<chapter>.deck`; docs/MAPS.md lists
them): greyboxes without a script yet. `node tools/deck/build.mjs tools/deck/plans/<chapter>.plan` builds a deck from its
room plan (one line a room, door, marker; the plan language is at the top of `build.mjs`), and
`node tools/deck/deck.mjs data/planets/<chapter>/<chapter>.deck` writes its greybox, scenario, picture and reach report as
for the prologue. `MACHINES_STORY=<chapter>` starts one to walk it: the trio at its spawns, and every door open, since a
chapter without a script has nobody to open them (`StoryScripts.SetUp`). With it,
`MACHINES_DECK_MAP=<file.png>,x0,y0,x1,y1[,pixels per metre[,cut]]` saves the game's own view straight down on that part
of the deck and quits (`Game.DeckMap.cs`), 6 s into the match or `MACHINES_DECK_MAP_AFTER=<seconds>` into it; with the sight test
(`MACHINES_STORY_SIGHT_TEST`), `MACHINES_STORY_SIGHT_THRESHER=x,y[,angle]` stands the Thresher at a place instead of sending him on his
round, to see from above how he fits there; in an unattended run add `MACHINES_SCREENSHOT=<file>` with
`MACHINES_SCREENSHOT_AFTER=40`, which takes the loading screen's key press. `GreyboxDeckTests` loads every such deck as
a chapter.

Decks hang together by their exits (`StoryExits`): a zone tagged `to=<chapter>` leads there, with `at=<entry>` to the
markers `arrive_<entry>_l7`, `_ike` and `_bob` instead of that deck's spawns. While the run's mark `exits_open` is set (a
chapter without a script has it from its start), the Locator stepping into one ends the chapter as
`StoryEnding.Left` with `StoryRun.Exit`, and the game starts the next behind the loading screen (`Game.FollowStoryExit`;
alone only, and the player's progress is not touched). `MACHINES_STORY=<chapter>,at=<entry>` starts at a way in;
`MACHINES_SCREENSHOT_STORY=x,y` on an exit walks the change in an unattended run (it does not move the trio on the deck
come into). So far act 2's decks are joined (docs/MAPS.md has the table). Each deck has its own light in
`data/planets/<chapter>/<chapter>.look` (`DeckLook.cs` has the format: ambient, haze and its glow, fog, the far dark,
lamp and emergency colours); it is the view's alone, and a deck without the file has the prologue ship's.

The story's maps outdoors are scenarios on planets of the original (`data/maps/story.txt` lists them: scenario, planet,
title; so far the six planets of act 4). `MACHINES_MISSION=<scenario>[,<planet>]` plays one as a mission: its races as its
RACES_DEFAULT has them, its own script deciding it (`MatchRequest.ForMission`; nothing goes into the campaign's progress).
Each is built from a plan: `node tools/maps/build.mjs tools/maps/plans/<map>.plan` writes `data/maps/<map>.scn`, the other
sides' AI scripts (`data/maps/<map>-<race>.spl`; `GameData.LoadAiScript` looks there before the original's) and the map
from above (`docs/story/maps/<map>.png`). It reads the ground from the game copy (`classic/planets`), so it runs only
where that is. Change the plan and build again, not the scenario. `node tools/maps/ground.mjs <planet> <out.png>
[scenario]` draws a planet's ground to plan on. StoryMapTests loads every map, checks that its places are reached and
that its script decides it as its plan says. The story itself (hero, sight, companions) runs on decks only so far.

| Control | Does |
| --- | --- |
| Left click / drag | Select (Ctrl or Shift adds; Ctrl and a click takes one out); with a command in hand, its target |
| Right click | Move; attack an enemy; build an unfinished site, repair a damaged building or capture an enemy one (constructors); heal a damaged machine (administrators with superchargers); haul from a mine (transporters); enter a lab (technicians), a garrison or one of your APCs; locate (locators) |
| Buttons (machines selected) | Recycle at the nearest smelter or pod; self-destruct (or cancel it); deconstruct a building (constructors); deploy an APC's passengers at a point |
| Buttons (pod or nuclear silo selected) | Fire the ion cannon or launch the missile once charged, then left click the target |
| Ctrl + right click | Attack-move |
| Shift + a target | More points or targets, one after the other |
| Build buttons (constructors selected) | Place a building: R rotates, right click cancels, Shift keeps placing |
| Factory / lab selected | Buttons to build machines or start research; the button top right of its picture selects the machines inside (technicians), as the original's did |
| W A S D, edges, Q / E, wheel | Pan, rotate, zoom |
| F | Drive the selected machine in first person: W/S drive, Q/E turn, A/D step sideways where the machine can, else turn (always turn with the options' classic keys), the mouse looks and the machine follows, left mouse fires |
| Ctrl+S, P, Esc | Stop, pause (not online), give up what is in hand or open the menus |
| F10 | The menus: continue, briefing, save, load, options, or leave the match (the replay is saved) |
| The commands' letters | C construct, R repair, U capture, L locate, G refill, T transport, K pick up, Y scavenge, J treachery, H heal, I ion cannon, N nuke, O camouflage, M move, Shift+M lay mines |
| Shift+A / Shift+S, Alt+A / Alt+S | Select all machines or buildings (Ctrl keeps the selection), look at the next |
| Shift+Z / Shift+X | Select what is on screen of the machines or buildings |
| Ctrl+F5 to F8, F5 to F8 | Keep the camera's place, go back to it; Shift+H the start, Ctrl+Shift+H the last place |
| Backspace, Ctrl+Shift+Backspace | Cancel what is marked in a queue (a click marks); self-destruct |
| Space, 0 and 2 on the pad, right double click | In first person: fire; back to the ground or zenith camera; leave |
| M | In first and third person: the mouse look off and on again (the options' Mouse look, kept as last used); off, the cursor is free and the keys turn the view and the machine follows |

These are the first keys; **Change keys** in the options moves them. **Classic Mouse** in the options gives every order
with the left button as the original did, a short right click deselects and a right drag moves the camera. **Classic Keys**
puts the original's layout on: the arrows, Delete, End, Page Up and Page Down move the camera, and S A D Q E P F W are commands
as well.

### The story props' textures and the graphics memory

Godot takes the textures of `game/assets/story/props/*.glb` out of the models as it imports them, beside them and never
committed. They are imported compressed for the graphics card (BC7, `[importer_defaults]` in `project.godot`): all of
them take 1.3 GB there, uncompressed 5.4 GB, and the prologue's warm-up, which loads every prop, then fails on a card
with 6 GB (thousands of `Couldn't create Vulkan image ... VkResult error -2` at about 56 % of the loading bar). The
first import takes some 13 minutes for it. The default only counts for textures not imported before, so a checkout from
before 2026-12-16 has to be switched once, in Git Bash, and imported again (`godot --headless --path game --import`):

    sed -i 's/^compress\/mode=0/compress\/mode=2/; s/^compress\/high_quality=false/compress\/high_quality=true/' game/assets/story/props/*.jpg.import

## Wired

**Wired** (Deutsch: *Überlebensmodus*) under Single Player in the main menu is a survival mode for one player, and the remake's own addition:
the original has nothing like it. You make a hero in the hangar from a chassis, weapons, modules and abilities with 150 BMUs
(110 on Hard, 80 on Hardcore), choose an arena and a difficulty, and drive that hero in first person to keep your pod alive
against endless waves. Destroyed machines leave wrecks full of BMUs to drive over. Between waves the pod's hangar buys, sells,
swaps and upgrades, every fifth wave is a boss, and a boss pays with one of three chips. A run ends when the pod falls or the
hero has no spare body left (2 on Normal, 1 on Hard, none on Hardcore).

| Control | Does |
| --- | --- |
| Left, right and wheel click | Fire the left, right and top weapon; held ones fire together; a lone gun fires by left too |
| W A S D, Q / E, mouse | Drive, turn and look, as in first person everywhere |
| Space | Dash |
| G, H | The two abilities |
| J | The chassis' special: anchor, rally, mine, towers, locate |
| I | The hangar, at the pod between waves |
| F | Back into the hero, whatever is selected; while driving, first or third person (as the mouse wheel) |
| Z, X, V, T | The squad: follow, attack my target, hold, back to the pod |

**Keys of Wired** in the options moves all of these, and a trigger may lie on a key or a mouse button. **Mouse button per
weapon** in the options gives every other match the same triggers in first person (`weapon_buttons=on`; off at first, where
the left button and Tab stay as in the original, and always on in a run).

With the Modern layout your gun follows the view at its turret rate (a hull-only machine's hull at its own turn rate): the
sight shows where the gun points, the dot where you look; rounds go where the gun points. A held trigger waits for the gun,
a click fires at once (option 'Fire waits for the gun').

A hero without an upper body (Grunt 1, Ballista, Gorilla, Boss, Titan, the spies and locators ...) turns on the spot as a
whole, but its guns angle within each weapon's own DEVIATION_ANGLES, as the original's first person let them (Bolter 30
degrees, Plasma Rifle 15, 10 for a weapon that names none): while the view lies within the narrowest arc the hull stays put
and the rounds go where you look; past it the hull turns until the view is back inside, and the brackets either side of the
dot mark the arc's edges. Q and E still turn the hull itself. Recordings from before (protocol 15 and earlier, and the story branch's 16) play without the arcs. A story's heroes have none: L-7 and the Grunts drive as the original's first person did, the hull following the view.

Runs and battles are seen from behind and above the hero by default (third person, as in a tank game; **Hero view** and
**Camera distance** in the options, `hero_view=first|third`, `chase_distance=0.7-1.5`): F or the mouse wheel switches, and
the wheel steps the camera nearer or further. The camera keeps behind the hero on the line of the view, so the crosshair
still means exactly where the hero aims; it stands over the hero's top by at least 0.15 of its arm, so a foe beyond a tall hero is seen over its back, and buildings and hills bring it closer (the pivot coming down with it, the camera tipping down when a hill lifts it, so the hero stays in the picture). A red cross
marks where a hill stops the gun's line short of the dot. With the Classic
layout, and inside buildings, it is first person. A skirmish's (or any other match's) first person has the same view from
behind with the Modern layout, as the option says: there the mouse wheel alone switches and steps it, since F leaves first
person. A story's prologue and first act are played from the faceplate alone, whatever the option says (F is Hack / use there, the wheel does nothing): the story lets its hero out later, when L-7 finds a small flying machine (the one switch `StoryMarks.ThirdPerson`, set by nothing yet). `MACHINES_WIRED_SCENE=<folder>,chase` pictures a row of chassis from
behind (Game.ChaseScene.cs).

The hangar's tree holds the original's chassis and Wired's own, each of these with something of its own: Sarge's third slot,
Old Iron's ram plough, the Thresher's heavy slot, the Harvester's harvest, the Widow's lurk, the Colossus' anchor (J), the
Hornet's afterburner and the Marshal's larger squad with its rally (J). Three lines come with their J: the constructors
Dozer, Builder, Behemoth and Titan raise the original's gun towers within 30 m, paid at the original's prices and built by
the hero itself (J takes them up, the wheel chooses, the left button places or pulls down); the spies Spy 3, Spy 5 and
Phantom lay mines, and the Phantom hides from enemies more than 25 m off once it has held its fire for 3 s; the locators,
the crab (Geo Locator 1, a start chassis beside Grunt 1) and the glider (Geo Locator 3, the first flyer, from wave 5), send
a pulse that locates every enemy in scanner reach for 10 s, in brackets on the screen and taking a fifth more damage. A
medium slot carries up to two of the same weapon and a heavy slot up to three: such a battery is one gun that fires two or
three times as often, each copy bought, carried and powered in full. A weapon dropped on its own kind joins the battery,
with Shift it replaces it, and the card's +1 buys one more.

The end of a run shows the score, the waves, the kills, the hero as it stood, the records of that arena and difficulty, what
was opened and what is next, with **Again**, **Hangar** and **Menu**. The score is the value of the machines destroyed, 150
for a wave, 500 for a boss and half of the BMUs earned, times 1.5 on Hard and 2 on Hardcore. What a run opens is a choice and
never a stronger hero: start chassis from wave 10 (Reaper, Overseer with a squad of three) to 30 (Gorilla), chips by
milestones, the third and fourth arena at wave 10 and 20, and Hardcore at wave 15 on Hard. All that is kept in
`user://wired.json`. A run is saved and recorded like any match, and its recording plays back whatever the profile holds.

### Arena

Arena is three against three on two lanes, played in third or first person: towers, a gate per lane and a core on each side,
troops marching every 30 seconds, two points and a boss in the middle. Everyone starts at level 1 with two bolters on one of
six machines and buys the rest during the match; nothing touches any account. In the code it is a Battle whose
`BattleOptions.Arena` is set: rules in `GameWorld.Arena.cs` and `GameWorld.ArenaTroops.cs`, numbers in
`Survival/ArenaCatalogue.cs`, bots in `BattleBot.Arena.cs`, a map's places in `data/maps/<scenario>.arena.json`. Rules and
decisions: `renders/concepts/arena/spec.md`, `log.md` and `map-format.md`.

- `dotnet run -c Release --project tools/arena-bench -- play arena 48 [Easy|Hard]` plays that many matches of bots and sums up
  length, sides and machines; `check <scenario>` measures a map's ways, `log <scenario> <seed>` tells one match.
- `MACHINES_ARENA=arena[,machine=<chassis>][,bots=easy|normal|hard][,colour=<race>][,watch]` starts an arena without the menus;
  with `watch` a bot plays the seat too.
- `MACHINES_ARENA_DRIVE=<folder>[,...]` goes through the menus and plays a match by keys and mouse, with pictures
  (`ArenaDriver.cs` lists the options). `MACHINES_MP=host,<relay>,arena=arena,players=<n>` opens an arena room, and
  `tools/net-bots` fills its seats with clients.

## Multiplayer

One player opens **Multiplayer** and presses **Host**: the game runs the relay on port 7777 and shows the
addresses the others connect to, with **Copy address** for the one to give. The others type that address and
**Connect**. Over the internet, **Open the port on the router** (on by default) asks the router by UPnP to
forward TCP 7777 on its public IPv4 address and to let it in to this computer's IPv6 address, and takes both
back when the game ends; where the router will not, or the provider shares one IPv4 address among many, the
page says why, and the host forwards the port by hand, plays over IPv6 (`[address]:7777`) or everyone joins a
VPN such as Tailscale. A dedicated relay runs with

```bash
dotnet run --project server/Machines.Relay -- --port 7777
```

The name typed under **Multiplayer** is kept for the next session (`name` under `[multiplayer]` in the game's
`user://settings.cfg`), and once connected the page shows the relay's version.

### The relay online

The public relay is the same `server/Machines.Relay`, reached over WebSocket: players type its web address
(`wss://…`, or the `https://…` Cloud Run shows) where they would type host:port, and the game takes WebSocket for a web
address and TCP for anything else. Beside the TCP port the relay serves HTTP on the port of the `PORT` environment
variable (Cloud Run sets it) or of `--http-port`: `GET /health` answers
`{"status":"ok","version":"1.0","protocol":17,"rooms":0,"players":0}`, and `/ws` takes the games' WebSockets into the
same rooms as TCP. It logs to standard output.

A dropped line costs the match nothing. A game asks the relay for a session as it connects; both sides count their
messages and keep what the other has not yet acknowledged, and a game whose socket breaks connects again by itself and
carries on where it stood, nothing lost and nothing twice (meanwhile its player sees "Reconnecting to the relay…" and
the others wait for its turns). Some 45 to 50 minutes after connecting a game moves to a new socket on its own, before
Cloud Run ends the old one at its 60-minute request timeout. A line that stays down for a minute ends as leaving does:
the AI takes the race over, and the player can rejoin by name. A game that closes on purpose says goodbye, so nobody
waits for it. The same holds over TCP.

On this computer, with a game connecting to `ws://localhost:8080` (or `127.0.0.1:7777` over TCP):

```bash
dotnet run --project server/Machines.Relay -- --port 7777 --http-port 8080
curl http://localhost:8080/health
```

In Docker, built from the repository's root (only the projects the relay is made of go in, see
`server/Machines.Relay/Dockerfile.dockerignore`):

```bash
docker build -f server/Machines.Relay/Dockerfile -t machines-relay .
docker run --rm -p 8080:8080 -p 7777:7777 machines-relay
```

On Google Cloud Run, `server/Machines.Relay/deploy-cloudrun.sh <project-id>` has Cloud Build build that image from the
relay's projects as committed (only they are uploaded, about 2 MB), keeps it in Artifact Registry and deploys the service `machines-relay` in `europe-west3` (Frankfurt): one instance at most, since the rooms
live in its memory; none while nobody plays (the first game after a pause waits a few seconds for it to start, and the
page says "Server is waking up…"); a request timeout of 3600 seconds, session affinity, up to 1000 connections, one CPU
and 1 GiB (the logs of running matches), open to everyone. At the end it prints the address for the game. Once, before the first deploy:

1. Create a project in the Google Cloud console (console.cloud.google.com) and note its project id; link a billing
   account to it. Cloud Run bills only while a match runs, and its monthly free allowance should cover a start (check
   the current terms).
2. Set a budget alert on that billing account (Billing, Budgets & alerts, Create budget), for example 5 euros a month
   with alerts at 50, 90 and 100 percent.
3. Install the Google Cloud CLI and sign in with `gcloud auth login`. Docker is not needed (`--local-docker` builds
   with it all the same); in Git Bash the script points gcloud at the Python that comes with the Cloud SDK.
4. Run `server/Machines.Relay/deploy-cloudrun.sh <project-id>` (in Git Bash on Windows). It turns on Cloud Run,
   Cloud Build, Artifact Registry and Secret Manager for the project, and running it again deploys a new version.
5. Give the game the address it printed (`wss://machines-relay-….run.app`): as `NetLink.PublicRelay` in
   `game/scripts/NetLink.cs` for every build, as `public_relay` under `[multiplayer]` in `user://settings.cfg` for one
   computer, or as `MACHINES_RELAY=<address>` for one run. The RELAY field then starts with it.

Later phases give the relay an admin secret (the matchmaker opens rooms with it) and a key for join tokens. They live in
Secret Manager as `machines-relay-admin` and `machines-relay-token-key` (`gcloud secrets create <name> --data-file=-`),
the service's account needs `roles/secretmanager.secretAccessor` on them, and `--with-secrets` hands them to the service.

For automated checks, `MACHINES_MP=host,<address>` (or `serve` to host the relay in the game, `join` to join
the first room) drives the lobby, and `MACHINES_CHECKSUM_AT=<tick>` prints the world checksum at that tick.
`MACHINES_REPLAY=<file.mreplay>` watches a replay. `MACHINES_HUD_PREVIEW=beside|under|foot[,demo]` shows Wired's abilities, thrusters and special right of the weapons' panels or in a row under them instead of in the bar at the foot (a preview for the play test's G-05, `WiredHud.DrawFoot`; `demo` gives a hero without any two abilities and the thrusters to show). `MACHINES_WIRED_DRIVE=<folder>[,<option>...]` plays a whole Wired run
from the main menu with the real keys and mouse, logging the world's checksum every 100 ticks, and over a replay prints the
same lines for comparison (options in `game/scripts/WiredDriver.cs`).

## Releases

Since 0.9.3 the download is only the game: one archive per system and variant, which players extract and start with
CD 1 in a drive. The game downloads its assets itself, sealed, from Cloudflare R2 at its first start and after updates,
and opens them with the CD (`game/scripts/AssetDownload.cs`). Nothing of the original game is in the archive, in the
repository or in CI.

GitHub Actions (`.github/workflows/build.yml`) runs the tests on every push and pull request and builds the standard
variant's archives for Windows and Linux (the Linux one is exported on the same Windows runner; the 4.8 .NET templates'
`windows_*` and `linux_*`). A tag such as `v0.9.3`, or a run started by hand with a version, puts them on R2 with
`tools/release/publish-game.sh standard <version>` and creates the GitHub release with `tools/release/NOTES.md` as its
text and no files (the website offers the archives from R2). Publishing needs the repository **secrets**
`R2_ACCESS_KEY_ID` and `R2_SECRET_ACCESS_KEY` and the **variables** `R2_ACCOUNT_ID`, `R2_BUCKET` and `R2_PUBLIC_URL` (secrets of these names work as well);
without them (a fork) the job says so in a notice and the archives stay the run's artifacts. The classic exporter is
still built there as an artifact for developers' own imports (`tools/classic-export/run.sh`); no release carries it.

The standard download has no story for now (since 0.9.2): a build whose `variant.txt` says `standard` closes
`StoryGate` and with it the Story button, the lobby's story rooms, the story's keys page and its rows in the options.
Up to 0.9.3 the export preset's feature `no_story` (`custom_features` in `game/export_presets.cfg`) did it, and it still
closes the story where a preset carries it; since the story came into main the preset has none, so the variant decides
(0.9.4). The experimental download and a run from the editor or the checkout keep the story. `MACHINES_STORY=1` opens
it in a released build, `MACHINES_STORY=0` closes it anywhere. To release the story in the standard download, take the
variant's check out of `StoryGate`.

### Two variants: standard and experimental (for players who own the CD)

- **standard**, built from main (no story and no proving grounds: its `variant.txt` closes `StoryGate` and `TestGate`): all of `classic/` but the HD models
  (`classic/built`, `classic/meshy`), so the Classic and Overhauled looks with the upscaled originals; much smaller.
- **experimental**, built from the story branch: everything, the HD models too, and the story. Without
  `classic/built` and `classic/meshy` no look offers the HD models (`GraphicsSettings.HdSetThere`), and a machine without
  an HD model shows its overhauled one in any case.

A packaged build names its variant in `variant.txt` beside the program, which `build-windows.sh` and `build-linux.sh`
write (their third argument, by default `standard` where the export preset has `no_story`, else `experimental`; CI
passes `standard`). A
file rather than an export feature, so that one export preset and one set of scripts serve both branches, and a
build without it (the editor, a checkout, a plain export) simply has no download and no CD gate.

**The asset pack** (`game/scripts/AssetPack.cs`) has two parts, each a folder with its manifest:
`build/asset-pack/<variant>/classic` (all of `classic/` the variant carries, opened into `classic/`) and
`build/asset-pack/original` (the original's own files the running game reads, `AssetPack.OriginalNeeded`: its
textures, interface pictures, sounds, films with CD 2's, data and campaign texts; not its programs, libraries, help,
installer files, saved games, `models.bin` or the planets' `.psb`; opened into `game-copy/`, which the game then reads
instead of `classic/game_path.txt`). Every file is AES-256-GCM-sealed with its path bound in, under a key that only the
game's own files give: SHA-256 over a label and the length and bytes of `models.bin`, `pdata\m_green.psb` and
`pdata\roller.psb` (`GameDisc.Known`), which CD 1 packs in its InstallShield cabinet (`data1.hdr`, `data1.cab`). The key
is the same unpacked from CD 1's cabinet as read from a copy its setup installed (`AssetPack.Key(IDiscFiles)`); the
key's files are not in the pack, and their published fingerprints do not give it. Sealing is deterministic since
manifest version 2: the nonce is the first 12 bytes of an HMAC-SHA256 (with a key derived from the pack's key) over the
path and the plain SHA-256, so the same file at the same path always seals to the same bytes (and two different files
never share a nonce). The standard and the experimental pack therefore share every file they have alike, and sealing
again changes nothing on R2. Files sealed with drawn nonces still open (the nonce is stored in each file); a pack of
version 1 is sealed anew as a whole.

**On R2** (bucket over the S3 API, public read at `AssetDownload.PublicUrl`):

- `objects/<ab>/<sha256>`: a sealed file, named by the SHA-256 of its sealed bytes (shared by both variants);
- `packs/<variant>.json`: the variant's list (`AssetDownload.Remote`: format, variant, created, the key's `check`, an
  `id` that changes with any file, the parts' manifest ids, and per file part, path, size, plain SHA-256, time, object
  and sealed size), written last, so that a half-finished upload never shows;
- `chunks/<ab>/<sha256>` and `updates/`: the game's own files in pieces and their lists (see below);
- `downloads/<variant>/`: the newest game archives and `latest.json` (version, date, commit, per file system, name,
  address, size and SHA-256, and `assetsSize`, what the first start downloads), which the website reads. CORS lets
  `https://marvinrunge.github.io` read them (`tools/release/r2-cors.sh`, once; it needs an Admin Read & Write token,
  else it prints the policy to paste into the bucket's settings).

Only the newest pack and archives of each variant are kept (the free tier is 10 GB). The access for the scripts comes
from the environment or `~/.machines-r2` (lines `R2_ACCOUNT_ID=`, `R2_ACCESS_KEY_ID=`, `R2_SECRET_ACCESS_KEY=`,
`R2_BUCKET=`, `R2_PUBLIC_URL=`; the environment wins); `tools/release/r2.py` signs its requests itself (SigV4) and
never prints the keys.

```bash
tools/release/seal-pack.sh standard                     # seals build/asset-pack/standard/classic and original (never in CI)
tools/release/publish-pack.sh standard [--dry-run]      # uploads what R2 lacks, then packs/standard.json, then deletes unused objects
tools/release/build-windows.sh <Godot console exe> 0.9.3 [standard]   # build/Machines-Remake-0.9.3-standard-windows.zip
TESTS=0 tools/release/build-linux.sh <Godot console exe> 0.9.3        # build/Machines-Remake-0.9.3-standard-linux.tar.gz
tools/release/check-install.sh build/windows/Machines-Remake-standard "<CD 1 .iso>"
tools/release/publish-game.sh standard 0.9.3 build/Machines-Remake-0.9.3-standard-* --dry-run   # CI does it for real
# the experimental one, from the story branch's checkout:
tools/release/seal-pack.sh experimental && tools/release/publish-pack.sh experimental
tools/release/build-windows.sh <Godot console exe> 0.9.3 experimental
TESTS=0 tools/release/build-linux.sh <Godot console exe> 0.9.3 experimental
tools/release/publish-game.sh experimental 0.9.3 build/Machines-Remake-0.9.3-experimental-*
uv run --no-project python tools/release/hd-models.py   # site/hd-models.json, from the story branch
```

`seal-pack.sh <standard|experimental>` seals `classic/` of the main checkout (or `CLASSIC=<folder>`) and the original's
files of the copy `classic/game_path.txt` names (or `COPY=<folder>`, an installed copy with CD 2's films in `flics/`),
refusing an import whose format (`ClassicImport.Format`) or HD textures (`HdTextures.Format`) are older than the
build's, or that lacks a folder the variant carries; only changed files are sealed again; logs, `hd-work`,
half-written caches and `classic/shelved` stay out (the compressed `.dds` caches go in). It compares the pack with the
checkout and writes the list (`build/asset-pack/<variant>.json`). `PARTS=models,remake,...` seals only those folders
(for a quick test). Sealing lowers the risk but is no licence: the pack is made from the original's assets, which
belong to Night Dive Studios, and is meant only for players who own the game; `seal-pack.sh` and `publish-pack.sh`
refuse to run in CI. `publish-pack.sh` makes the list anew from the sealed parts, uploads the objects R2 does not have
(six at a time, each checked against its name), writes the list unless it lists the same files, and deletes every
object no list in `packs/` names (reading the other variant's list for that).

`build-windows.sh` and `build-linux.sh` export the game (no exporter, no upscaler, no installer) with the remake's
data, ground textures, trees and rocks (`release-files.sh`), `variant.txt` and the README (`readme.sh` from
`README.txt` and `README-package.txt`, with the size of the first download). The archive holds the folder
`Machines-Remake-<variant>`, the same for every version, so a new version extracts over the old one and keeps its
assets. The Godot console may stay open for minutes after `--export-release` while MSBuild's servers run; the build
scripts end them (`dotnet build-server shutdown`).

**Updates of the game itself** (since 0.9.11; `game/scripts/GameUpdate.cs`, `GameSwap.cs`, `Updates.cs`, the page
`UpdatePage.cs`): the build scripts put `Machines.Updater` (`tools/updater`, only `GameSwap`) and, last,
`game-files.json` into the folder (`tools/update-list ... list`): every file with its SHA-256 and its chunks, cut where
the content says so, about 1 MB each, so `Machines.pck` changes only in parts. At its start a packaged game reads
`updates/<variant>-<system>.signed`, takes it only with the right signature (ECDSA P-256, `GameUpdate.PublicKey`) and
a higher version, and the main menu, the CD's page and the multiplayer page offer it. The new files are put together in
`update/new` from the chunks that are there and `chunks/<ab>/<sha256>` (gzip) from R2, checked, and a plan is written;
on Restart the updater waits for the game to end, moves the old files to `update/old`, the new ones into place and starts
the game. Where a file cannot be replaced everything is moved back; cut off half way, the next start finishes it.
Files the list does not name are never touched. `MACHINES_UPDATES=0` asks nobody, `take` updates and restarts without a click (checks), `MACHINES_ASSETS_URL` names another
server or a folder, `MACHINES_MENU_SCREENSHOT=<png>,update` (`update-loading`, `main-update`) shows it with a made-up version.

A release reaches the games in two steps. CI uploads the chunks and leaves the lists in `updates/pending/`
(`r2.py publish-update <game folder>`; for the experimental variant run it by hand on each system's folder). Last, after
the assets' list and the relay, `tools/release/sign-update.sh <variant> <version>` signs them on the author's computer
with `~/.machines-update-key`. That key is nowhere else, so neither the bucket nor CI can give players a program; lost, no
game takes an update any more until its players download a version with a new key by hand. Keep a copy of it.
`dotnet run --project tools/update-list -- compare <old game-files.json> <new>` says what an update downloads.

**The CD gate and the download** (`game/scripts/DiscGate.cs`, `AssetDownload.cs`, the page `DiscGatePage.cs`): a
packaged build imports nothing and starts only with CD 1 in a drive: on Windows a drive of type CD-ROM (a mounted
`.iso` is one), on Linux a mount of an ISO 9660 or UDF file system (`/proc/self/mounts`; a drive's CD or a disc image
mounted under `/media`, `/run/media/<user>` or `/mnt`). A copy installed on a hard disk does not count. Before the menus
the page looks every two seconds for CD 1 (whose key's check must be the list's), then asks R2 for
`packs/<variant>.json` with the ETag of the list it has (`If-None-Match`: a 304 when nothing changed) and compares it
with what is there. `assets.json` beside the program records every file the downloads opened with its length, time
and SHA-256; a file is taken as it is where length and time are as recorded, and hashed only where they differ (the
first start after an older version hashes once), so a normal start reads no assets. What is missing or different is
downloaded five at a time into `assets-download/` (kept after an interruption and resumed with HTTP ranges, a stalled
connection given up after 30 seconds and retried), checked against its sealed SHA-256, opened with the CD's key
straight into place, checked against its plain SHA-256 and given its time (the `.dds` caches are read only while not
older than their pictures). Files the list no longer has are deleted, but only those `assets.json` names: never saves,
settings or caches the game made. The room is checked before (the opened files plus five downloads). The page shows
a bar with MB done of all, the speed and the files left; it tells no internet, a server error, a list that changed
while downloading and a full disk apart, with Try again, and Play without update where the assets there are still
complete as their kept list (`assets-list.json`) has them. Without internet a complete set plays at once. The setup's
import step and the options' import buttons are left out of a packaged game.

Switches: `MACHINES_NO_CD_CHECK=1` skips the gate for automated runs and tests (the assets must be there);
`MACHINES_IMPORT=<CD 1 .iso, drive or folder of the CD>` downloads and opens the assets with it before the menus, and
with `MACHINES_IMPORT_QUIT=1` quits after that (exit code 1 on a failure; the release check runs it with `--headless`);
`MACHINES_ASSETS_URL=<url or folder>` takes the assets from another server or from a folder laid out as the bucket
(offline or private use); `MACHINES_MENU_SCREENSHOT=<png>,cd` saves the gate's page, `<png>,cd-download` with a
made-up download under way. On Linux the original's files keep the case Windows gave them; the game finds them
regardless (`CaseFiles.Resolve`).

`check-install.sh <release folder> <CD 1>` is the release check: it copies the Windows build into a throwaway folder,
lets the real game download and open the assets from R2 headless, compares `classic/` byte for byte with the checkout
(without the HD models for standard) and `game-copy/` with the sealed original part's list, and starts it again, which
must download nothing. `tools/asset-pack` does the work (`dotnet run --project tools/asset-pack --
pack|pack-original|unpack|scan|compare|remote|download ...`; `pack` takes `-meshy,-built` to leave folders out;
`download <variant> <folder> <CD 1> [<url or folder>]` downloads and opens as the game does, without Godot) and can
compare any two folders, packs or lists. `AssetPackTests`, `AssetDownloadTests` and `DiscCheckTests` check sealing
(and that it is deterministic), opening, the key from the cabinet, the download against a made-up server (first start,
the 304, an update that fetches only what changed and deletes only what it put there, the skip logic, resuming with a
range, broken files, offline play, server errors, a folder as the bucket), the gate's decisions, Linux mount tables and
case-blind file lookup on made-up copies and CDs; with `MACHINES_DISC_ISO="<CD 1 .iso>;<CD 2 .iso>"` and
`MACHINES_DISC_COPY=<installed copy>` the real ones are checked too (the CD's key and the installed copy's are the
same). The website (`site/index.html`) reads both variants' `latest.json` (`?mock=<folder>` reads
`<folder>/downloads/<variant>/latest.json` instead, to check the page without the bucket) and lists the HD models from
`site/hd-models.json` (`tools/release/hd-models.py`, run in the story branch's checkout: `classic/built` is what the HD
look shows).

The original's reports and briefings speak German with the recordings of a German CD 1 (`GameVoices`): the options'
Voices row takes them from a CD, disc image, folder or installed copy found on the computer, or picked, into
`voices/de/` (not in the repository). `MACHINES_VOICES=de` or `en` sets the language for one run; with
`MACHINES_AUDIO_TRACE=1` a German report prints `(de)`. `MACHINES_DISC_GERMAN=<CD>` lets `GameVoicesTests` take them
from a real CD.
