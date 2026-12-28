# geduld.sh <fertig.sh's arguments>: again whenever the queue had no free slot for 50 minutes (six times at most)
cd C:/Projekte/machines/renders/hd-parts
for i in 1 2 3 4 5 6; do bash bau-civilian-factory-1/fertig.sh "$@"; c=$?; grep -q "no free slot" $1/log.txt || exit $c; done; exit 1
