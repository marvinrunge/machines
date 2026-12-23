#!/bin/bash
# warte.sh [lines]   waits at most 165 s for ENDE in log/lauf.txt, then shows its end
f=/c/Projekte/machines/renders/hd-parts/hand-hummel/log/lauf.txt
for i in $(seq 11); do grep -q ENDE $f && break; sleep 15; done; tail -n ${1:-20} $f | cut -c1-500
