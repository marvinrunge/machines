# zeig.sh <out> <cols> <px> <picture:row>...  the cells of the "batteries" pages without labels, for looking
cd /c/Projekte/machines/renders/hd-parts/hand-sarge; o=$1; c=$2; s=$3; shift 3; rm -f log/z.txt
for a in "$@"; do r=${a#*:}; echo "C:/Projekte/machines/renders/hd-parts/rad/bild/hand-wired-roh/${a%:*}.png|0|$((64 + r*620))|560|560|" >> log/z.txt; done
powershell -NoProfile -ExecutionPolicy Bypass -File blatt.ps1 log/z.txt "C:/Projekte/machines/renders/hd-parts/rad/bild/hand-wired-roh/$o.png" $c $s
