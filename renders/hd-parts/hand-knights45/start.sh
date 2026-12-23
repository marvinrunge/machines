#!/bin/bash
# start.sh <step>...: lauf.sh with its output in log/lauf.txt, which ends with ENDE (warte.sh waits for it); the raw Studio folders go afterwards
cd /c/Projekte/machines/renders/hd-parts/hand-knights45; bash lauf.sh "$@" > log/lauf.txt 2>&1; rm -rf ../rad/bild/hand-knights45-roh-*; echo ENDE >> log/lauf.txt
