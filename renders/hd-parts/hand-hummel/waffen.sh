#!/bin/bash
# waffen.sh   the bumblebee composed by HeroRig with several loadouts and empty mounts (left, right, top, auto1, auto2, auto3) -> rad/bild/hand-hummel-w-*.png
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
cd /c/Projekte/machines; H=C:/Projekte/machines/renders/hd-parts; T=$H/probe-hand/bild-hand-hummel-spiel; mkdir -p $T; cp $H/probe-hand/ADMINISTRATOR_4_BOSS.json $T/
s() { for t in 0 150; do MACHINES_LOOK=Hd MACHINES_HERO_TURN=$t MACHINES_HERO_SHOT=$H/rad/bild/hand-hummel-w-$1-$t.png,boss4,$2 MACHINES_HD_TRIAL=$T "$PY" renders/hd-parts/rad/schwer.py $H/hand-hummel/log/w-$1-$t.log "$G" --path game
 echo "$1 $t"; grep "ERROR\|hero:" $H/hand-hummel/log/w-$1-$t.log | grep -v "leaked\|RID" | head -5; done; }
s leer -,-,-,-,-,-
s plasma PLASMA_CANNON1,PLASMA_CANNON1,HEAVY_BOLTER1,MULTI_LAUNCHER3,MULTI_LAUNCHER3,AUTO_CANNON
s puls PULSE_CANNON,HEAVY_BOLTER2,PLASMA_CANNON1,MULTI_LAUNCHER5,HEAVY_BOLTER1,BOLTER
