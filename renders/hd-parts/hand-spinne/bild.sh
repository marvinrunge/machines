# bild.sh <prefix> <model.json> <az_el>...: Studio pictures of the spider -> tmp/<prefix>-<view>.png. It stands in for the Geo Locator 1 in a trial folder of its own, so nothing goes into classic.
# WALK=<clip>,<frames>: films that clip instead -> tmp/<prefix>-<view>/. Run it through a.sh
cd /c/Projekte/machines; G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
T=C:/Projekte/machines/renders/hd-parts/hand-spinne/tmp; P=$1; M=$2; shift 2; mkdir -p $T/probe-$P; "$PY" renders/hd-parts/hand-spinne/clip.py $M $T/probe-$P/GEO_LOCATOR_1.json "${WALK%%,*}"
for v in "$@"; do o=$T/$P-$v; rm -rf $o; mkdir -p $o; X=; [ -n "$WALK" ] && X=GEO_LOCATOR_1,${WALK##*,}
 MACHINES_LOOK=Hd MACHINES_HD_TRIAL=$T/probe-$P MACHINES_STUDIO="$o,GEO_LOCATOR" MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_WALK=$X timeout ${TM:-110} "$G" --path game res://scenes/Studio.tscn > $o.log 2>&1; echo "$v code $? errors $(grep ERROR $o.log | grep -vc 'leaked\|RID')"; grep ERROR $o.log | grep -v 'leaked\|RID' | head -2
 [ -z "$WALK" ] && { cp $o/*/geo-locator-1-context.png $T/$P-$v.png; rm -rf $o; }; done
rm -rf $T/probe-$P
