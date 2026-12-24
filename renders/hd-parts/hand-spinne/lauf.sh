# lauf.sh <size or -> <pieces or all or -> <views>: one round: build, soft shade, paint, put together, pictures. Waits for the machine between the steps
cd /c/Projekte/machines/renders/hd-parts/hand-spinne; export W=${W:-1500}; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; S=$1; P=$2; shift 2; [ "$P" = all ] && P=
[ "$S" != - ] && { bash a.sh bau.sh $S $P; bash a.sh bau.sh ao; KARTEN=1 bash a.sh bau.sh lack; }
"$PY" setzen.py; for v in "$@"; do bash a.sh bild.sh neu C:/Projekte/machines/renders/hd-parts/probe-hand/GEO_LOCATOR_2_SPIDER_WIRED.json $v; done
