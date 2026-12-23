# lauf.sh <folder> <size> <pieces to build> <pieces to paint> [last steps..]: the whole chain for one building, log in <folder>/log.txt
cd C:/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; F=$1; S=$2; B=$3; shift 3
"$PY" bau-teile/bau.py $F bau=$S:$B lack:$B setzen ao:$B lack:$B setzen "$@" > $F/log.txt 2>&1; echo "end $? $(df -h /c | tail -1 | awk '{print $4}') free" >> $F/log.txt; tail -1 $F/log.txt
