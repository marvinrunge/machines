# zeichne.sh <folder> <sheet> <prompt> <out>
cd /c/Projekte/machines; W=renders/hd-parts/$1; "$LOCALAPPDATA/Google/Cloud SDK/google-cloud-sdk/platform/bundledpython/python.exe" tools/tripo-hd/gemini.py $W/$2.png $W/$3.txt $W/$4.png 2>&1 | tail -2
