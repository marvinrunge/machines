# stand.sh <file> <pattern>: waits up to 170 s for the pattern, then shows the logs of the match pictures
cd C:/Projekte/machines/renders/hd-parts; bash bau-military-factory3/warte.sh "$1" "$2" 41 | tail -2; for i in 2 3 4; do echo "$i: $(tail -n 2 bau-military-factory3/spiele$i.txt 2>/dev/null | cut -c1-120 | tr '\n' '|')"; done
