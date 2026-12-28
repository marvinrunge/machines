#!/bin/bash
# studio.sh <TYPE> <prefix> <LOOK> <az_el>...: Studio pictures of every level of a type -> rad/bild/<prefix>-<level>-<az_el>.png, two Godots at once
cd /c/Projekte/machines; G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
W=C:/Projekte/machines/renders/hd-parts/rad/bild; mkdir -p $W; T=$1; P=$2; L=$3; shift 3
one() { local v=$1 o=$W/t-$P-$1; MACHINES_LOOK=$L MACHINES_STUDIO="$o,$T" MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=${RACES:-} timeout 150 "$G" --path game res://scenes/Studio.tscn > $o.log 2>&1
 grep ERROR $o.log | grep -v "leaked\|RID" | head -3; for f in $o/*/*-context.png; do n=$(basename $f -context.png); mv $f $W/$P-${n##*-}-$v.png; done; }
one $1; shift; while [ -n "$1" ]; do one $1 & [ -n "$2" ] && { one $2 & shift; }; wait; shift; done; ls $W | grep "^$P-.*png" | tr '\n' ' '
