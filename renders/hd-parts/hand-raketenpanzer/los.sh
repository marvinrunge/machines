#!/bin/bash
# los.sh <step>...   bau=<size>[:piece]  kette  setzen  ao  karten  lack[=piece]  bild=<az_el,...>[/races]
cd /c/Projekte/machines/renders/hd-parts; M=hand-raketenpanzer; H=C:/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; G=C:/Godot/Godot_v4.8-stable_mono_win64/Godot_v4.8-stable_mono_win64_console.exe
b() { l=$1; shift; "$BL" -b "$@" > $M/log/$l.log 2>&1 || { echo "$l FAILED"; grep -aE "Error|line [0-9]+, in" $M/log/$l.log | tail -5; exit 1; }; grep -aE "RESULT (tri|pan|lack|weit|belt)" $M/log/$l.log | cut -c1-260; }
F="--factory-startup --python-exit-code 1 -P"
for w in "$@"; do v=${w#*=}; case $w in
 bau=*) s=${v%:*}; p=${v#*:}; [ "$p" = "$v" ] && p="wanne turm"; for t in $p; do b bau-$t $F $M/$t/modell.py -- $s; "$PY" rad/rein.py $M/$t > /dev/null || exit 1; done;;
 kette) b kette $F $M/kette.py;;
 setzen) "$PY" $M/setzen.py;;
 spiel) "$PY" $M/setzen.py spiel;;
 ao) "$PY" $M/setzen.py ao; b ao $F rad/weit_ao.py -- $H/$M/log/ao.json 1.9 $M/wanne:rocket-tank-hull-hand=hip,r_trs $M/turm:rocket-tank-turret-hand=body;;
 karten) for t in wanne turm; do b karten-$t $M/$t/bau/szene.blend --python-exit-code 1 -P rad/mehr_karten.py -- $M/$t/bau .07 .44; done;;
 lack*) [ "$v" = "$w" ] && v="wanne turm"; b lack $F $M/lack.py -- $v;;
 bild=*) q=${v#*/}; [ "$q" = "$v" ] && q=; for a in $(echo ${v%/*} | tr , ' '); do o=$H/$M/bild/$a; rm -rf $o; mkdir -p $o; (cd /c/Projekte/machines; MACHINES_LOOK=Hd MACHINES_STUDIO="$o,BALLISTA" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${a/_/,} MACHINES_STUDIO_RACES=${q:+1} MACHINES_HD_TRIAL=$H/probe-hand/rocket-tank timeout 80 $G --path game res://scenes/Studio.tscn > $o/log.txt 2>&1); echo "bild $a errors $(grep ERROR $o/log.txt | grep -vc 'leaked\|RID')"; done;;
esac; done
