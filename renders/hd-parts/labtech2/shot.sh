# shot.sh <folder> <ID> <TYPE> <prefix> <json or -> views...   (keeps context.png as <prefix>-az_el.png)
R=/c/Projekte/machines; G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
W=C:/Projekte/machines/renders/hd-parts/$1; ID=$2; T=$3; P=$4; J=$5; shift 5; D=$R/classic/built/models/red/$ID.json; L=Overhauled
if [ "$J" != - ]; then [ -e $D ] && { echo EXISTS; exit 1; }; L=Hd; cp $W/$J $D; trap "rm -f $D" EXIT; fi
cd $R; for v in "$@"; do d=$W/tmp-$P-${v/,/_}; MACHINES_LOOK=$L MACHINES_STUDIO="$d,$T" MACHINES_STUDIO_VIEW=$v timeout 110 "$G" --path game res://scenes/Studio.tscn > $W/tmp.log 2>&1; echo "$v rc $? err $(grep -c ERROR $W/tmp.log)"; f=$(find $d -name '*context.png'); echo $f; cp $f $W/$P-${v/,/_}.png && rm -rf $d; done
