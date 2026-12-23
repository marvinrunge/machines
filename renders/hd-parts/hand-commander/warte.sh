#!/bin/bash
# warte.sh: waits up to 170 s for log/lauf.txt to end with ENDE, then shows it
f=/c/Projekte/machines/renders/hd-parts/hand-commander/log/lauf.txt; for i in $(seq 1 165); do grep -aq "^ENDE" $f && break; sleep 1; done; grep -av "RESULT weit\|RESULT lack\|old meshes" $f | cut -c1-200
