MACHINES REMAKE {{VERSION}} - TEST BUILD
=======================================

A fan remake of Machines: Wired for War (1999), built with Godot. This is a test build: the original's
campaign, skirmish against the original AI on all 32 skirmish and multiplayer maps, Wired (survival) and
Battle (teams of heroes), alone, with friends or online.
Website: https://marvinrunge.github.io/machines/

START
  (tools/release/readme.sh puts the START, UPDATES, THIS DOWNLOAD and ORIGINAL sections of
  README-package.txt here, for the archive's system and variant.)

MUSIC
  The remake comes with a soundtrack of its own, which plays with every look but Classic. The original
  soundtrack plays from MP3s of your own (Track 00 - Intro.mp3 and the others): pick their folder at the
  first start or in the options, where Soundtrack chooses Original, Both (mixed) or Remake.

MULTIPLAYER
  Online: press "Multiplayer", type your name and press "Connect". The RELAY field already holds the
  public relay, so nobody has to open a port. Join a room or open one: a match, a skirmish map or a
  Battle (2 vs 2, 5 vs 5 or 10 vs 10, bots in the free seats). The relay sleeps while nobody plays, so
  the first connection after a break takes a few seconds ("Server is waking up...").
  On your own network or with your own relay: one player hosts: press "Multiplayer", then "Host". Windows may ask whether Machines may use the
  network; allow it. With "Open the port on the router" ticked, the game asks the router to let the
  others in (UPnP) and shows the address to give them; "Copy address" copies it. If the router will not,
  the page says why: then forward TCP port 7777 in the router by hand, play over IPv6, or everyone joins
  a VPN such as Tailscale or ZeroTier.
  The others press "Multiplayer", type that address (for example 203.0.113.20:7777) and "Connect",
  then pick the room and "Join". Everyone picks a colour and gets ready; the host starts the match.
  Free slots can play the AI, easy, normal or hard. Every player needs the same version.
  If someone drops out, the AI plays on for them. To come back, connect again with the same name, pick
  the running match and press "Join": the game catches up and hands your race back.
  Each match is saved to the "replays" folder; "Replays" in the menu plays one back.

CONTROLS
  Left click / drag      select (Shift adds)
  Right click            move, attack, build, repair, capture, heal, haul, enter labs and garrisons
  Ctrl + right click     attack-move
  W A S D, Q / E, wheel  pan, rotate, zoom
  F                      drive the selected machine in first person: W/S drive, Q/E turn, A/D step
                         sideways or turn, the mouse looks and the machine follows, left mouse fires
  M                      in first and third person: the mouse look off (the cursor is free, the keys turn)
                         and on again; "Mouse look" in the options
  P                      pause (not online)
  F10 or Esc             the menus: continue, briefing, save, load, options, hot keys, leave
  N                      night vision in first person, on machines that have it
  F5 to F8               go to a camera place, with Ctrl keep one
  Alt                    with a click: Follow a machine, recycle, the other order
  Machines in a building select the building (a lab, say), then the button top right of its picture
                         selects the machines inside, technicians too (Ctrl adds them)
  These are the first keys: "Change keys" in the options moves them.
  A controller plays Wired, Battle, the Arena and the menus: "Controller" in the options shows its buttons.
  The options' Classic Mouse gives every order with the left button, and the right one deselects and
  moves the camera. Classic Keys puts every command on its letter and the camera on the arrows. The hot
  keys page in the menus lists them all.

WIRED (survival for one player, on the main menu)
  Left, right, wheel click   fire the left, right and top weapon
  W A S D, Q / E, mouse      drive, turn and look
  Space                      dash
  G, H                       the two abilities
  I                          the hangar, at the pod between waves
  F                          back into the hero
  Z, X, V, T                 the squad: follow, attack my target, hold, back to the pod
  "Keys of Wired" in the options moves them.

ARENA (three against three, on the main menu under Single Player)
  Choose the machine and its weapons before the match; they hold for all three stages. At levels 5 and 9
  the hero turns into the next machine once it is out of the fight or at home. The keys are those of Wired.
[experimental]
[experimental]PROVING GROUNDS (on the main menu under Single Player, only in the experimental download)
[experimental]  The proving ground has every machine of Wired with any weapon for nothing, the Arena proving ground every
[experimental]  machine and boss of the Arena. I opens the panel; nothing done there counts.

FEEDBACK
  Report problems at https://github.com/marvinrunge/machines/issues: what you did, what you expected
  and what happened. A screenshot helps, and so does the newest log from
  %APPDATA%\Godot\app_userdata\Machines Remake\logs

LICENCE
  GPLv3, see LICENSE.md. Source code: https://github.com/marvinrunge/machines
