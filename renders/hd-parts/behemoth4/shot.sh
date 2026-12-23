# shot.sh <json> <prefix> <look> views...
R=/c/Projekte/machines; G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
W=C:/Projekte/machines/renders/hd-parts/behemoth4; J=$1; P=$2; L=$3; shift 3; D=$R/classic/built/models/red/CONSTRUCTOR_4_BEHEMOTH.json
[ -e $D ] && { echo EXISTS; exit 1; }
cp $R/renders/hd-parts/behemoth4/$J $D; trap "rm -f $D" EXIT
cd $R; for v in "$@"; do d=$W/$P-${v/,/_}; MACHINES_LOOK=$L MACHINES_STUDIO="$d,BEHEMOTH" MACHINES_STUDIO_LOADOUT=CONSTRUCTOR_4 MACHINES_STUDIO_VIEW=$v timeout 110 "$G" --path game res://scenes/Studio.tscn > $d.log 2>&1; echo $v $? $(grep -c ERROR $d.log); done
