import json, os
T = "TECHNICIAN,LAB_TECH"
for b, ID, bau, tex, sp in (
 ("lab-1-civilian", "HARDWARE_LAB_1_CIVILIAN", ["HARDWARE_LAB", "CIVILIAN", 1], "hardware-lab-1-civilian", [[1, 8, 0], [8, 8, 80], [12, 6, 180], [8, 4, -30]]),
 ("lab-1-military", "HARDWARE_LAB_1_MILITARY", ["HARDWARE_LAB", "MILITARY", 1], "hardware-lab-1-military", [[1, 8, 0], [8, 8, 80], [12, 6, 180], [8, 4, -30]]),
 ("lab-3-military", "HARDWARE_LAB_3_MILITARY", ["HARDWARE_LAB", "MILITARY", 3], "hardware-lab-3-military", [[2, 3, 0], [13, 3, 90], [24, 3, 180], [13, 3, -90]]),
 ("pod-1-ion", "POD_1_T_ION_ORBITAL_CANNON", ["POD", "-", 1], "pod-1", [[2, 3, 0], [10, 3, 90], [20, 3, 180], [8, 35, 0]]),
 ("smelter-1", "SMELTER_1", ["SMELTER", "-", 1], "smelter-1", [[1, 3, 0], [10, 3, 50], [16, 3, 180]]),
 ("smelter-3", "SMELTER_3", ["SMELTER", "-", 3], "smelter-3", [[2, 3, 0], [14, 3, 90], [26, 3, 180], [14, 3, -90]])):
    os.makedirs(b + "/raum", exist_ok=True); f = b + "/bau.json"
    if not os.path.exists(f): json.dump({"id": ID, "augen": [], "teile": {"raum": {"textur": tex + "-interior-hand", "klein": 1.1, "gross": 3.0, "saat": len(ID)}}, "knoten": {}, "bau": bau, "fahrer": T, "spiel": sp}, open(f, "w"), indent=1)
