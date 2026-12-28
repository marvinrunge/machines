#!/bin/bash
# alle.sh: rein + paint + light for every family but Dozer (done), Behemoth, Knight 3 (clean already) and Thresher (not ours)
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; M="$PY"
go() { "$M" hand-alle/malen.py mal "$@"; }
go grunt1 grunt2 grunt3 bolter hbolter
go hand-builder/hull hand-builder/arm hand-ballista/{hull3,hull4,mult,mult2,vortex}
go hand-reaper/{rumpf,bein,gatling,plasma}; "$M" hand-alle/malen.py licht hand-reaper
go hand-overseer/{rumpf2,rumpf3,bein,puls,super}; "$M" hand-alle/malen.py licht hand-overseer
go hand-knights45/{knight4,knight5,duese,multi,plasma}; "$M" hand-alle/malen.py licht hand-knights45
go hand-gruntwaffen/{elektro,flamme}; "$M" hand-alle/malen.py licht hand-gruntwaffen
go hand-geo1/{rumpf,bein,klinge}
go hand-boss/{duese,rotor,rumpf1,licht,metall,rumpf2,bombe}; "$M" hand-alle/malen.py licht hand-boss
go hand-commander/{rumpf4,multi,verrat,super,puls,rumpf5,duese5}; "$M" hand-alle/malen.py licht hand-commander
echo ENDE
