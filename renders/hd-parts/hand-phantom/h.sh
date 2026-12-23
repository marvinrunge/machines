#!/bin/bash
# h.sh <name> <left> <right> [turn] [rise]   the game's own composing of a hero (HeroRig, HeroSeat) with the trial models -> rad/bild/hand-phantom-held-<name>.png
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
H=C:/Projekte/machines/renders/hd-parts; o=$H/rad/bild/hand-phantom-held-$1; rm -f $o.png
MACHINES_LOOK=${LOOK:-Hd} MACHINES_HERO_RACE=${RACE:-red} MACHINES_HERO_SHOT="$o.png,phantom6,$2,$3,-" MACHINES_HERO_TURN=${4:-0} MACHINES_HERO_RISE=${5:-20} MACHINES_HD_TRIAL=$H/probe-hand "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game
echo "$1 errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l)"; grep "hero:" $o.log | grep -v "png$" | head -3
