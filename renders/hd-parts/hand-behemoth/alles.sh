#!/bin/bash
# alles.sh <size>: runde.sh, then ende.sh
cd /c/Projekte/machines/renders/hd-parts/hand-behemoth; bash runde.sh $1 && bash ende.sh; echo SCHLUSS
