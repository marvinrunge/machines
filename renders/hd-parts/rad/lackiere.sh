#!/bin/bash
# lackiere.sh [-k] <folder>... [age=.. grund as=.. haupt=.. zweit=.. metall=..]: worn finish for hand-built pieces, two at once; -k bakes the two extra maps first
cd /c/Projekte/machines/renders/hd-parts; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; P=C:/Projekte/machines/renders/hd-parts; K=; [ "$1" = -k ] && { K=1; shift; }
declare -A R=([c5rumpf]=".17 1.0" [c5duese]=".17 1.0" [turm1]=".08 .5" [turm2]=".10 .6" [turm3]=".10 .6" [wacht3]=".10 .6" [wacht4]=".15 .9" [raketen4]=".21 1.3" [carrier1]="0.128 0.79" [carrier2]="0.162 1.0" [carrier3]="0.145 0.89" [carrier4]="0.213 1.31" [carrier5]="0.272 1.68" [apc2]="0.272 1.68" [apc4]="0.289 1.78" [apc5]="0.238 1.47" [arme]="0.059 0.37" [kasten]="0.077 0.47" [brainbox5]="0.071 0.44" [labtech2]="0.059 0.37" [techboy3]="0.085 0.53" [geo2]="0.102 0.63" [geo3]="0.153 0.95" [spy3]="0.077 0.47" [spy5]="0.071 0.44")
F=(); X=(); as=; for w in "$@"; do case "$w" in as=*) as=${w#as=}; X+=("$w");; *=*|grund|zutaten) X+=("$w");; *) F+=("$w");; esac; done
one() { [ -n "$K" ] && { "$B" -b $1/bau/szene.blend --python-exit-code 1 -P rad/mehr_karten.py -- $P/$1/bau ${R[$1]} > $1/bau/karten2.log 2>&1 || tail -4 $1/bau/karten2.log; }
 "$B" -b --factory-startup --python-exit-code 1 -P rad/lackiere.py -- $1 "${X[@]}" > $1/bau/lack$as.log 2>&1; echo "$1$as $?"; grep -E "RESULT (lack|zut)|Error|line [0-9]+, in" $1/bau/lack$as.log | grep -v HIP; }
set -- "${F[@]}"; while [ -n "$1" ]; do one $1 & [ -n "$2" ] && { one $2 & shift; }; wait; shift; done
