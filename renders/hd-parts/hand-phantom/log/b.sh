#!/bin/bash
# blatt.sh: the labelled sheets out of the single pictures
W='C:\Projekte\machines\renders\hd-parts\rad\bild\hand-phantom'; L='C:\Projekte\machines\renders\hd-parts\hand-phantom\log\liste.txt'; cd /c/Projekte/machines/renders/hd-parts/hand-phantom
t() { powershell -ExecutionPolicy Bypass -File ../hand-alle/tafel.ps1 "$W$1.png" $2 $3 "$L"; }
printf '%s\n' "$W-neu-35_25.png|Phantom, von vorn rechts" "$W-neu-215_20.png|von hinten" "$W-neu-0_5.png|von vorn" "$W-neu-90_5.png|von der Seite" > log/liste.txt; t "" 4 1100
for v in "" -vorn; do for x in "leer|ohne Waffen: Halterung geschlossen" "plasma|Plasmagewehre" "puls|Pulsgewehre" "auto|Schnellfeuerkanonen" "bolter|Schwere Bolter"; do l="${x#*|}"; [ -n "$v" ] && l="$l, von vorn"; echo "$W-held-${x%%|*}$v.png|$l"; done; done > log/liste.txt; t -waffen 5 900
printf '%s\n' 'C:\Projekte\machines\renders\concepts\endgame\phantom\phantom-g.png|Zeichnung' "$W-alt-35_25.png|Original" "$W-neu-35_25.png|neu gebaut" "$W-paar-35_25.png|neben dem Spy Locator 5" > log/liste.txt; t -vergleich 4 1100
R="$W-roh-neu-35_25\\spy-locator\\spy-locator-6-races.png"; printf '%s\n' "$R|Rot|.03;.01;.46;.46" "$R|Blau|.50;.01;.46;.46" "$R|Grün|.03;.51;.46;.46" "$R|Gelb|.50;.51;.46;.46" > log/liste.txt; t -rassen 4 1100
