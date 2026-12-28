# run.sh <template> <prompt> <out>   (one Gemini pass, about 0.14 $)
cd /c/Projekte/machines
"$LOCALAPPDATA/Google/Cloud SDK/google-cloud-sdk/platform/bundledpython/python.exe" tools/tripo-hd/gemini.py renders/hd-parts/ballista3/$1.png renders/hd-parts/ballista3/$2.txt renders/hd-parts/ballista3/$3.png 2>&1 | tail -2
