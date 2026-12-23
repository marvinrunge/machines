# the comparison sheets: a row a model, present | new for 35_25, 215_20, 0_0
cd /c/Projekte/machines/renders/hd-parts; P="powershell -NoProfile -ExecutionPolicy Bypass -File hand-tausch/tafel.ps1"; E=MISSILE_EMPLACEMENT_
f(){ r=; for m in "$@"; do for v in 35_25 215_20 0_0; do r="$r,alt-$m-$v,neu-$m-$v"; done; done; echo ${r#,}; }
$P vergleich 6 800 $(f ${E}1_TURRET_T_FLAME_THROWER1 ${E}1_TURRET_T_ELECTRIC_CHARGE ${E}2_TURRET_LR_AUTO_CANNON_X2 ${E}2_TURRET_LR_BOLTER_X2 ${E}2_TURRET_LR_HEAVY_BOLTER1_X2 ${E}2_TURRET_LR_PLASMA_RIFLE_X2 ${E}3_TURRET_LR_PULSE_RIFLE_X2 ${E}3_SENTRY_LR_MULTI_LAUNCHER5_X2)
$P vergleich-2 6 800 $(f APC_4 APC_5 RESOURCE_CARRIER_4 GEO_LOCATOR_2 GEO_LOCATOR_3 TECHNICIAN_3_TECH_BOY)
