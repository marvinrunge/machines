# reihe.sh <folder>:<sheet>:<name> ...   one after the other, again while the service is full (a refused call costs nothing)
cd /c/Projekte/machines/renders/hd-parts
for j in "$@"; do IFS=: read d s n <<< "$j"; for t in 1 2 3 4 5; do [ -e $d/$n.png ] && break; bash labtech2/zeichne.sh $d $s $n $n; done; done
