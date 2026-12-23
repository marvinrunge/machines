# nach.sh: second round: lab 3 with its corrections, factory 3's pictures in the owner's colours
cd C:/Projekte/machines/renders/hd-parts; N="bild=35_25,35_40,215_30,0_8,90_10"
bash bau-military-factory3/r.sh bau-military-lab3 bau=2048 lack setzen ao lack setzen sicht $N offen=0_8 rassen=35_40 > /dev/null; tail -1 bau-military-lab3/log.txt; rm -f bau-military-lab3/*/bau/karten.npz
bash bau-military-factory3/r.sh bau-military-factory3 $N rassen=35_25 > /dev/null; tail -1 bau-military-factory3/log.txt
