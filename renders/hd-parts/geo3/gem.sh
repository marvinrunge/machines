#!/bin/bash
# gem.sh "<folder> <template> <prompt> <out>" ...: one after the other, again after "no answer" (the model is busy)
cd /c/Projekte/machines/renders/hd-parts
for x in "$@"; do set -- $x; for k in 1 2 3 4 5 6; do bash geo3/run.sh $1 $2 $3 $4; [ -f $1/$4.png ] && break; sleep 30; done; done
