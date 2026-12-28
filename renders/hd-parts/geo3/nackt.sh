#!/bin/bash
# nackt.sh <folder> <ID> <TYPE> <level> <piece> <views...>: stands t-<piece>.json in built for the time of its Studio renders
W=/c/Projekte/machines/renders/hd-parts; B=/c/Projekte/machines/classic/built/models/red/$2.json
f=$1; T=$3; N=$4; p=$5; [ -e "$B" ] && { echo "$B exists, stop"; exit 1; }
shift 5; cp $W/$f/t-$p.json "$B"; trap 'rm -f "$B"' EXIT
bash $W/geo3/studio.sh $f Hd $T $N n-$p "$@"
