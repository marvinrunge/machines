#!/bin/bash
# tafel.sh <out.png> <columns> <px> < list
cd /c/Projekte/machines/renders/hd-parts; t=hand-alle/log/liste-$$.txt; cat > $t; powershell -NoProfile -ExecutionPolicy Bypass -File hand-alle/tafel.ps1 "$1" $2 $3 $t 2>&1 | head -5 | cut -c1-300; rm $t
