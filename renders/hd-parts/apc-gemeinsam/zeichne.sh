# zeichne.sh <apcN> <template> <name> ... : one after another
P="$LOCALAPPDATA/Google/Cloud SDK/google-cloud-sdk/platform/bundledpython/python.exe"; cd /c/Projekte/machines; D=renders/hd-parts/$1; shift
while [ $# -gt 1 ]; do [ -f $D/$2.png ] || "$P" tools/tripo-hd/gemini.py $D/$1.png $D/$2.txt $D/$2.png | grep -E 'saved|NO IMAGE|HTTP'; shift 2; done
