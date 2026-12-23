#!/bin/bash
# runde.sh <size or -> [views]: hulls of the 4, the 5 and the Titan, shade, paint, all three machines and their pictures; "-" = built and shaded already
cd /c/Projekte/machines/renders/hd-parts/hand-behemoth; V=${2:-35_25,215_20,0_5,90_5}
[ "$1" = - ] || bash los.sh bau=$1:arm,hull4,hull5,hull6 ao || exit 1
bash los.sh setzen && bash titan.sh ao && bash los.sh lack:arm,hull4,hull5,hull6 setzen bild=$V && bash titan.sh setzen && grep "RESULT after" log/titan.log || exit 1
RACES=1 bash titan.sh bild=hand-behemoth/log/titan:a:Hd:${V%%,*}; bash titan.sh bild=hand-behemoth/log/titan:a:Hd:${V#*,} bild=hand-behemoth/log/leer:leer:Hd:35_25; echo ENDE
