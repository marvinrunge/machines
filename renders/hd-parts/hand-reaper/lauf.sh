#!/bin/bash
cd /c/Projekte/machines/renders/hd-parts/hand-reaper; bash m.sh "$@" > log/lauf.txt 2>&1; echo FERTIG >> log/lauf.txt
