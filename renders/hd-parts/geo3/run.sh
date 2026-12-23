#!/bin/bash
# run.sh <folder> <template> <prompt> <out>   (one Gemini pass, about 0.14 $)
cd /c/Projekte/machines; d=renders/hd-parts/$1
"$LOCALAPPDATA/Google/Cloud SDK/google-cloud-sdk/platform/bundledpython/python.exe" tools/tripo-hd/gemini.py $d/$2.png $d/$3.txt $d/$4.png 2>&1 | tail -2
