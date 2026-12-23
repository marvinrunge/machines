cd /c/Projekte/machines/renders/hd-parts/ballista3
P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B=/c/Projekte/machines/classic/built/models/red
for x in "VORTEX hull 35_25 215_20 0_0 90_0 180_0" "VORTEX wheel 35_25 215_20 0_0 90_0" "VORTEX gun 35_25 215_20 0_0 90_0 180_0 0_85" "MULTI_LAUNCHER1 gun 35_25 215_20 0_0 90_0 180_0 0_85"; do set -- $x; l=$1; k=$2; shift 2
"$P" nackt.py $l $k; "$P" /c/Projekte/machines/tools/tripo-hd/flat_parts.py $B/AGGRESSOR_3_BALLISTA_T_$l.json | tail -1; bash studio.sh Hd $l n-$k-$l "$@"; mv $B/AGGRESSOR_3_BALLISTA_T_$l.json ./temp-$k-$l.json; done
bash sheet.sh t1 6 n-hull-VORTEX-{35_25,215_20,0_0,90_0,180_0} n-wheel-VORTEX-{35_25,215_20,0_0,90_0} n-gun-VORTEX-{35_25,215_20,0_0,90_0,180_0,0_85} n-gun-MULTI_LAUNCHER1-{35_25,215_20,0_0,90_0,180_0,0_85}
ls *.png; ls $B | grep BALLISTA
