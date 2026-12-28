#!/bin/bash
# The Behemoth 5 in red, from the project's root. Needs rumpf.npz (backen.py -- rumpf, from m-rumpf, Meshy 7.5) and schiene.npz
# (schiene.py). -q: textures stay (no matt_paint).  Steps: tracks (belt_overhauled + tread-plates, co256 skirt with the Dozer's
# drawing and sculpt_fields), the Builder 3's arms (arme.py), the Builder 3's eye box (carry_piece.py), hull + rails (bauen.py).
W=C:/Projekte/machines/renders/hd-parts/behemoth5/bau; T=tools/tripo-hd; ID=CONSTRUCTOR_5_BEHEMOTH; J=classic/built/models/red/$ID.json
D=renders/hd-parts/CONSTRUCTOR_1_DOZER/blech
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
r(){ "$B" -b --factory-startup --python-exit-code 1 "$@" 2>&1 | grep -E "trs|written|rough|Error|line [0-9]"; }
if [ "$1" != "-q" ]; then r -P $T/matt_paint.py -- classic/meshy/textures/constructor-5-behemoth-hull classic/meshy/textures/constructor-5-behemoth-rails; fi
cp classic/remake/models/red/$ID.json $J
"$BP" $T/belt_overhauled.py classic $ID 0.1 0.3 | tail -n 3 || exit 1
r -P $W/paint_skirts_nur_uv.py -- classic $ID $D skirts-co256          # the finished co256 maps, the plates' UVs only
sed -i 's#meshy/textures/tread/#meshy/textures/tread-plates/#g' $J
r -P $T/sculpt_fields.py -- classic $ID skirts-co256
cp $J $W/ketten.json
"$BP" $W/arme.py $J || exit 1
"$BP" $T/carry_piece.py classic CONSTRUCTOR_3_BUILDER $ID fplat | tail -n 1 || exit 1
"$BP" $W/bauen.py $J || exit 1
"$BP" $T/flat_parts.py $J | tail -n 1
