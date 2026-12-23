#!/bin/bash
# h.sh <name> <left> <right> <top> [turn] [rise]   the Marshal as the game puts its loadout together (HeroRig) -> rad/bild/hand-marshal-w-<name>.png; ALT=1 the present model in the classic look
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines; H=C:/Projekte/machines/renders/hd-parts
if [ -z "$ALT" ]; then export MACHINES_LOOK=Hd MACHINES_HD_TRIAL=$H/probe-hand; else export MACHINES_LOOK=Classic; fi
o=$H/rad/bild/hand-marshal-w-$1.png; rm -f $o
MACHINES_HERO_SHOT="$o,commander6,$2,$3,$4" MACHINES_HERO_TURN=${5:-0} MACHINES_HERO_RISE=${6:-20} "$PY" renders/hd-parts/rad/schwer.py $H/hand-marshal/log/h-$1.log "$G" --path game
echo "$1 errors $(grep -a 'ERROR\|hero:' $H/hand-marshal/log/h-$1.log | grep -v 'leaked\|RID' | wc -l) $(ls $o)"
