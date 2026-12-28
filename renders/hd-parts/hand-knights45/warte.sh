#!/bin/bash
# warte.sh: waits up to 165 s for lauf.sh's log/lauf.txt to end with ENDE, then shows it
f=/c/Projekte/machines/renders/hd-parts/hand-knights45/log/lauf.txt
for i in $(seq 1 75); do grep -q "^ENDE" $f 2>/dev/null && break; sleep 1; done; cut -c1-230 $f
