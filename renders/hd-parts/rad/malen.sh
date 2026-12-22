#!/bin/bash
# paint all five carriers anew from their baked maps, two at once
cd /c/Projekte/machines/renders/hd-parts; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
p() { (cd carrier$1/bau; "$B" -b --factory-startup --python-exit-code 1 -P modell.py -- paint > malen.log 2>&1; grep -E "RESULT|Error" malen.log | grep -v HIPEW); }
p 1 & p 2 & wait; p 3 & p 4 & wait; p 5
