#!/bin/bash
# dann.sh <pattern that ends the running log/lauf2.txt> <step>...: waits for it, then start.sh with the steps
f=/c/Projekte/machines/renders/hd-parts/hand-knight3/log/lauf2.txt; p=$1; shift
for i in $(seq 1 3000); do grep -q "$p" $f && break; grep -q "stopped after" $f && exit 1; sleep 1; done; bash /c/Projekte/machines/renders/hd-parts/hand-knight3/start.sh "$@"
