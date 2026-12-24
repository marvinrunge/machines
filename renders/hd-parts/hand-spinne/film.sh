# film.sh: walk and run from two sides
W=1500; export W; cd /c/Projekte/machines/renders/hd-parts/hand-spinne; M=C:/Projekte/machines/renders/hd-parts/probe-hand/GEO_LOCATOR_2_SPIDER_WIRED.json; export GUN=$GUN
WALK=walk,16 bash a.sh bild.sh gang $M 35_15 90_5; WALK=run,24 bash a.sh bild.sh lauf $M 35_15 90_5
