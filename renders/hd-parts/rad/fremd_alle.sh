#!/bin/bash
# fremd_alle.sh <texture>...: our finish for painted textures, three Blenders at once -> classic/meshy/textures/<texture>-lack; log rad/fremd/<n>.log
cd /c/Projekte/machines/renders/hd-parts; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; mkdir -p rad/fremd; N=${N:-3}; T=("$@")
for ((i = 0; i < N; i++)); do L=(); for ((k = i; k < ${#T[@]}; k += N)); do L+=("${T[k]}"); done
 [ ${#L[@]} -gt 0 ] && "$B" -b --factory-startup --python-exit-code 1 -P rad/fremd_karten.py -- auto "${L[@]}" > rad/fremd/$i.log 2>&1 & done; wait
cat rad/fremd/[0-$((N-1))].log | grep -E "RESULT (auto|FAILED)|Error" | grep -v HIP | cut -c1-330
