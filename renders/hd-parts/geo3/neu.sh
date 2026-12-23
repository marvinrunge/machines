cd /c/Projekte/machines/renders/hd-parts; V="35_25 215_20 0_0 90_0"
bash geo3/nackt.sh geo3 GEO_LOCATOR_3 GEO_LOCATOR 3 body $V & bash geo3/nackt.sh spy3 SPY_LOCATOR_3 SPY_LOCATOR 3 body $V & wait
bash geo3/nackt.sh spy5 SPY_LOCATOR_5 SPY_LOCATOR 5 body $V
for f in geo3 spy3 spy5; do bash geo3/sheet.sh $f v-body 2 n-body-35_25 n-body-215_20 n-body-0_0 n-body-90_0; done; echo done
