#!/bin/bash
# turm_pruef.sh [ao]: shade each part, repaint, then the Studio: the seven originals' places and Wired's four (put in the Gatling's and the flame tower's place, then back)
cd /c/Projekte/machines/renders/hd-parts; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; M=C:/Projekte/machines/classic/built/models/red/MISSILE_EMPLACEMENT_
if [ "$1" = ao ]; then
  one() { "$B" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- "${M}$2.json" 1.5 "$1:$3=$4" > "$1/bau/ao.log" 2>&1; echo "$1 ao $?"; }
  one turm1 1_TURRET_T_FLAME_THROWER1 emplacement-turret-1 hip,body,gun & one turm2 2_TURRET_LR_AUTO_CANNON_X2 emplacement-turret-2 hip,body,r_shoulder & one turm3 3_TURRET_LR_PULSE_RIFLE_X2 emplacement-turret-3 hip,body,r_shoulder & wait
  one wacht3 3_SENTRY_LR_MULTI_LAUNCHER5_X2 emplacement-sentry-3 hip,body & one wacht4 4_SENTRY_LR_MULTI_LAUNCHER6_X2 emplacement-sentry-4 hip,body,mult6.cdf & one raketen4 4_LAUNCHER_LR_LARGE_MISSILE_X2 emplacement-launcher-4 hip,body,r_gun & wait
  bash rad/lackiere.sh -k turm1 turm2 turm3 wacht3 wacht4 raketen4
fi
V="35_25 215_20 0_5 90_10"
for t in TURRET SENTRY LAUNCHER; do bash rad/studio.sh $t neu$t Hd $V > rad/bild/neu$t.log 2>&1; echo "$t errors $(grep -c ERROR rad/bild/neu$t.log)"; done
G=${M}2_TURRET_LR_AUTO_CANNON_X2.json; F=${M}1_TURRET_T_FLAME_THROWER1.json; cp "$G" rad/bild/g2.json; cp "$F" rad/bild/g1.json
back() { cp rad/bild/g2.json "$G"; cp rad/bild/g1.json "$F"; }; trap back EXIT
cp "${M}1_TURRET_T_ELECTRIC_CHARGE.json" "$F"
for w in LR_BOLTER_X2 LR_HEAVY_BOLTER1_X2 LR_PLASMA_RIFLE_X2; do cp "${M}2_TURRET_$w.json" "$G"; bash rad/studio.sh TURRET um$w Hd $V > rad/bild/um$w.log 2>&1; echo "$w errors $(grep -c ERROR rad/bild/um$w.log)"; done
