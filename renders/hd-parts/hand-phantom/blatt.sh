#!/bin/bash
# blatt.sh: the labelled sheets out of the single pictures
W='C:\Projekte\machines\renders\hd-parts\rad\bild\hand-phantom'; L='C:\Projekte\machines\renders\hd-parts\hand-phantom\log\liste.txt'; cd /c/Projekte/machines/renders/hd-parts/hand-phantom
t() { powershell -ExecutionPolicy Bypass -File ../hand-alle/tafel.ps1 "$W$1.png" $2 $3 "$L"; }
printf '%s\n' "$W-neu-35_25.png|Phantom, von vorn rechts" "$W-neu-215_20.png|von hinten" "$W-neu-0_5.png|von vorn" "$W-neu-90_5.png|von der Seite" > log/liste.txt; t "" 4 1100
g() { for v in "" -vorn; do for x in "$@"; do l="${x#*|}"; [ -n "$v" ] && l="$l, vorn"; echo "$W-held-${x%%|*}$v.png|$l|.1;.03;.8;.94"; done; done; }
{ g "leer|ohne Waffen" "PLASMA_RIFLE|Plasmagewehre" "PULSE_RIFLE|Pulsgewehre" "AUTO_CANNON|Schnellfeuerkanonen" "BOLTER|Bolter" "ELECTRIC_CHARGE|Elektrische Ladung" "FLAME_THROWER2|Flammenwerfer"
 g "HEAVY_BOLTER1|Schwere Bolter 1" "HEAVY_BOLTER2|Schwere Bolter 2" "PLASMA_CANNON1|Plasmakanonen" "PULSE_CANNON|Pulskanonen" "MULTI_LAUNCHER3|Raketenwerfer 3" "MULTI_LAUNCHER4|Raketenwerfer 4" "MULTI_LAUNCHER5|Raketenwerfer 5"; } > log/liste.txt; t -waffen 7 640
printf '%s\n' 'C:\Projekte\machines\renders\concepts\endgame\phantom\phantom-g.png|Zeichnung' "$W-alt-35_25.png|Original" "$W-neu-35_25.png|neu gebaut" "$W-paar-35_25.png|neben dem Spy Locator 5" > log/liste.txt; t -vergleich 4 1100
R="$W-roh-neu-35_25\\spy-locator\\spy-locator-6-races.png"; printf '%s\n' "$R|Rot|.03;.01;.46;.46" "$R|Blau|.50;.01;.46;.46" "$R|Grün|.03;.51;.46;.46" "$R|Gelb|.50;.51;.46;.46" > log/liste.txt; t -rassen 4 1100
