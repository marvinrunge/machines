#!/bin/bash
# start.sh <step>...: lauf.sh with its output in log/lauf.txt, which ends with ENDE; the raw Studio folders go afterwards
cd /c/Projekte/machines/renders/hd-parts/hand-knight3; export PYTHONUNBUFFERED=1; bash lauf.sh "$@" > log/lauf.txt 2>&1; rm -rf ../rad/bild/hand-knight3-roh-*; echo ENDE >> log/lauf.txt
