# klein.sh <out> <px> <sheet:cells,...>...   cells of the "all" sheets
cd /c/Projekte/machines/renders/hd-parts/hand-sarge; B=C:/Projekte/machines/renders/hd-parts/rad/bild/hand-wired-roh; o=$1; s=$2; shift 2; rm -f log/z.txt
for a in "$@"; do f=${a%:*}; for i in $(echo ${a#*:} | tr , ' '); do echo "$B/all-$f.png|$((i%8*400))|$((i/8*456))|400|400|$f $i||" >> log/z.txt; done; done
powershell -NoProfile -ExecutionPolicy Bypass -File blatt.ps1 log/z.txt $B/$o.png 5 $s
