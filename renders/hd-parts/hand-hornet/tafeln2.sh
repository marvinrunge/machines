#!/bin/bash
# tafeln2.sh   hand-hornet-flug.png and hand-hornet-waffen.png out of flug/ and hand-hornet-w-*
cd /c/Projekte/machines/renders/hd-parts/rad/bild
n() { NAH=$1 powershell -ExecutionPolicy Bypass -File ../../hand-hornet/nah.ps1 1000 1 $2; }
t() { powershell -ExecutionPolicy Bypass -File ../../hand-hornet/tafel.ps1 "$@"; }
F=../../hand-hornet/flug; L=()
f() { n ../../hand-hornet/nah-$1 $F/$1:$2; L+=("../../hand-hornet/nah-$1=$3"); }
S=0.22:0.10:0.7835:1.0
f 0-ruhe $S "Ruhe: 0 Grad"; f 1-anfahrt-03 $S "Anfahrt nach 0,3 s: 21 Grad vor"; f 1-anfahrt-08 $S "Anfahrt nach 0,8 s: 40 Grad vor"; f 2-flug-30 $S "Weiterflug: 16 Grad vor"
f 2-flug-schraeg $S "Weiterflug von schräg vorn"; f 3-bremsen-045 $S "Bremsen: 28 Grad zurück"; f 3-steht $S "steht wieder: 0 Grad"; f 4-rueckwaerts-08 $S "Rückwärts: 40 Grad zurück"
f 5-drehen-plus $S "Drehen: gegenläufig, 29 Grad"; f 5-drehen-minus $S "Drehen andersherum"; f 6-schub-vor-025 $S "Nachbrenner nach vorn: 39 Grad"; f 8-schub-zurueck-035 $S "Nachbrenner nach hinten: 40 Grad"
f 9-schuss-links-05 0:0.35:0.5:1.0 "Schuss links"; f 9-schuss-rechts-05 0:0.35:0.5:1.0 "Schuss rechts"; f 9-schuss-mitte-09 0:0.35:0.5:1.0 "Schuss Hinterleib"
t hand-hornet-flug 700 4 "Hornet C als Held in Wired: Triebwerke drehen sich in Fahrtrichtung" "${L[@]}"
A=(); w() { A+=("hand-hornet-w-$1-0=$2" "hand-hornet-w-$1-150=von hinten"); }
w leer "alle Plätze leer"; w plasma "2 Plasmagewehre, Schwerer Bolter"; w flamme "Flammenwerfer, Elektro, Raketen 5"; w puls "Pulsgewehr, Autokanone, Plasmakanone"; w bolter "nur links Bolter, Pulskanone"; w nurlinks "nur rechts Bolter, Raketen 4"
t hand-hornet-waffen 700 4 "Hornet C: Waffen, wie Wired sie zusammensetzt" "${A[@]}"
rm -f ../../hand-hornet/nah-*.png
