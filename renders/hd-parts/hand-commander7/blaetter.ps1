$b = 'C:\Projekte\machines\renders\hd-parts\hand-commander7\blatt.ps1'; $m = 'hand-commander7'; $r = "$m-roh-rassen"; $ue = [char]0xFC; $ss = [char]0xDF
& $b $m 2 1100 "$m-haupt-35_25=Commander_7_vorn_rechts" "$m-haupt-215_20=Commander_7_hinten_links" "$m-haupt-0_5=Commander_7_von_vorn" "$m-haupt-90_5=Commander_7_von_der_Seite"
& $b "$m-vergleich" 3 1200 'C:\Projekte\machines\renders\concepts\endgame\hive\commander7-a.png=Zeichnung' "$m-haupt-35_-12=neu_gebaut" "$m-reihe-35_15=neu,_neben_Marshal_und_Commander_5"
& $b "$m-rassen" 2 1000 "$r@0,0,.5,.465=Rot" "$r@.5,0,1,.465=Blau" "$r@0,.505,.5,.965=Gr${ue}n" "$r@.5,.505,1,.965=Gelb"
& $b "$m-waffen" 2 1100 "$m-haupt-35_25=Pulskanone,_Autokanone,_zwei_Achtfachwerfer,_Schnellfeuer" "$m-leer-325_20=ohne_Waffen:_f${ue}nf_geschlossene_Halterungen" "$m-w-b-325_20=F${ue}nffachwerfer,_Superladung,_schwerer_Bolter,_Vierfachwerfer,_Bolter" "$m-w-c-325_20=gro${ss}e_Plasmakanone,_Treachery,_Pulskanone,_Raketenwerfer"
