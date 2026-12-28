# zeichne.sh <folder> <template.png> <prompt name> <out name>: one picture; run again after a 429
cd /c/Projekte/machines; D=renders/hd-parts/$1; [ -f $D/$4.png ] && exit
"$LOCALAPPDATA/Google/Cloud SDK/google-cloud-sdk/platform/bundledpython/python.exe" tools/tripo-hd/gemini.py $D/$2 $D/$3.txt $D/$4.png 2>&1 | grep -E 'saved|NO IMAGE|HTTP|rror' | cut -c1-200
