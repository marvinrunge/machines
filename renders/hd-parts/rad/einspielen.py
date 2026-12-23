"""Puts finished trial machines (probe-hand) into classic/built (user 2026-12-23: "bau die fertigen Maschinen ins Spiel ein").
What stands there is moved to rad/alt-einbau first: the red file and, where a machine is now painted by LackShader, the
blue, green and yellow ones too, as they would win over the red file the shader paints for every race.
    python einspielen.py [--los]      without --los it only says what it would do
"""
import json, os, re, shutil, sys

H = 'C:/Projekte/machines/renders/hd-parts'
BUILT = 'C:/Projekte/machines/classic/built/models'
CLASSIC = 'C:/Projekte/machines/classic'
ALT = H + '/rad/alt-einbau'
# Not yet: still being built, or waiting for the user's word (buildings come together).
NICHT = set()
SPAETER = re.compile(r'_VORSTUFE$|_VARIANTE_A$|^(FACTORY|HARDWARE_LAB|GARRISON|MINE|SMELTER|BEACON|POD)_|_ICBM_')

los = '--los' in sys.argv
neu, ersetzt, weg, gleich, fehler = [], [], [], [], []
for name in sorted(os.listdir(H + '/probe-hand')):
    if not name.endswith('.json') or name[:-5] in NICHT or SPAETER.search(name[:-5]):
        continue
    src, dst = f'{H}/probe-hand/{name}', f'{BUILT}/red/{name}'
    text = open(src, encoding='utf-8').read()
    model = json.loads(text)
    maps = [m for m in set(re.findall(r'"(meshy/textures/[^"]+\.(?:png|jpg))"', text)) if not os.path.exists(f'{CLASSIC}/{m}')]
    if maps or 'rig' not in model or '"lack":' not in text:
        fehler.append((name, maps[:3]))
        continue
    if os.path.exists(dst):
        if open(dst, encoding='utf-8').read() == text:
            gleich.append(name)
        else:
            ersetzt.append(name)
            if los:
                os.makedirs(ALT + '/red', exist_ok=True)
                if not os.path.exists(f'{ALT}/red/{name}'):
                    shutil.copy2(dst, f'{ALT}/red/{name}')
    else:
        neu.append(name)
    if los:
        shutil.copyfile(src, dst)
    for colour in ('blue', 'green', 'yellow'):
        old = f'{BUILT}/{colour}/{name}'
        if os.path.exists(old):
            weg.append(f'{colour}/{name}')
            if los:
                os.makedirs(f'{ALT}/{colour}', exist_ok=True)
                shutil.move(old, f'{ALT}/{colour}/{name}')
print(f'ersetzt {len(ersetzt)}, neu {len(neu)}, schon gleich {len(gleich)}, Rassendateien weggelegt {len(weg)}, Fehler {len(fehler)}')
print('neu:', *[n[:-5] for n in neu], sep='\n  ')
for f in fehler:
    print('FEHLER', *f)
if ersetzt or neu:  # the units' icons are photographs of the models (docs/ICON-PLAN.md)
    print('Icons neu aufnehmen: UnitIconStudio mit MACHINES_ICONS=' + ','.join(n[:-5] for n in [*ersetzt, *neu] if '_WIRED' not in n))
