#!/bin/bash
# bild.sh <h|w> <az_el>...   Studio pictures of one of the two in the HD look -> rad/bild/hand-harvester-neu<h|w>-<5|6>-<az_el>.png
cd /c/Projekte/machines/renders/hd-parts; m=$1; shift; [ $m = h ] && n=5 || n=6; T=C:/Projekte/machines/renders/hd-parts/probe-hand/bild-hand-harvester-$m; mkdir -p $T; cp probe-hand/AGGRESSOR_{3,${n}}_ASSASSIN_LR_PLASMA_RIFLE_X2.json $T/
one() { bash hand-harvester/studio.sh Hd hand-harvester-neu$m $1 $T; for f in rad/bild/hand-harvester-neu$m-[0-9]-$1.png; do case $f in *neu$m-$n-*) ;; *) rm $f;; esac; done; }
while [ -n "$1" ]; do one $1 & [ -n "$2" ] && { one $2 & shift; }; wait; shift; done
