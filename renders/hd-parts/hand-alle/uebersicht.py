"""Lists for tafel.sh: hand-alle.png (every loadout, red) and hand-alle-rassen.png (one loadout a machine, blue green yellow)."""
import os
B = "C:/Projekte/machines/renders/hd-parts/rad/bild/hand-alle-roh/"; H = "C:/Projekte/machines/renders/hd-parts/hand-alle/"
U = """AGGRESSOR_1_GRUNT_R_BOLTER|Grunt 1, Bolter
AGGRESSOR_1_GRUNT_R_ELECTRIC_CHARGE|-Grunt 1, Elektroladung
AGGRESSOR_2_GRUNT_L_BOLTER|Grunt 2, Bolter
AGGRESSOR_2_GRUNT_L_ELECTRIC_CHARGE|-Grunt 2, Elektroladung
AGGRESSOR_2_GRUNT_L_FLAME_THROWER2|-Grunt 2, Flammenwerfer
AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2|Grunt 3, schwere Bolter
AGGRESSOR_2_ASSASSIN_L_AUTO_CANNON|Reaper 2, Autokanone
AGGRESSOR_2_ASSASSIN_L_PLASMA_RIFLE|-Reaper 2, Plasmagewehr
AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2|-Reaper 3, Autokanonen
AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2|Reaper 3, Plasmagewehre
TH_PLASMA_RIFLE|Thresher, Plasmagewehre
TH_AUTO_CANNON|-Thresher, Autokanonen
AGGRESSOR_3_KNIGHT_LR_HEAVY_BOLTER2_X2|Knight 3, schwere Bolter
AGGRESSOR_3_KNIGHT_LR_PLASMA_CANNON1_X2|-Knight 3, Plasmakanonen
AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2|-Knight 4, Raketenwerfer
AGGRESSOR_4_KNIGHT_LR_PLASMA_CANNON2_X2|Knight 4, Plasmakanonen
AGGRESSOR_5_KNIGHT_LRT_MULTI_LAUNCHER4_X3|Knight 5, Raketenwerfer
AGGRESSOR_5_KNIGHT_LRT_PLASMA_CANNON2_X3|-Knight 5, Plasmakanonen
AGGRESSOR_3_BALLISTA_T_MULTI_LAUNCHER1|Ballista 3, Raketenwerfer
AGGRESSOR_3_BALLISTA_T_VORTEX|-Ballista 3, Vortex
AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2|Ballista 4, Raketenwerfer
ADMINISTRATOR_2_OVERSEER_LR_PULSE_RIFLE_X2|Overseer 2, Pulsgewehre
ADMINISTRATOR_2_OVERSEER_L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED|-Overseer 2, Supercharge
ADMINISTRATOR_3_OVERSEER_LR_PULSE_RIFLE_X2|Overseer 3, Pulsgewehre
ADMINISTRATOR_3_OVERSEER_L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED|-Overseer 3, Supercharge
ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2|-Commander 4, Raketenwerfer
ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_SUPERCHARGE_SUPER|-Commander 4, Supercharge
ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_TREACHERY|Commander 4, Verrat
ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2|Commander 5, Pulskanonen
ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_SUPERCHARGE_SUPER|-Commander 5, Supercharge
ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING|Boss 1, Lichtstachel
ADMINISTRATOR_1_BOSS_T_WASP_METAL_STING|-Boss 1, Metallstachel
ADMINISTRATOR_2_BOSS_T_BEE_BOMB|Boss 2, Bombe
CONSTRUCTOR_1_DOZER|Dozer 1
CONSTRUCTOR_3_BUILDER|Builder 3
CONSTRUCTOR_4_BEHEMOTH|Behemoth 4
CONSTRUCTOR_5_BEHEMOTH|Behemoth 5
RESOURCE_CARRIER_1|Resource Carrier 1
RESOURCE_CARRIER_2|Resource Carrier 2
RESOURCE_CARRIER_3|Resource Carrier 3
RESOURCE_CARRIER_4|Resource Carrier 4
RESOURCE_CARRIER_5|Resource Carrier 5
APC_2|APC 2
APC_4|APC 4
APC_5|APC 5
GEO_LOCATOR_1|Geo Locator 1
GEO_LOCATOR_1_WIRED|-Geo Locator 1 (Wired)
GEO_LOCATOR_2|Geo Locator 2
GEO_LOCATOR_3|Geo Locator 3
SPY_LOCATOR_3|Spy Locator 3
SPY_LOCATOR_5|Spy Locator 5
TECHNICIAN_2_LAB_TECH|Lab Tech 2
TECHNICIAN_3_TECH_BOY|Tech Boy 3
TECHNICIAN_5_BRAIN_BOX|Brain Box 5
MISSILE_EMPLACEMENT_1_TURRET_T_ELECTRIC_CHARGE|-Geschützturm 1, Elektroladung
MISSILE_EMPLACEMENT_1_TURRET_T_FLAME_THROWER1|Geschützturm 1, Flammenwerfer
MISSILE_EMPLACEMENT_2_TURRET_LR_AUTO_CANNON_X2|-Geschützturm 2, Autokanonen
MISSILE_EMPLACEMENT_2_TURRET_LR_BOLTER_X2|-Geschützturm 2, Bolter
MISSILE_EMPLACEMENT_2_TURRET_LR_HEAVY_BOLTER1_X2|-Geschützturm 2, schwere Bolter
MISSILE_EMPLACEMENT_2_TURRET_LR_PLASMA_RIFLE_X2|Geschützturm 2, Plasmagewehre
MISSILE_EMPLACEMENT_3_TURRET_LR_PULSE_RIFLE_X2|Geschützturm 3, Pulsgewehre
MISSILE_EMPLACEMENT_3_SENTRY_LR_MULTI_LAUNCHER5_X2|Wachturm 3, Raketenwerfer
MISSILE_EMPLACEMENT_4_SENTRY_LR_MULTI_LAUNCHER6_X2|Wachturm 4, Raketenwerfer
MISSILE_EMPLACEMENT_4_LAUNCHER_LR_LARGE_MISSILE_X2|Raketenstellung 4, Großraketen"""
a, r = [], []
for l in U.split("\n"):
    i, n = l.split("|"); th = i.startswith("TH_"); f = B + (f"tmp-th-{i[3:]}/reaper/reaper-4-context.png" if th else f"alle-{i}-35_25.png"); g = B + (f"tmp-th-{i[3:]}/reaper/reaper-4-races.png" if th else f"alle-{i}-35_25-races.png")
    if not (os.path.exists(f) and os.path.exists(g)): print("missing", f, g)
    a.append(f"{f}|{n.strip('-')}|0;0;1;1")
    if n[0] != "-": r += [f"{g}|{n.split(',')[0]} {c}|{q}" for c, q in (("blau", ".5;0;.5;.46"), ("grün", "0;.5;.5;.46"), ("gelb", ".5;.5;.5;.46"))]
open(H + "liste-rot.txt", "w", encoding="utf8").write("\n".join(a) + "\n"); open(H + "liste-rassen.txt", "w", encoding="utf8").write("\n".join(r) + "\n"); print(len(a), len(r))
