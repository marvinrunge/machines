cd /c/Projekte/machines/renders/hd-parts; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad/leer
bash hand-wired/schuss.sh wired-neu 0; TRIAL=$S bash hand-wired/schuss.sh wired-bisher 0 red 1; bash hand-wired/schuss.sh wired-hinten 160 red 1; echo ENDE1
for r in blue green yellow; do bash hand-wired/schuss.sh wired-$r 0 $r 1; done; MACHINES_HERO_RISE=45 bash hand-wired/schuss.sh wired-oben -20 red 1; echo ENDE2
