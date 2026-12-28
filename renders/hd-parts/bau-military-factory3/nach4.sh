# nach4.sh: second round of factory 4
cd C:/Projekte/machines/renders/hd-parts; bash bau-military-factory3/r.sh bau-military-factory4 bau=2048:maul,rumpf,deck,turm lack setzen ao lack setzen sicht bild=35_25,35_40,215_30,0_8,90_10 rassen=35_25 > /dev/null; tail -1 bau-military-factory4/log.txt; rm -f bau-military-factory4/*/bau/karten.npz
