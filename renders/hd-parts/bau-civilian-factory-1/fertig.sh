# fertig.sh <folder> <pieces to build> <pieces to paint> <pieces to shade> <last steps..>: final build at 2048, then the building's own intermediates go. Stops below 8 GB
cd C:/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; F=$1; B=$2; L=$3; A=$4; shift 4
free=$(df -BG /c | tail -1 | awk '{print $4}' | tr -d G); [ "$free" -lt 8 ] && { echo "end disk $free" > $F/log.txt; exit 9; }
"$PY" bau-teile/bau.py $F bau=2048:$B lack:$L setzen ao:$A lack:$L setzen "$@" > $F/log.txt 2>&1; c=$?
case $F in bau-civilian-factory-[135]|bau-civilian-lab-3|bau-garrison-1) [ $c = 0 ] && find $F -type f \( -name karten.npz -o -name karten2.npz -o -name weit.npy \) -delete; rm -rf $F/studio;; esac
echo "end $c $(df -h /c | tail -1 | awk '{print $4}') free, $(du -sm $F | cut -f1) MB" >> $F/log.txt; exit $c
