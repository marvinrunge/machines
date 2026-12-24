T=C:/Projekte/machines/renders/hd-parts/hand-spinne; X=$T/tmp; S=C:/Projekte/machines/.claude/worktrees/spieltest/renders/l7-spinne/final-1.png; B="bash $T/blatt.sh"; f() { echo $X/$1/walk-GEO_LOCATOR_1-0$2.png; }
$B $T/vergleich.png 3 1600 $S $X/tripo-35_25.png $X/neu-35_25.png
$B $T/ansichten.png 5 1200 $X/neu-{35_25,0_0,90_0,180_0,215_20}.png $(f gang-35_15 00) $(f gang-35_15 04) $(f gang-35_15 08) $(f gang-90_5 04) $(f gang-90_5 08) $(f lauf-35_15 05) $(f lauf-35_15 14) $(f lauf-90_5 14) $(f lauf-90_5 17) $(f lauf-90_5 23)
$B $X/schnitt.png 4 1000 $(f tripolauf-35_15 17) $(f tripolauf-35_15 20) $(f tripolauf-90_5 17) $(f tripolauf-90_5 20) $(f lauf-35_15 17) $(f lauf-35_15 20) $(f lauf-90_5 17) $(f lauf-90_5 20)
