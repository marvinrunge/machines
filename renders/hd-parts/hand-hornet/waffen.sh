#!/bin/bash
# waffen.sh   the Hornet composed by HeroRig with four loadouts and empty mounts -> rad/bild/hand-hornet-w-*.png
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
cd /c/Projekte/machines; H=C:/Projekte/machines/renders/hd-parts
s() { for t in 0 150; do MACHINES_LOOK=Hd MACHINES_HERO_TURN=$t MACHINES_HERO_SHOT=$H/rad/bild/hand-hornet-w-$1-$t.png,boss3,$2 MACHINES_HD_TRIAL=$H/probe-hand/bild-hand-hornet-C "$PY" renders/hd-parts/rad/schwer.py $H/hand-hornet/w-$1-$t.log "$G" --path game
 echo "$1 $t"; grep "ERROR\|hero:" $H/hand-hornet/w-$1-$t.log | grep -v "leaked\|RID" | head -5; done; }
s leer -,-,-
s plasma PLASMA_RIFLE,PLASMA_RIFLE,HEAVY_BOLTER1
s flamme FLAME_THROWER2,ELECTRIC_CHARGE,MULTI_LAUNCHER5
s puls PULSE_RIFLE,AUTO_CANNON,PLASMA_CANNON1
s bolter BOLTER,-,PULSE_CANNON
s nurlinks -,BOLTER,MULTI_LAUNCHER4
