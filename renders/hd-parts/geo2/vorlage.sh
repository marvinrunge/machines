# vorlage.sh: the Geo Locator 2 without emblem plate, and all three templates at 2048
cd /c/Projekte/machines/renders/hd-parts
export MACHINES_STUDIO_HIDE_TEXTURE='logo1_b'
bash geo2/bild.sh geo2 GEO_LOCATOR 2 h Overhauled '^(fplat|[lr]_(trs|trx))$' 35,25 215,20 0,0 90,0 | grep ERROR
S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad; R=C:/Projekte/machines/renders/hd-parts; BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$BL" -b --factory-startup -P $S/tafel6.py -- $R/geo2/huelle.png 2 $(for v in 35_25 215_20 0_0 90_0; do echo $R/geo2/h-$v/geo-locator/geo-locator-2-context.png; done) | grep -i error
cat > geo2/klein.py <<'E'
"""Scale a square picture: blender -b -P klein.py -- <in> <out> <size>"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; i = bpy.data.images.load(a[0]); i.scale(int(a[2]), int(a[2])); i.filepath_raw = a[1]; i.file_format = "PNG"; i.save()
E
for d in carrier4 carrier5 geo2; do "$BL" -b --factory-startup -P geo2/klein.py -- $R/$d/huelle.png $R/$d/vorlage.png 2048 | grep -i error; done
