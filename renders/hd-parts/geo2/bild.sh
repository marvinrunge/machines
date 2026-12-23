# bild.sh <folder> <TYPE> <level> <out prefix> <look> <hide regex or -> <views...>
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
cd /c/Projekte/machines; O=C:/Projekte/machines/renders/hd-parts/$1; T=$2; L=$3; P=$4; K=$5; H=$6; shift 6
[ "$H" = - ] || export MACHINES_STUDIO_HIDE="$H"
for v in "$@"; do d=$O/$P-${v/,/_}; MACHINES_LOOK=$K MACHINES_STUDIO="$d,$T" MACHINES_STUDIO_VIEW=$v timeout 170 "$G" --path game res://scenes/Studio.tscn >$d.log 2>&1; ls $d/*/*-$L-context.png; grep -m2 ERROR $d.log; done
