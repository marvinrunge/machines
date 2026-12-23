#!/bin/bash
# warte.sh <n>   waits up to 165 s until n chains of alles.sh are through, then shows what is new
cd /c/Projekte/machines/renders/hd-parts/hand-harvester
for i in $(seq 33); do [ $(grep -c ^fertig log/alles.txt) -ge $1 ] && break; sleep 5; done; date +%T; grep -c ^fertig log/alles.txt; tail -n 3 log/alles.txt | cut -c1-120
