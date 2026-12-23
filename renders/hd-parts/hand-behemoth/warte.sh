#!/bin/bash
# warte.sh <pattern> <file>: up to 105 s, then the last lines
cd /c/Projekte/machines/renders/hd-parts/hand-behemoth; for i in $(seq 21); do grep -qE "$1" $2 2>/dev/null && break; sleep 5; done; date +%H:%M; tail -n ${3:-6} $2 | cut -c1-190
