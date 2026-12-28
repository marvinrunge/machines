# zeigx.sh <out> <cols> <px> <x-name>...
cd /c/Projekte/machines/renders/hd-parts/hand-sarge; o=$1; c=$2; s=$3; shift 3; rm -f log/z.txt; B=C:/Projekte/machines/renders/hd-parts/rad/bild/hand-wired-roh
for a in "$@"; do echo "$B/x-$a.png|0|0|1024|1024|$a||" >> log/z.txt; done
powershell -NoProfile -ExecutionPolicy Bypass -File blatt.ps1 log/z.txt "$B/$o.png" $c $s
