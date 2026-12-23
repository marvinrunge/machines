#!/bin/bash
# stapel.sh <set:az_el[:races]>...   Studio pictures one after another inside ONE place of the queue; start it only through rad/schwer.py. At most 4 each time (4 x 200 s < 900 s)
G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines; H=C:/Projekte/machines/renders/hd-parts; I=ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2
for j in "$@"; do IFS=: read W v R <<< "$j"; T=$H/probe-hand/bild-hand-commander7-$W; mkdir -p $T; o=$H/rad/bild/hand-commander7-roh-$W-$v; rm -rf $o; mkdir -p $o
 case $W in haupt) S=$H/probe-hand/ADMINISTRATOR_7_COMMANDER.json;; *) S=$H/hand-commander7/log/$W.json;; esac; cp $S $T/$I.json
 MACHINES_LOOK=Hd MACHINES_STUDIO="$o,COMMANDER" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=${R:+1} MACHINES_HD_TRIAL=$T timeout -k 5 200 "$G" --path game res://scenes/Studio.tscn > $o.log 2>&1; c=$?
 n=$(ls $o/*/*-6-context.png 2>/dev/null | wc -l); echo "$W $v exit $c errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l) picture $n"
 [ $n = 0 ] || cp $o/*/*-6-context.png $H/rad/bild/hand-commander7-$W-$v.png; [ -z "$R" ] || cp $o/*/*-6-races.png $H/rad/bild/hand-commander7-roh-rassen.png; rm -rf $o; done
