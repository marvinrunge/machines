# bild.sh <look> <prefix> <views...> : renders all three APCs; pictures end in apcN/<prefix>-<view>.png
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
O=C:/Projekte/machines/renders/hd-parts; look=$1; p=$2; shift 2; cd /c/Projekte/machines
for v in "$@"; do n=${v/,/_}; d=$O/apc-gemeinsam/$p-$n; MACHINES_LOOK=$look MACHINES_STUDIO="$d,APC" MACHINES_STUDIO_VIEW=$v timeout 110 "$G" --path game res://scenes/Studio.tscn >$d.log 2>&1
grep -h ERROR $d.log | head -3; for k in 2 4 5; do cp $d/apc/apc-$k-context.png $O/apc$k/$p-$n.png; done; done; ls $d $d/apc
