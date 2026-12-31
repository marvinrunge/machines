#!/bin/bash
# held.sh <name> <what> [turn] [rise] [race]   the hero as the game puts it together
cd /c/Projekte/machines; o=C:/Projekte/machines/renders/hd-parts/hand-raketenpanzer/bild; MACHINES_LOOK=${LOOK:-Hd} MACHINES_HERO_SHOT="$o/$1.png,$2" MACHINES_HERO_TURN=${3:-0} MACHINES_HERO_RISE=${4:-16} MACHINES_HERO_RACE=${5:-red} timeout 100 C:/Godot/Godot_v4.8-stable_mono_win64/Godot_v4.8-stable_mono_win64_console.exe --path game > $o/$1.txt 2>&1; echo "$1 exit $? errors $(grep ERROR $o/$1.txt | grep -vc 'leaked\|RID')"
