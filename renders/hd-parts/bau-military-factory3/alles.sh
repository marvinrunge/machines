# alles.sh: the clay check of factory 4, then the four buildings that are left, then factory 3's races in the owner's colours
cd C:/Projekte/machines/renders/hd-parts; bash bau-military-factory3/ton.sh bau-military-factory4 > /dev/null; grep -qE "Traceback|Error" bau-military-factory3/ton.txt && { echo "CLAY FAILED"; exit 1; }
bash bau-military-factory3/ende.sh lab1 lab3 factory4 factory5; echo ALLES
