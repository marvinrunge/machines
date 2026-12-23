P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts
"$P" rad/schwer.py hand-sarge/log/spielbau.log dotnet build C:/Projekte/machines/game -v q -nologo; echo "bau $?"; grep -E " error |Fehler" hand-sarge/log/spielbau.log | head -5; echo FERTIG
