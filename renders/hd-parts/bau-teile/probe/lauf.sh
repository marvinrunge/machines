# the parts' trial, painted: builds at 1024, paints, picture probe/probe-lack.png
cd "$(dirname "$0")/.."; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; mkdir -p probe/bau
echo '{"teile": {"probe": {"textur": "bau-teile-probe", "klein": 1.2, "gross": 3.2}}}' > bau.json      # bau_lack reads it
b() { "$P" ../rad/schwer.py probe/$1.log "$B" -b --factory-startup --python-exit-code 1 -P "${@:2}"; grep -E "RESULT|Error" probe/$1.log; }
b bau probe/modell.py -- ${1:-1024}; b lack bau_lack.py -- bau-teile probe; b bild probe/bild.py; rm bau.json; echo FERTIG
