# Machines Remake

A fan remake of **Machines: Wired for War** (Charybdis / Acclaim, 1999), rebuilt from the ground up in Godot 4 and C#.
The game rules come from the GPLv3 data files of the original source release; the art, sounds and films come from
your own copy of the game.

**[Website](https://marvinrunge.github.io/machines/)** ·
**[Download](https://marvinrunge.github.io/machines/#download)** ·
**[Report a problem](https://github.com/marvinrunge/machines/issues)**

> This is a test build. Expect rough edges, and tell us about them.

[![The trailer: 88 seconds recorded in the game, to the original's intro music](site/shots/trailer.jpg)](https://marvinrunge.github.io/machines/#trailer)

| | |
|---|---|
| ![A campaign mission in the desert](site/shots/campaign.jpg) | ![A skirmish base](site/shots/skirmish.jpg) |
| **Campaign** | **Skirmish** |
| ![Wired in first person](site/shots/wired.jpg) | ![A five against five battle](site/shots/battle.jpg) |
| **Wired** | **Battle** |
| ![The pod: a Knight 4 with a multi launcher and a plasma cannon](site/shots/pod.jpg) | ![The chassis path from tier I to VIII](site/shots/tree.jpg) |
| **The pod**: build your hero | **The chassis path** |

## What's in it

- **The campaign** and **skirmish** against the original AI on all 32 skirmish and multiplayer maps.
- **Wired**, a survival mode of the remake's own: build a hero in the hangar and drive it in first person to keep your
  pod alive against endless waves.
- **Battle**, two teams of heroes defending their pods: 2 vs 2, 5 vs 5 or 10 vs 10, with bots in free seats.
- **Online play** over the public relay, no port forwarding needed, or on your own network.
- Two looks: **Classic**, as in 1999, and **Overhauled**, with sharper textures on painted ground, new lighting, weather and effects.

## Install

You need Windows 10 or 11 (64-bit) or 64-bit Linux with Vulkan, and your own *Machines: Wired for War* CD 1, or a
disc image of it (`.iso`); a copy installed on the hard disk does not count (the game is not sold anywhere today).

1. **Download** the game for your system from the [website](https://marvinrunge.github.io/machines/#download):
   **Standard** (the stable test version) or **Experimental** (with the story chapters and HD machines being made).
   It is one archive with the game only.
2. **Extract it** anywhere (Windows: right click, **Extract All**; Linux: `tar xzf`). The folder in it is the game,
   with your saves and replays; nothing is installed.
3. **Put in CD 1** or mount its disc image (on Windows a double click on the `.iso`; on Linux the desktop's disc
   image mounter or `mount -o loop`). The game needs it at every start.
4. **Start** `Machines.exe` (`Machines.x86_64` on Linux). The first start downloads the remake's assets, locked, and
   opens them with the CD: about 3 GB for Standard, with a bar that shows how far it is; an interrupted download goes
   on where it stopped. Later starts only ask whether anything changed and download just that. Without internet the
   game starts with the assets it has. If Windows warns about an unknown publisher, choose **More info**, then
   **Run anyway**.
5. **Music** (optional): the remake brings its own soundtrack. For the original's, pick a folder with it as MP3s
   (`Track 00 - Intro.mp3` and the others), for example ripped from the CD's audio tracks; **Soundtrack** in the
   options plays the original's, the remake's or both.

To update, extract the new version over the old folder (it has the same name): the assets, saves and replays stay,
and the game downloads only the assets that changed.

## Play online

1. Open **Multiplayer** and type a name. The **Relay** field already holds the public relay.
2. Press **Connect**, then join a room or open one.
3. Everyone picks a seat and gets ready, and the host starts.

The relay sleeps while nobody plays, so the first connection after a break can take a few seconds. Everyone needs the
same version.

To play on your own network instead, one player presses **Host** and the others connect to the address it shows.

## Controls

| Key | Does |
| --- | --- |
| Left click / drag | Select |
| Right click | Move, attack, build, repair, capture, haul |
| W A S D, Q / E, wheel | Pan, rotate, zoom |
| F | Drive the selected machine in first person |
| Esc or F10 | Menu: save, load, options, leave |

**Change keys** in the options moves them all. The hot keys page in the in-game menu lists every command, and
`README.txt` next to the game has the full list.

## Problems?

[Open an issue](https://github.com/marvinrunge/machines/issues) with what you did, what you expected and what happened.
A screenshot helps, and so does the log from `%APPDATA%\Godot\app_userdata\Machines Remake\logs`.

## Building from source

You need the .NET 10 SDK and Godot 4.8, .NET edition.

```bash
dotnet test Machines.sln
```

Then open `game/project.godot` in Godot and press Play. Everything else (the code layout, test switches, the relay,
releases) is in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

## Licence

GPLv3, see [LICENSE.md](LICENSE.md), like the original source release. This build contains no art, sound, terrain or
films from the original game; those belong to Night Dive Studios. This is a fan project, not affiliated with them. The
game's name and trademarks belong to their owners.
