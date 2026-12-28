#!/bin/bash
# tafeln.sh   the four delivery sheets out of the pictures lauf.sh and s.sh made
cd /c/Projekte/machines/renders/hd-parts/rad/bild; N=hand-hornet; I=ADMINISTRATOR_3_BOSS_T_WASP_LIGHT_STING
t() { powershell -ExecutionPolicy Bypass -File ../../hand-hornet/tafel.ps1 "$@"; }
C=../../../concepts/endgame/hornet
t $N 1000 4 "Hornet, von Hand gebaut: oben Fassung C, unten Variante A" "$N-C-35_25=C, schräg vorn" "$N-C-215_20=C, schräg hinten" "$N-C-0_5=C, vorn" "$N-C-90_5=C, Seite" "$N-A-35_25=A, schräg vorn" "$N-A-215_20=A, schräg hinten" "$N-A-0_5=A, vorn" "$N-A-90_5=A, Seite"
t $N-vergleich 900 3 "Hornet: Zeichnung, Original, neu gebaut; unten im gleichen Maßstab neben dem Boss 2" "$C/hornet-c=Zeichnung C" "$N-O-35_25=Original (Wired-Modell)" "$N-C-35_25=neu gebaut, Fassung C" "$C/hornet-a=Zeichnung A" "$N-O-0_5=Original, vorn" "$N-A-35_25=neu gebaut, Variante A" "$N-roh-C-0_5/boss/boss-2-context=Boss 2, 13,5 m breit=13.52" "$N-C-0_5=Hornet C, 15,4 m breit=15.42" "$N-A-0_5=Hornet Variante A, 15,4 m breit=15.42"
t $N-kippen 900 4 "Hornet: Triebwerke in Ruhe und 40 Grad nach vorn gekippt" "$N-C-90_5=C, Ruhe" "$N-kippC-90_5=C, 40 Grad" "$N-C-35_25=C, Ruhe" "$N-kippC-35_25=C, 40 Grad" "$N-A-90_5=A, Ruhe" "$N-kippA-90_5=A, 40 Grad" "$N-A-35_25=A, Ruhe" "$N-kippA-35_25=A, 40 Grad"
L=(); for w in C A; do n=0; for q in Rot:0:0:0.5:0.465 Blau:0.5:0:1:0.465 Grün:0:0.5:0.5:0.965 Gelb:0.5:0.5:1:0.965; do n=$((n+1)); NAH=$N-farbe-$w$n powershell -ExecutionPolicy Bypass -File ../../hand-hornet/nah.ps1 1000 1 $N-roh-$w-35_25/boss/boss-3-races:${q#*:}; L+=("$N-farbe-$w$n=$w, ${q%%:*}"); done; done
t $N-rassen 900 4 "Hornet in den vier Farben: oben Fassung C, unten Variante A" "${L[@]}"
