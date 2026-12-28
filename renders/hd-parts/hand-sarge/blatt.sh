#!/bin/bash
# blatt.sh: the finished sheets out of the single pictures
B=C:/Projekte/machines/renders/hd-parts/rad/bild; S=$B/hand-sarge; E=C:/Projekte/machines/renders/concepts/endgame; K="bash /c/Projekte/machines/renders/hd-parts/hand-sarge/k.sh"
f() { for v in 35_25 215_20 0_5 90_5; do echo $S-$1-$2-$v.png; done; }
$K $S.png 4 900 $(f vor 4) $(f haupt 4) $(f vor 5) $(f haupt 5)
v=35_25; $K $S-vergleich.png 4 900 $E/sarge/sarge-a.png $S-jetzt-4-$v.png $S-vor-4-$v.png $S-paarv-4-$v.png $E/sarge/sarge-c.png $S-jetzt-4-$v.png $S-haupt-4-$v.png $S-paar-4-$v.png $E/oldiron/oldiron-b.png $S-jetzt-5-$v.png $S-vor-5-$v.png $S-paarv-5-$v.png $E/oldiron/oldiron-d.png $S-jetzt-5-$v.png $S-haupt-5-$v.png $S-paar-5-$v.png
$K $S-drehung.png 4 900 $S-drehv-4-$v.png $S-dreh-4-$v.png $S-drehv-5-$v.png $S-dreh-5-$v.png $S-drehv-4-215_20.png $S-dreh-4-215_20.png $S-drehv-5-215_20.png $S-dreh-5-215_20.png
[ -f $S-roh-vor-35_25/grunt/grunt-4-races.png ] && $K $S-rassen.png 4 1200 $S-roh-vor-$v/grunt/grunt-4-races.png $S-roh-haupt-$v/grunt/grunt-4-races.png $S-roh-vor-$v/grunt/grunt-5-races.png $S-roh-haupt-$v/grunt/grunt-5-races.png
