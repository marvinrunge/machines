#!/bin/bash
# ende.sh: all last pictures (views, cannons, composed cannon loadout walking, walk from two sides, story gait, size beside the Reaper 3, races)
cd /c/Projekte/machines/renders/hd-parts/hand-thresher; I=AGGRESSOR_4_ASSASSIN_LR
bash s.sh plasma Original 35_25; bash posebild.sh 35_10 paar
bash s.sh plasma Hd 0_0 90_0; bash s.sh kanone Hd 35_25 0_0
bash gang.sh ${I}_AUTO_CANNON_X2 4 35,20 kanone; bash gang.sh ${I}_PLASMA_RIFLE_X2 12 60,10 vorn; bash gang.sh ${I}_PLASMA_RIFLE_X2 12 200,5 hinten
for s in "1 0 0" "5 0 0" "0 0 .6"; do bash pose.sh $s | grep -v "hinge\|rest:"; done
RACES=1 bash s.sh plasma Hd 35_25; echo fertig
