#!/bin/bash
# halle.sh <name filter> <buildings 0|1> <out prefix> <label=paint>...: showroom pictures of the HD look, painted (Showroom.Paint), two at once
cd /c/Projekte/machines; G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
W=C:/Projekte/machines/renders/hd-parts/rad/bild; F=$1; H=$2; P=$3; shift 3
one() { local n=${1%%=*} p=${1#*=}; MACHINES_HD_TRIAL=C:/Projekte/machines/renders/hd-parts/probe-modelle MACHINES_SHOWROOM=$F MACHINES_SHOWROOM_BUILDINGS=$H MACHINES_SHOWROOM_AT=${AT:-1,3} MACHINES_SHOWROOM_PAINT="$p" MACHINES_SCREENSHOT=$W/$P-$n.png timeout 100 "$G" --path game --resolution ${RES:-1200x1000} res://scenes/Showroom.tscn > $W/$P-$n.log 2>&1
 echo "$n $? $(grep "showroom paint" $W/$P-$n.log) errors $(grep -E "ERROR" $W/$P-$n.log | grep -vc "leaked\|RID")"; }
while [ -n "$1" ]; do one "$1" & [ -n "$2" ] && { one "$2" & shift; }; wait; shift; done
