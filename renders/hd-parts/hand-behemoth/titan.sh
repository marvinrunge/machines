#!/bin/bash
# titan.sh <steps>...   ao | setzen | bild=<folder>:<prefix>:<LOOK>:<az_el,az_el>   the Titan alone (Wired's models: einheit.py cannot take them)
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
H=C:/Projekte/machines/renders/hd-parts; cd /c/Projekte/machines/renders/hd-parts; b() { local l=$1; shift; "$PY" rad/schwer.py hand-behemoth/log/$l.log "$BL" -b --factory-startup --python-exit-code 1 -P "$@" || { echo "$l FAILED"; tail -6 hand-behemoth/log/$l.log; exit 1; }; grep RESULT hand-behemoth/log/$l.log; }
for w in "$@"; do case $w in
 ao) b titan-ao0 hand-behemoth/titan.py -- ao; b titan-ao rad/weit_ao.py -- $H/hand-behemoth/log/ao6.json 2.0 hand-behemoth/hull6:constructor-6-behemoth-hand=hip;;
 setzen) b titan hand-behemoth/titan.py -- setzen; for f in probe-hand/CONSTRUCTOR_6_BEHEMOTH.json hand-behemoth/log/leer/CONSTRUCTOR_6_BEHEMOTH.json; do "$PY" /c/Projekte/machines/tools/tripo-hd/flat_parts.py $H/$f | tail -1 | cut -c1-150; done; cp probe-hand/CONSTRUCTOR_6_BEHEMOTH.json hand-behemoth/log/titan/;;
 bild=*) IFS=: read d p L V <<< "${w#bild=}"; for v in ${V//,/ }; do o=$H/rad/bild/hand-titan-roh-$p-$v; rm -rf $o; mkdir -p $o
  MACHINES_LOOK=$L MACHINES_STUDIO="$o,BEHEMOTH" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=${RACES:-} MACHINES_HD_TRIAL=$H/$d "$PY" rad/schwer.py $o.log "$G" --path C:/Projekte/machines/game res://scenes/Studio.tscn
  echo "$p $v errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l) $(ls $o/* | grep -c 6-context)"; cp $o/*/*-6-context.png rad/bild/hand-titan-$p-$v.png; [ -n "$RACES" ] && cp $o/*/*-6-races.png rad/bild/hand-titan-races.png; done;;
esac; done
echo fertig
