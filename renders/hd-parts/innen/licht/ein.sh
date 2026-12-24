PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts/innen
sed 's#/licht/"; os#/licht/ein-"; os#' licht/spiel.py > licht/spiel_ein.py
r() { RASSE=$1 timeout 170 "$PY" licht/spiel_ein.py $2 alt $3; }
r Red garrison-1 0; r Red garrison-1 1; r Red lab-1-civilian 0; r Yellow lab-1-military 0; r Blue lab-3-civilian 0; r Red lab-3-military 0; r Green pod-1-ion 0; r Red smelter-3 0
