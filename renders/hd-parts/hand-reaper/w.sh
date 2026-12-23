#!/bin/bash
L=/c/Projekte/machines/renders/hd-parts/hand-reaper/log/lauf.txt; for i in $(seq 34); do grep -q FERTIG $L && break; sleep 5; done; grep -v "RESULT lack\|^lack\|^bau" $L | cut -c1-160
