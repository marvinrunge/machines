# zeichne.sh <template> <name> ... : one after another, each tried again until it is there (a 429 costs nothing)
P="$LOCALAPPDATA/Google/Cloud SDK/google-cloud-sdk/platform/bundledpython/python.exe"; D=renders/hd-parts/ballista4; cd /c/Projekte/machines
while [ $# -gt 1 ]; do for t in 1 2 3 4; do [ -f $D/$2.png ] || { "$P" tools/tripo-hd/gemini.py $D/$1.png $D/$2.txt $D/$2.png | grep -E 'saved|NO IMAGE|HTTP'; }; done; shift 2; done
